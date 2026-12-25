"""Validate retained packaging, harvest read-only SDK ABI supply facts, and stage one approved canary slot."""
import argparse, hashlib, io, json, os, re, shutil, stat, struct, subprocess, sys, time, zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
ALLOWED_SLOTS = {
    "pg19-0": "https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip",
}

SDK_ABI_HEADERS = [
    "pgsql/include/server/postgres.h",
    "pgsql/include/server/fmgr.h",
    "pgsql/include/server/miscadmin.h",
    "pgsql/include/server/pg_config.h",
    "pgsql/include/server/pg_config_os.h",
    "pgsql/include/server/storage/pg_shmem.h",
    "pgsql/include/server/storage/shmem.h",
    "pgsql/include/server/storage/lwlock.h",
    "pgsql/include/server/storage/lwlocknames.h",
    "pgsql/include/server/storage/condition_variable.h",
    "pgsql/include/server/storage/ipc.h",
    "pgsql/include/server/storage/proc.h",
    "pgsql/include/server/storage/procarray.h",
    "pgsql/include/server/storage/latch.h",
    "pgsql/include/server/utils/hsearch.h",
    "pgsql/include/server/utils/guc.h",
    "pgsql/include/server/utils/elog.h",
    "pgsql/include/server/utils/memutils.h",
    "pgsql/include/server/utils/resowner.h",
    "pgsql/include/server/utils/snapmgr.h",
    "pgsql/include/server/utils/timestamp.h",
    "pgsql/include/server/port/atomics.h",
    "pgsql/include/server/postmaster/bgworker.h",
    "pgsql/include/server/postmaster/bgworker_internals.h",
    "pgsql/include/server/postmaster/postmaster.h",
    "pgsql/include/server/postmaster/interrupt.h",
    "pgsql/include/server/libpq/auth.h",
    "pgsql/include/server/libpq/libpq-be.h",
    "pgsql/include/server/commands/user.h",
    "pgsql/include/server/commands/dbcommands.h",
    "pgsql/include/server/access/xact.h",
    "pgsql/include/server/executor/spi.h",
    "pgsql/lib/postgres.lib",
]

POSTGRES_ABI_SYMBOLS = [
    "UsedShmemSegAddr",
    "ShmemInitStruct",
    "ShmemIndexLock",
    "ShmemAddrIsValid",
    "RegisterShmemCallbacks",
    "ShmemRequestStructWithOpts",
    "RequestNamedLWLockTranche",
    "RequestAddinShmemSpace",
    "RegisterBackgroundWorker",
    "RegisterDynamicBackgroundWorker",
    "GetBackgroundWorkerPid",
    "TerminateBackgroundWorker",
    "WaitForBackgroundWorkerStartup",
    "WaitForBackgroundWorkerShutdown",
    "BackendPidGetProc",
    "PostmasterIsAlive",
    "BackgroundWorkerInitializeConnection",
    "MyDatabaseId",
    "get_database_oid",
    "get_database_name",
    "ConditionVariableInit",
    "ConditionVariableTimedSleep",
    "ConditionVariableSignal",
    "ConditionVariableBroadcast",
    "ConditionVariableCancelSleep",
    "LWLockAcquire",
    "LWLockRelease",
    "before_shmem_exit",
    "pg_usleep",
    "hash_create",
    "hash_search",
    "ClientAuthentication_hook",
    "check_password_hook",
    "shmem_request_hook",
    "shmem_startup_hook",
]

REQUIRED_PG_TLE_EXPORTS = {
    "Pg_magic_func",
    "_PG_init",
    "_PG_fini",
    "clientauth_launcher_main",
    "passcheck_worker_main",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def file_sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load_pin(slot):
    need(slot in ALLOWED_SLOTS, "UNSUPPORTED_SLOT")
    pin_path = BASE / f"pin-{slot}.json"
    raw = pin_path.read_bytes()
    pin = json.loads(raw)
    need(pin.get("slot") == slot and pin["sdk"]["url"] == ALLOWED_SLOTS[slot], "PIN_SLOT_MISMATCH")
    return pin, raw


def verify_bytes(b, spec, what):
    need(len(b) == spec["bytes"] and sha(b) == spec["sha256"], "PIN_" + what)


def amd64(b, dll=False):
    need(len(b) > 64 and b[:2] == b"MZ", "DOS_PE")
    start = struct.unpack_from("<I", b, 60)[0]
    need(64 <= start <= len(b) - 26 and b[start:start + 4] == b"PE\0\0", "PE_SIGNATURE")
    m = struct.unpack_from("<H", b, start + 4)[0]
    flag, magic = struct.unpack_from("<HH", b, start + 22)
    need(m == 0x8664 and magic == 0x20B and flag & 2 and bool(flag & 0x2000) == dll, "PE_AMD64_ARCH")


def pe_export_names(b, dll=False):
    """Return sorted export symbol names from an AMD64 PE image without external tools."""
    amd64(b, dll=dll)
    pe = struct.unpack_from("<I", b, 60)[0]
    num_sec = struct.unpack_from("<H", b, pe + 6)[0]
    opt_sz = struct.unpack_from("<H", b, pe + 20)[0]
    opt_off = pe + 24
    exp_rva = struct.unpack_from("<I", b, opt_off + 112)[0]
    if exp_rva == 0:
        return []
    sec_off = opt_off + opt_sz
    secs = []
    for i in range(num_sec):
        o = sec_off + i * 40
        vsz, vrva, rsz, rptr = struct.unpack_from("<IIII", b, o + 8)
        secs.append((vrva, max(vsz, rsz), rptr))

    def rva_to_off(rva):
        for vrva, sz, rptr in secs:
            if vrva <= rva < vrva + sz:
                return rptr + (rva - vrva)
        raise ValueError("PE_EXPORT_RVA_UNMAPPED")

    eo = rva_to_off(exp_rva)
    n_names = struct.unpack_from("<I", b, eo + 24)[0]
    names_rva = struct.unpack_from("<I", b, eo + 32)[0]
    names_off = rva_to_off(names_rva)
    names = []
    for i in range(n_names):
        nrva = struct.unpack_from("<I", b, names_off + i * 4)[0]
        no = rva_to_off(nrva)
        end = b.index(b"\0", no)
        names.append(b[no:end].decode("ascii", errors="replace"))
    return sorted(names)


def tool_fact(path, spec, dll=False):
    p = path.resolve(strict=True)
    need(p == path and p.is_file() and not p.is_symlink(), "NONCANONICAL_BINARY")
    need(p.stat().st_size == spec["bytes"] and file_sha(p) == spec["sha256"], "BINARY_PIN")
    amd64(p.read_bytes(), dll)
    return {"path": str(p), "bytes": spec["bytes"], "sha256": spec["sha256"], "machine": "AMD64"}


def closed_zip(b, spec):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        es = z.infolist()
        need(len(es) == len(spec) and len(es) == len({e.filename.casefold() for e in es})
             and {e.filename for e in es} == set(spec), "ZIP_ROSTER")
        for e in es:
            need(not e.is_dir() and e.file_size == spec[e.filename]["bytes"] and not e.flag_bits & 1
                 and stat.S_IFMT(e.external_attr >> 16) in (0, stat.S_IFREG), "ZIP_MEMBER_SIZE_OR_TYPE")
        out = {n: z.read(n) for n in spec}
        for n, data in out.items():
            verify_bytes(data, spec[n], "ZIP_MEMBER")
        return out


def verify_original(b, pin):
    a = pin["artifact"]
    verify_bytes(b, a, "ARTIFACT_OUTER")
    files = closed_zip(b, pin["outerMembers"])
    z = pin["innerName"]
    s = pin["spdxName"]
    need(set(files["SHA256SUMS.txt"].decode("ascii").splitlines()) == {sha(files[n]) + "  " + n for n in (s, z)},
         "ORIGINAL_SUMS")
    inside = closed_zip(files[z], pin["innerMembers"])
    dlls = [n for n in inside if n.lower().endswith((".dll", ".exe"))]
    need(dlls == ["lib/pg_tle.dll"], "EXPECTED_SINGLE_AMD64_DLL")
    exports = pe_export_names(inside["lib/pg_tle.dll"], dll=True)
    expected_exp_cnt = pin["canaryGovernance"]["expectedDllExportCount"]
    need(len(exports) == expected_exp_cnt and REQUIRED_PG_TLE_EXPORTS.issubset(set(exports)), "DLL_EXPORT_CONTRACT")
    info = json.loads(inside["PACKAGE-INFO.json"])
    evidence = pin["buildSupplyEvidence"]
    need(info["schema"] == "pgextwin.diagnostic-rebuild-supply/v1" and
         info["kind"] == "UNSIGNED_DIAGNOSTIC_BUILD_ONLY" and
         info["upstream"] == pin["upstream"] and info["postgresql"]["sdkVersion"] == pin["pgVersion"] and
         info["postgresql"]["testedVersion"] is None and not info["postgresql"]["runtimeTested"] and
         info["postgresql"]["major"] == pin["pgMajor"] and
         info["postgresql"]["installation"]["kind"] == "EDB_SDK_ONLY" and
         info["postgresql"]["installation"]["sha256"] == pin["sdk"]["sha256"] and
         info["source"]["packagingRepository"] == pin["repo"] and info["source"]["packagingCommit"] == a["head"] and
         info["source"]["proposalHead"] == evidence["proposalHead"] and
         info["source"]["patchSha256"] == evidence["patchSha256"] and
         info["source"]["sourceTarSha256"] == evidence["sourceTarSha256"] and
         info["source"]["patchPostimages"] == evidence["postimages"] and
         info["workflowRun"]["id"] == a["run"] and info["workflowRun"]["attempt"] == a["attempt"] and
         info["workflowRun"]["ref"] == "refs/heads/" + a["ref"] and
         info["build"]["targetLinkCompleted"] and info["build"]["dllSha256"] == evidence["dll"]["sha256"] and
         info["build"]["scanner"] == evidence["scanner"] and info["build"]["toolchain"] == evidence["toolchain"] and
         not info["build"]["coreContractProved"] and not info["build"]["productAcceptance"] and
         info["build"]["formalBindingCount"] == 0 and exports == evidence["dll"]["exports"], "PACKAGE_NEW_SUPPLY_INFO")
    sb = json.loads(files[s])
    packages = sb["packages"]
    root_pkgs = [p for p in packages if p["name"] == z.removesuffix(".zip")]
    need(sb["spdxVersion"] == "SPDX-2.3" and len(packages) == 2 and len(root_pkgs) == 1 and
         any(ch["algorithm"] == "SHA256" and ch["checksumValue"] == sha(files[z]) for ch in root_pkgs[0]["checksums"]),
         "SPDX_SUBJECT")
    need(all(p["licenseDeclared"] == p["licenseConcluded"] == "NOASSERTION" for p in packages),
         "ORIGINAL_SPDX_UNCHANGED")
    need(sha(inside["LICENSE"]) == pin["notice"]["sha256"] and len(inside["LICENSE"]) == pin["notice"]["bytes"],
         "NOTICE_BODY")
    ctl = inside[pin["install"][0]]
    need(re.search(rb"(?m)^default_version\s*=\s*'1\.5\.3'\s*$", ctl) is not None and
         re.search(rb"(?m)^module_pathname\s*=\s*'\$libdir/pg_tle'\s*$", ctl) is not None, "CONTROL_VERSION")
    return inside, exports


def verify_build_readback(raw, pin):
    b = pin["buildReadbackArtifact"]
    e = pin["buildSupplyEvidence"]
    a = pin["artifact"]
    verify_bytes(raw, b, "BUILD_READBACK_OUTER")
    files = closed_zip(raw, {b["member"]["name"]: b["member"]})
    r = json.loads(files[b["member"]["name"]])
    approval = r["approval"]
    need(r["status"] == e["buildStatus"] == "DIAGNOSTIC_REBUILD_SUPPLY_COMPLETE_RUNTIME_HOLD" and
         approval["run"] == a["run"] and approval["attempt"] == 1 and approval["commit"] == a["head"] and
         approval["ref"] == "refs/heads/" + a["ref"] and
         approval["approvalRecordSha256"] == e["approvalPointer"] and
         approval["recordedEpoch"] == e["approvalEpoch"] and
         r["sourceArchive"]["sha256"] == e["sourceTarSha256"] and
         r["sdkArchive"]["sha256"] == pin["sdk"]["sha256"] and
         r["patch"]["proposalHead"] == e["proposalHead"] and r["patch"]["sha256"] == e["patchSha256"] and
         r["patch"]["gitBlob"] == e["patchBlob"] and r["patch"]["verifiedHunks"] == 56 and
         r["patch"]["postimages"] == e["postimages"] and r["patch"]["applyCount"] == 1 and
         not r["patch"]["gitApplyExecuted"] and not r["patch"]["oldCompatibilityPatchApplied"] and
         r["scanner"] == e["scanner"] and r["toolchain"] == e["toolchain"] and
         r["allObjectsCompiled"] and len(r["compile"]["objects"]) == 7 and
         all(x["result"]["exit"] == 0 for x in r["compile"]["objects"]) and
         r["targetLinkCompleted"] and r["link"]["result"]["exit"] == 0 and
         r["link"]["importLibrary"] == e["linkImportLibrary"] and
         r["dll"]["bytes"] == e["dll"]["bytes"] and r["dll"]["sha256"] == e["dll"]["sha256"] and
         r["dll"]["exports"] == e["dll"]["exports"] and r["dll"]["postgresImportObserved"] and
         r["package"]["innerMembers"] == pin["innerMembers"] and r["package"]["outerMembers"] == pin["outerMembers"] and
         r["workspaceRemoved"] and r["supplyFilesEmitted"] and not r["oldArtifactRead"] and
         not r["postgresStarted"] and not r["targetDllExecuted"] and not r["runtimeCanaryExecuted"] and
         r["diagnosticSlotsAccepted"] == r["formalBindingCount"] == 0,
         "REBUILD_RECEIPT_CONTRACT")
    return {"artifactId": b["id"], "archiveSha256": b["sha256"], "memberSha256": b["member"]["sha256"],
            "supplyArtifactId": a["id"], "supplyArtifactSha256": a["sha256"], "supplyRun": a["run"],
            "supplyHead": a["head"], "proposalHead": e["proposalHead"], "patchSha256": e["patchSha256"],
            "sourceTarSha256": e["sourceTarSha256"], "dll": e["dll"],
            "rebuildApprovalPointer": e["approvalPointer"], "rebuildApprovalEpoch": e["approvalEpoch"],
            "supplyRehashValueMatched": True, "sourceAndBuildReceiptMatched": True,
            "runtimeNotExecutedBySupply": True}


def verify_fixtures(src, pin):
    kit = pin["suite"]["sourceMembers"]
    need({str(p.relative_to(src).as_posix()) for p in src.rglob("*") if p.is_file()} == set(kit), "FIXTURE_ROSTER")
    for n, spec in kit.items():
        p = src / n
        need(p.is_file() and not p.is_symlink(), "FIXTURE_TYPE")
        b = p.read_bytes()
        verify_bytes(b, spec, "FIXTURE")
        need(hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest() == spec["gitBlob"], "FIXTURE_BLOB")
    need(sha((src / "LICENSE").read_bytes()) == pin["notice"]["sha256"], "FIXTURE_LICENSE")
    mk = (src / "Makefile").read_bytes()
    need(b"EXTENSION = pg_tle" in mk and b"REGRESS = $(patsubst test/sql/%.sql,%,$(TESTS))" in mk,
         "FIXED_REGRESS_DECLARATION")
    sql_stems = {p.stem for p in (src / "test" / "sql").glob("*.sql")}
    need(sql_stems == set(pin["suite"]["order"]) and len(pin["suite"]["order"]) == 10, "FIXED_REGRESS_CASES")


def identity(pin, slot):
    g = os.environ
    core = pin["vendorCoreEvidence"]
    # This is a bounded runtime observation, not an asserted vendor-core contract.
    # No separate vendor-core proof or user input is required for diagnostic admission.
    need(core["status"] == "UNVERIFIED_RUNTIME_CANARY_MEASUREMENT_ONLY" and
         core["preDispatchEvidenceRequired"] is False and
         core["formalVendorContractStatus"] == "HOLD_UNVERIFIED" and
         core["reviewedEvidenceSha256"] is None and core["actualVendorCoreSourceSha256"] is None and
         core["matchingSdkSha256"] == pin["sdk"]["sha256"] and
         core["matchingPostgresExeSha256"] == pin["sdk"]["tools"]["bin/postgres.exe"]["sha256"],
         "DIAGNOSTIC_CORE_SCOPE_PIN")
    need(g.get("PV_SLOT") == slot and g.get("PV_SCOPE") == pin["scope"] and
         g.get("GITHUB_REPOSITORY") == pin["repo"] and
         g.get("PV_REPO_ID") == str(pin["repoId"]) and g.get("PV_REPO_PRIVATE") == "false" and
         g.get("GITHUB_REF") == "refs/heads/" + pin["ref"] and g.get("GITHUB_EVENT_NAME") == "workflow_dispatch" and
         g.get("GITHUB_RUN_ATTEMPT") == "1" and g.get("RUNNER_ENVIRONMENT") == "github-hosted" and
         g.get("RUNNER_OS") == "Windows" and g.get("RUNNER_ARCH") == "X64" and
         g.get("PV_EXPECTED_COMMIT") == g.get("GITHUB_SHA") and
         re.fullmatch(r"[0-9a-f]{40}", g.get("GITHUB_SHA", "")),
         "DENIED_RUN_IDENTITY")
    need(g.get("PV_ALLOW_EDB") == "true" and g.get("PV_ALLOW_PRIOR") == "true" and
         g.get("PV_ALLOW_BUILD_READBACK") == "true" and
         g.get("PV_SUPPLY_APPROVAL_REHASH") == pin["buildSupplyEvidence"]["approvalPointer"],
         "DENIED_THREE_READS_AND_BUILD_APPROVAL_REHASH_REQUIRED")
    s = g.get("PV_PREFLIGHT", "").split(":")
    need(len(s) == 6 and s[:3] == ["v1", pin["scope"], g["GITHUB_SHA"]] and
         re.fullmatch(r"[1-9][0-9]{9}", s[3]) and re.fullmatch(r"[a-f0-9]{64}", s[4]) and
         s[4] not in (pin["artifact"]["sha256"], pin["sdk"]["sha256"], pin["buildReadbackArtifact"]["sha256"],
                      pin["buildSupplyEvidence"]["approvalPointer"], pin["buildSupplyEvidence"]["patchSha256"],
                      pin["buildSupplyEvidence"]["sourceTarSha256"], *pin["additionalDeniedApprovalDigests"]) and
         s[5] == pin["sdk"]["sha256"] and -60 <= int(time.time()) - int(s[3]) <= 900,
         "DENIED_APPROVAL_AND_FRESHNESS")
    return {"issuedEpoch": int(s[3]), "approvalRecordSha256": s[4]}


def gh_api(route, out=None):
    a = ["gh", "api", "--method", "GET", "-H", "X-GitHub-Api-Version: 2022-11-28", route]
    if out is not None:
        with out.open("xb") as f:
            subprocess.run(a, check=True, stdout=f, timeout=60)
    else:
        return json.loads(subprocess.check_output(a, timeout=25))


def archive_safe(e):
    n = e.filename.rstrip("/") if e.is_dir() else e.filename
    reserved = {"CON", "NUL", "AUX", "PRN"} | {f"{x}{i}" for x in ("COM", "LPT") for i in "123456789\u00b9\u00b2\u00b3"}
    need(n and not any(x in ("", ".", "..") or x.endswith((".", " ")) or x.split(".")[0].upper() in reserved or
                       any(ord(c) < 32 or c in ':\\*?"<>|' for c in x) for x in n.split("/")) and
         stat.S_IFMT(e.external_attr >> 16) in (0, stat.S_IFREG, stat.S_IFDIR) and not e.flag_bits & 1,
         "SDK_ARCHIVE_PATH")
    return n


def write_new(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("xb") as f:
        f.write(b)


def verify_prior_provenance(prior, jobs, pin):
    a = pin["artifact"]
    need((prior["id"], prior["run_attempt"], prior["head_sha"], prior["head_branch"], prior["status"],
          prior["conclusion"], prior["event"], prior["name"], prior["workflow_id"], prior["path"],
          prior["repository"]["id"], prior["head_repository"]["id"]) ==
         (a["run"], a["attempt"], a["head"], a["ref"], "completed", a["runConclusion"],
          a["runEvent"], a["runName"], a["workflowId"], a["workflowPath"], pin["repoId"], pin["repoId"]),
         "PRIOR_RUN_IDENTITY")
    roster = jobs["jobs"]
    need(jobs["total_count"] == a["jobCount"] and len(roster) == a["jobCount"] and
         len({j["id"] for j in roster}) == len(roster), "PRIOR_JOB_ROSTER")
    by_id = [j for j in roster if j["id"] == a["job"]]
    by_name = [j for j in roster if j["name"] == a["jobName"]]
    need(len(by_id) == len(by_name) == 1 and by_id[0]["id"] == by_name[0]["id"], "PRIOR_JOB_SELECTION")
    j = by_id[0]
    need((j["id"], j["name"], j["run_id"], j["run_attempt"], j["head_sha"], j["head_branch"], j["status"],
          j["conclusion"]) ==
         (a["job"], a["jobName"], a["run"], a["attempt"], a["head"], a["ref"], "completed", "success"),
         "PRIOR_JOB_IDENTITY")
    steps = [{"number": s["number"], "name": s["name"], "status": s["status"], "conclusion": s["conclusion"]}
             for s in j["steps"]]
    need(steps == [{"number": s["number"], "name": s["name"], "status": "completed", "conclusion": "success"}
                   for s in a["stepRoster"]], "PRIOR_JOB_STEPS")
    return {"run": prior["id"], "attempt": prior["run_attempt"], "head": prior["head_sha"], "ref": prior["head_branch"],
            "workflowId": prior["workflow_id"], "runStatus": prior["status"], "runConclusion": prior["conclusion"],
            "jobCount": len(roster), "jobId": j["id"], "jobName": j["name"], "jobStatus": j["status"],
            "jobConclusion": j["conclusion"], "steps": steps}


def harvest_sdk_abi_inventory(z, es):
    """Harvest read-only SHA-256 and byte facts for #537-required EDB SDK headers and postgres.lib/postgres.exe."""
    by_name = {e.filename: e for e in es if not e.is_dir()}
    present = {}
    missing = []
    for path in SDK_ABI_HEADERS:
        if path in by_name:
            data = z.read(by_name[path])
            present[path] = {"bytes": len(data), "sha256": sha(data)}
        else:
            missing.append(path)
    win32_msvc_headers = sorted(n for n in by_name if n.startswith("pgsql/include/server/port/win32_msvc/"))
    return {
        "presentCount": len(present),
        "missingCount": len(missing),
        "present": present,
        "missing": missing,
        "win32MsvcHeaderCount": len(win32_msvc_headers),
    }


def harvest_postgres_exports(pg_exe_path):
    """Check presence of #537/#469 candidate ABI symbols in the actual EDB postgres.exe export table."""
    raw = pg_exe_path.read_bytes()
    exports = set(pe_export_names(raw, dll=False))
    return {
        "postgresExeBytes": len(raw),
        "postgresExeSha256": sha(raw),
        "totalExportCount": len(exports),
        "symbolPresence": {sym: (sym in exports) for sym in POSTGRES_ABI_SYMBOLS},
    }


def main(slot, base):
    pin, pin_raw = load_pin(slot)
    receipt = identity(pin, slot)
    a = pin["artifact"]
    s = pin["sdk"]
    verify_fixtures(BASE.parent / "fixtures", pin)
    route = f'repos/{pin["repo"]}/actions/artifacts/{a["id"]}'
    md = gh_api(route)
    prov = md["workflow_run"]
    need(md["name"] == a["name"] and
         (md["id"], md["size_in_bytes"], md["digest"], md["expired"]) ==
         (a["id"], a["bytes"], "sha256:" + a["sha256"], False) and
         (prov["id"], prov["repository_id"], prov["head_sha"], prov["head_branch"]) ==
         (a["run"], pin["repoId"], a["head"], a["ref"]),
         "PRIOR_ARTIFACT_METADATA")
    prior = gh_api(f'repos/{pin["repo"]}/actions/runs/{a["run"]}/attempts/1')
    jobs = gh_api(f'repos/{pin["repo"]}/actions/runs/{a["run"]}/attempts/{a["attempt"]}/jobs?per_page=100')
    provenance = verify_prior_provenance(prior, jobs, pin)
    build = pin["buildReadbackArtifact"]
    identity(pin, slot)
    build_route = f'repos/{pin["repo"]}/actions/artifacts/{build["id"]}'
    bm = gh_api(build_route)
    bp = bm["workflow_run"]
    need((bm["id"], bm["name"], bm["size_in_bytes"], bm["digest"], bm["expired"]) ==
         (build["id"], build["name"], build["bytes"], "sha256:" + build["sha256"], False) and
         (bp["id"], bp["repository_id"], bp["head_sha"], bp["head_branch"]) ==
         (a["run"], pin["repoId"], a["head"], a["ref"]), "BUILD_READBACK_METADATA")
    meta_raw = base / "build-readback-artifact.zip"
    identity(pin, slot)
    gh_api(build_route + "/zip", meta_raw)
    target_binding = verify_build_readback(meta_raw.read_bytes(), pin)
    meta_raw.unlink()
    identity(pin, slot)
    raw = base / "prior-artifact.zip"
    gh_api(route + "/zip", raw)
    need(raw.stat().st_size == a["bytes"], "PRIOR_OUTER_SIZE")
    members, dll_exports = verify_original(raw.read_bytes(), pin)
    raw.unlink()
    src = BASE.parent / "fixtures"
    shutil.copytree(src, base / "fixtures")
    verify_fixtures(base / "fixtures", pin)
    identity(pin, slot)
    dest = base / s["filename"]
    url = s["url"]
    need(url == ALLOWED_SLOTS[slot], "SDK_ORIGIN")
    run = subprocess.run(
        ["curl.exe", "-q", "--fail", "--silent", "--show-error", "--proto", "=https",
         "--connect-timeout", "20", "--max-time", "220", "--max-filesize", str(s["bytes"]),
         "--write-out", "%{http_code}|%{url_effective}", "-o", str(dest), url],
        check=True, timeout=225, capture_output=True, text=True
    )
    need(run.stdout == "200|" + url and dest.stat().st_size == s["bytes"] and file_sha(dest) == s["sha256"],
         "SDK_ARCHIVE_BYTES")
    with zipfile.ZipFile(dest) as z:
        es = z.infolist()
        need(len(es) == s["entryCount"] and sum(e.file_size for e in es) <= (3 << 30), "SDK_ARCHIVE_BOUNDS")
        dh = s["derivedLibpq"]
        need(dh["path"] == "bin/libpq.dll" and dh["path"] not in s["tools"], "DERIVED_LIBPQ_SCOPE")
        libpq_es = [e for e in es if e.filename == "pgsql/" + dh["path"]]
        need(len(libpq_es) == 1 and not libpq_es[0].is_dir(), "MISSING_FIXED_SDK_LIBPQ")
        libpq_bytes = z.read(libpq_es[0])
        amd64(libpq_bytes, dll=True)
        libpq_pin = {"bytes": len(libpq_bytes), "sha256": sha(libpq_bytes)}
        del libpq_bytes
        # PG19 historical pins do not contain all four actual control executables.
        # Derive their exact byte identities only from the already SHA-pinned whole SDK archive.
        derived_names = s["derivedTools"]
        need(set(derived_names) == {"bin/initdb.exe", "bin/pg_ctl.exe", "bin/pg_isready.exe", "bin/pg_config.exe"} and
             len(derived_names) == 4 and set(derived_names).isdisjoint(s["tools"]), "FIXED_DERIVED_TOOL_ROSTER")
        derived_tools = {}
        for name in derived_names:
            matches = [e for e in es if e.filename == "pgsql/" + name]
            need(len(matches) == 1 and not matches[0].is_dir() and 0 < matches[0].file_size <= 128 << 20,
                 "FIXED_DERIVED_TOOL_MEMBER")
            data = z.read(matches[0])
            amd64(data)
            derived_tools[name] = {"bytes": len(data), "sha256": sha(data)}
        abi_inventory = harvest_sdk_abi_inventory(z, es)
        seen = set()
        for e in es:
            n = archive_safe(e)
            need(n.casefold() not in seen, "SDK_PATH_COLLISION")
            seen.add(n.casefold())
            if not e.is_dir() and n.startswith(("pgsql/bin/", "pgsql/lib/", "pgsql/share/")):
                p = base / n
                p.parent.mkdir(parents=True, exist_ok=True)
                with z.open(e) as zsrc, p.open("xb") as zout:
                    shutil.copyfileobj(zsrc, zout)
    dest.unlink()
    tools = {n: tool_fact(base / "pgsql" / n, v, n.endswith(".dll")) for n, v in s["tools"].items()}
    tools[dh["path"]] = tool_fact(base / "pgsql" / dh["path"], libpq_pin, dll=True)
    for name, spec in derived_tools.items():
        tools[name] = tool_fact(base / "pgsql" / name, spec)
    diff = pin["gitDiff"]
    tools["git-diff"] = tool_fact(Path(diff["path"]), diff)
    postgres_exports = harvest_postgres_exports(base / "pgsql" / "bin" / "postgres.exe")
    for n in pin["install"]:
        write_new(base / "pgsql" / n, members[n])
    write_new(base / "pin.json", pin_raw)
    write_new(base / "staged.json", json.dumps({
        "slot": slot,
        "preflight": receipt,
        "canaryGovernance": pin["canaryGovernance"],
        "artifactId": a["id"],
        "artifactName": md["name"],
        "priorPackageHead": a["head"],
        "historicalProvenance": provenance,
        "targetSupplyBinding": target_binding,
        "outerSha256": a["sha256"],
        "packageSha256": pin["outerMembers"][pin["innerName"]]["sha256"],
        "spdxSha256": pin["outerMembers"][pin["spdxName"]]["sha256"],
        "sdkSha256": s["sha256"],
        "tools": tools,
        "derivedLibpqPinOrigin": dh["pinOrigin"],
        "derivedLibpqZipMember": libpq_pin,
        "derivedToolZipMembers": derived_tools,
        "derivedToolPinOrigin": "derived_from_sha_pinned_edb_sdk_zip",
        "notice": pin["innerMembers"]["LICENSE"],
        "installedMembers": {n: pin["innerMembers"][n] for n in pin["install"]},
        "nativeDll": {**pin["innerMembers"]["lib/pg_tle.dll"], "exportCount": len(dll_exports), "exports": dll_exports},
        "sdkAbiSupplyInventory": abi_inventory,
        "postgresExeAbiExports": postgres_exports,
        "fixtureLicenseSha256": pin["suite"]["members"]["LICENSE"]["sha256"],
        "spdxDeclared": "NOASSERTION",
        "spdxConcluded": "NOASSERTION",
        "noticeReadbackMatched": True,
        "suiteOrder": pin["suite"]["order"],
        "sdkZipRemoved": not dest.exists(),
        "priorArchiveRemoved": not raw.exists(),
        "buildReadbackArchiveRemoved": not meta_raw.exists(),
        "fixturesExpanded": len(pin["suite"]["members"]),
        "sourceFixtureCount": len(pin["suite"]["sourceMembers"]),
        "sqlOnly": False,
        "sdkEntryCount": len(es),
    }, indent=2).encode())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", choices=sorted(ALLOWED_SLOTS), required=True)
    ap.add_argument("--verify-original", type=Path)
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("base", nargs="?", type=Path)
    args = ap.parse_args()
    pin, _ = load_pin(args.slot)
    if args.self_check:
        verify_fixtures(BASE.parent / "fixtures", pin)
        print(f"SELF_CHECK_OK:{args.slot}")
    elif args.verify_original is not None:
        _, exps = verify_original(args.verify_original.read_bytes(), pin)
        verify_fixtures(BASE.parent / "fixtures", pin)
        print(f"ORIGINAL_AND_FIXTURES_STATIC_MATCH:{args.slot}:exports={len(exps)}")
    else:
        need(args.base is not None, "MISSING_BASE_DIR")
        main(args.slot, args.base.resolve(strict=True))
