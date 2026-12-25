"""Single approved PG17 SDK static evidence only. Never execute PostgreSQL or a target extension."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import subprocess
import tempfile
import time
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PIN_PATH = HERE / "pin.json"
OUT = ROOT / "ci-receipt" / "readback.json"
SCOPE = "preflight-pg-tle-pg17-12-sdk-abi-v1"
REPO = "pgextwin/pgextwin-build-staging"
REF = "refs/heads/rehearsal/" + SCOPE
SDK_SHA = "a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08"
SDK_URL = "https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip"
PROPOSAL_HEAD = "6b7d7b138c01b4e2ca01ffd75e7550b97ce258d7"
PROPOSAL_PATH = "extensions/pg_tle/patches/exec-backend-lifecycle-v3.PROPOSAL.patch"
PROPOSAL_URL = "https://api.github.com/repos/" + REPO + "/contents/" + PROPOSAL_PATH + "?ref=" + PROPOSAL_HEAD
PROPOSAL_SHA = "c2e1d8c4f2c2f97d875a8475cff3e6239d3c773a6f8a4b49cd3ff190fbc33be2"
SOURCE_SHA = "186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a"
OLD_ARTIFACT_SHA = "ba4077162b295a0cea7a42204ee3b0a1c679a70902ccbeb3d98a864052cc7d86"
MSVC_HELPER_BLOB = "9d0c988fb02dad69677c15eceed93708423b1816"


class Hold(Exception):
    pass


def need(ok, code):
    if not ok:
        raise Hold(code)


def file_fact(path):
    with path.open("rb") as f:
        return {"bytes": path.stat().st_size, "sha256": hashlib.file_digest(f, "sha256").hexdigest()}


def fact_bytes(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def identity(pin):
    e = os.environ
    req = {
        "PV_SCOPE": SCOPE, "GITHUB_REPOSITORY": REPO, "PV_REPO_ID": "1504524330",
        "PV_REPO_PRIVATE": "false", "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_RUN_ATTEMPT": "1", "RUNNER_ENVIRONMENT": "github-hosted",
        "RUNNER_OS": "Windows", "RUNNER_ARCH": "X64", "GITHUB_REF": REF,
        "PV_ALLOW_EDB": "true", "PV_ALLOW_PROPOSAL": "true", "PV_ALLOW_PRIOR": "false",
    }
    need(all(e.get(k) == v for k, v in req.items()), "DENIED_SCOPE_OR_APPROVAL")
    head = e.get("GITHUB_SHA", "")
    need(re.fullmatch(r"[0-9a-f]{40}", head) and e.get("PV_EXPECTED_COMMIT") == head,
         "DENIED_HEAD")
    x = e.get("PV_PREFLIGHT", "").split(":")
    need(len(x) == 6 and x[:3] == ["v1", SCOPE, head] and
         re.fullmatch(r"[1-9][0-9]{9}", x[3]) and re.fullmatch(r"[0-9a-f]{64}", x[4]) and
         x[4] not in (SDK_SHA, PROPOSAL_SHA, SOURCE_SHA, OLD_ARTIFACT_SHA) and x[5] == SDK_SHA,
         "DENIED_RECEIPT")
    age = int(time.time()) - int(x[3])
    need(-60 <= age <= 900, "DENIED_STALE_RECEIPT")
    need(pin["scope"] == SCOPE and pin["ref"] == "rehearsal/" + SCOPE and
         pin["repo"] == REPO and pin["repoId"] == 1504524330 and pin["pgMajor"] == 17 and
         int(pin["serverVersionNum"]) == 170012 and pin["sdk"]["sha256"] == SDK_SHA and
         pin["sdk"]["url"] == SDK_URL and pin["sdk"]["bytes"] == 386261230 and
         pin["sdk"]["entryCount"] == 22222 and pin["proposal"]["head"] == PROPOSAL_HEAD and
         pin["proposal"]["path"] == PROPOSAL_PATH and pin["proposal"]["sha256"] == PROPOSAL_SHA and
         pin["proposal"]["sourceTarSha256"] == SOURCE_SHA and
         pin["priorBaselineReference"]["artifactSha256"] == OLD_ARTIFACT_SHA and
         not pin["priorBaselineReference"]["authorizedArtifactRead"] and
         pin["msvcHelper"]["gitBlob"] == MSVC_HELPER_BLOB, "DENIED_PIN")
    return {"scope": SCOPE, "ref": REF, "commit": head, "run": e.get("GITHUB_RUN_ID"),
            "attempt": 1, "recordedEpoch": int(x[3]), "approvalRecordSha256": x[4],
            "sdkSha256": x[5], "approvalAgeSecondsAtAccess": age}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise Hold("PROPOSAL_REDIRECT")


def verify_proposal(pin):
    # Only existing public proposal bytes at the exact ref; no new upstream source.
    opener = urllib.request.build_opener(NoRedirect())
    req = urllib.request.Request(PROPOSAL_URL, headers={"Accept": "application/vnd.github+json",
                                                       "User-Agent": "pgextwin-static-preflight"})
    with opener.open(req, timeout=25) as r:
        need(r.status == 200 and r.geturl() == PROPOSAL_URL, "PROPOSAL_ORIGIN")
        raw = r.read((1 << 20) + 1)
    need(len(raw) <= 1 << 20, "PROPOSAL_RESPONSE_BOUND")
    j = json.loads(raw)
    q = pin["proposal"]
    need(j.get("type") == "file" and j.get("path") == PROPOSAL_PATH and
         j.get("size") == q["bytes"] and j.get("sha") == q["blob"] and
         j.get("encoding") == "base64", "PROPOSAL_METADATA")
    b = base64.b64decode("".join(j["content"].split()), validate=True)
    got = fact_bytes(b)
    blob = hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
    need(got == {"bytes": q["bytes"], "sha256": PROPOSAL_SHA} and blob == q["blob"],
         "PROPOSAL_BYTES")
    return {**got, "gitBlob": blob, "head": PROPOSAL_HEAD, "path": PROPOSAL_PATH,
            "sourceCommit": q["sourceCommit"], "sourceTarSha256FromIndependentReview": SOURCE_SHA,
            "sourceTarReacquired": False, "sourcePatchCompiled": False}


def archive_name(e):
    n = e.filename.rstrip("/") if e.is_dir() else e.filename
    reserved = {"CON", "NUL", "AUX", "PRN"} | {f"{x}{i}" for x in ("COM", "LPT") for i in "123456789¹²³"}
    need(n and not any(x in ("", ".", "..") or x.endswith((".", " ")) or
                       x.split(".")[0].upper() in reserved or
                       any(ord(c) < 32 or c in ':\\*?"<>|' for c in x) for x in n.split("/")) and
         stat.S_IFMT(e.external_attr >> 16) in (0, stat.S_IFREG, stat.S_IFDIR) and
         not e.flag_bits & 1, "SDK_ARCHIVE_PATH")
    return n


def pe_amd64(path, dll=False):
    with path.open("rb") as f:
        b = f.read(65536)
    need(len(b) > 64 and b[:2] == b"MZ", "DOS_PE")
    p = struct.unpack_from("<I", b, 60)[0]
    need(64 <= p <= len(b) - 26 and b[p:p+4] == b"PE\0\0", "PE_SIGNATURE")
    machine = struct.unpack_from("<H", b, p+4)[0]
    flag, magic = struct.unpack_from("<HH", b, p+22)
    need(machine == 0x8664 and magic == 0x20B and flag & 2 and bool(flag & 0x2000) == dll,
         "PE_AMD64")
    return "AMD64"


def sdk_inventory(pin, base, result):
    dest = base / pin["sdk"]["filename"]
    curl = Path(os.environ["SystemRoot"]) / "System32" / "curl.exe"
    need(curl.is_file() and dest.parent == base and dest.name == "postgresql-17.12-4-windows-x64-binaries.zip",
         "SDK_FIXED_DOWNLOADER")
    run = subprocess.run([str(curl), "-q", "--fail", "--silent", "--show-error",
        "--proto", "=https", "--max-redirs", "0", "--connect-timeout", "20", "--max-time", "220",
        "--max-filesize", str(pin["sdk"]["bytes"]), "--write-out", "%{http_code}|%{url_effective}",
        "-o", str(dest), SDK_URL], capture_output=True, timeout=225, cwd=base)
    need(run.returncode == 0 and run.stdout == ("200|" + SDK_URL).encode() and dest.is_file(),
         "SDK_DOWNLOAD")
    got = file_fact(dest)
    need(got == {"bytes": pin["sdk"]["bytes"], "sha256": SDK_SHA}, "SDK_ARCHIVE_BYTES")
    result["sdkArchive"] = {**got, "url": SDK_URL, "redirects": 0}
    with zipfile.ZipFile(dest) as z:
        es = z.infolist()
        need(len(es) == pin["sdk"]["entryCount"] and sum(e.file_size for e in es) <= 3 << 30,
             "SDK_ARCHIVE_BOUNDS")
        seen = set()
        selected = []
        exact = {}
        wanted = {"pgsql/bin/postgres.exe", "pgsql/lib/postgres.lib", "pgsql/bin/libpq.dll"}
        for e in es:
            n = archive_name(e)
            need(n.casefold() not in seen, "SDK_PATH_COLLISION")
            seen.add(n.casefold())
            if not e.is_dir() and (n.startswith("pgsql/include/") or n in wanted):
                selected.append((n, e))
                exact[n] = e
        need(wanted.issubset(exact) and len(selected) < 15000 and
             sum(e.file_size for _, e in selected) <= 512 << 20 and
             all(e.file_size <= 128 << 20 for _, e in selected), "SDK_SELECTED_ROSTER")
        for n, e in selected:
            p = base.joinpath(*n.split("/"))
            p.parent.mkdir(parents=True, exist_ok=True)
            with z.open(e) as inp, p.open("xb") as out:
                shutil.copyfileobj(inp, out)
            need(p.stat().st_size == e.file_size, "SDK_MEMBER_LENGTH")
        result["sdkArchive"]["entryCount"] = len(es)
        result["sdkArchive"]["staticMembersExtracted"] = len(selected)
    dest.unlink()
    pg = base / "pgsql"
    exe, lib, libpq = pg / "bin/postgres.exe", pg / "lib/postgres.lib", pg / "bin/libpq.dll"
    explicit = pin["sdk"]["tools"]["bin/postgres.exe"]
    got = file_fact(exe)
    need(got == {"bytes": explicit["bytes"], "sha256": explicit["sha256"]}, "SDK_POSTGRES_EXE_PIN")
    with lib.open("rb") as f:
        need(f.read(8) == b"!<arch>\n", "SDK_IMPORT_ARCHIVE_MAGIC")
    result["sdkMembers"] = {"bin/postgres.exe": {**got, "machine": pe_amd64(exe)},
        "lib/postgres.lib": file_fact(lib),
        "bin/libpq.dll": {**file_fact(libpq), "machine": pe_amd64(libpq, dll=True)}}
    hdr = pg / "include/server"
    facts = {}
    missing = []
    for name in pin["headerCandidates"]:
        p = hdr.joinpath(*name.split("/"))
        if p.is_file():
            facts[name] = file_fact(p)
        else:
            missing.append(name)
    result["headers"] = facts
    result["missingHeaderCandidates"] = missing
    result["win32MsvcHeaderCount"] = sum(1 for p in (hdr / "port/win32_msvc").rglob("*") if p.is_file())
    result["win32PortHeaderCount"] = sum(1 for p in (hdr / "port/win32").rglob("*") if p.is_file())
    return pg


def trusted_tool(path):
    root = Path(os.environ["PV_MSVC_ROOT"]).resolve()
    p = Path(path).resolve()
    need(root.is_dir() and p.is_file() and root in p.parents and
         [v.lower() for v in p.parts[-4:-1]] == ["bin", "hostx64", "x64"], "MSVC_X64_TOOL")
    return p


def run_static_tool(args, base, timeout=45):
    # Only developer tool binaries selected under the verified MSVC installation.
    p = subprocess.run([str(x) for x in args], cwd=base, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def static_toolchain_inventory(pin, pg, base, result):
    need(os.environ.get("PV_TOOLCHAIN_READY") == "true", "MSVC_ENV_UNAVAILABLE")
    cl = trusted_tool(os.environ["PV_CL"])
    link = trusted_tool(os.environ["PV_LINK"])
    dump = trusted_tool(os.environ["PV_DUMPBIN"])
    result["toolchain"] = {name: {**file_fact(p), "name": p.name,
        "toolsetDirectory": p.parts[-5], "version": os.environ.get("PV_" + name.upper() + "_VERSION", "")}
        for name, p in (("cl", cl), ("link", link), ("dumpbin", dump))}
    need(all(row["version"] for row in result["toolchain"].values()), "MSVC_VERSION_METADATA")
    ecode, exp, exerr = run_static_tool([dump, "/nologo", "/exports", pg / "bin/postgres.exe"], base)
    lcode, imp, imperr = run_static_tool([dump, "/nologo", "/linkermember:1", pg / "lib/postgres.lib"], base)
    result["dumpbin"] = {"exportsExit": ecode, "exportsStdout": fact_bytes(exp),
        "exportsStderr": fact_bytes(exerr), "importLibraryExit": lcode,
        "importLibraryStdout": fact_bytes(imp), "importLibraryStderr": fact_bytes(imperr)}
    need(ecode == 0 and lcode == 0 and exp and imp, "SDK_DUMPBIN")
    # Candidate exact-name evidence, not proof of a callable ABI or of private data layout.
    et = set(re.findall(rb"[A-Za-z_][A-Za-z0-9_@$?]*", exp))
    it = set(re.findall(rb"[A-Za-z_][A-Za-z0-9_@$?]*", imp))
    result["candidateSymbolPresence"] = {
        k: {"postgresExecutableNamePresent": k.encode() in et,
            "importLibraryTokenPresent": k.encode() in it or ("__imp_" + k).encode() in it}
        for k in pin["candidateSymbols"]}
    for h in pin["probeHeaders"]:
        need((pg / "include/server" / h).is_file(), "HEADER_PROBE_INPUT_MISSING")
    probe = base / "header_probe.c"
    # Pure syntax-only SDK include closure and x64/major representation check.
    # No policy implementation, no feature invocation, no link or target execution.
    text = "".join('#include "' + h + '"\n' for h in pin["probeHeaders"])
    text += "#if PG_VERSION_NUM != 170012\n#error unexpected_server_header_version\n#endif\n"
    text += "_Static_assert(sizeof(Datum) == 8, \"expected x64 Datum\");\n"
    probe.write_text(text, encoding="ascii", newline="\n")
    args = [cl, "/nologo", "/Zs", "/TC", "/std:c11", "/MD",
        "/DWIN32", "/DWIN32_NO_STATUS", "/D__WINDOWS__",
        "/D_CRT_SECURE_NO_WARNINGS", "/D_CRT_NONSTDC_NO_WARNINGS"]
    for name in ("include/server/port/win32_msvc", "include/server/port/win32", "include/server", "include"):
        args += ["/I" + str(pg / name)]
    args.append(probe)
    code, std, err = run_static_tool(args, base, timeout=90)
    result["headerSyntaxProbe"] = {"exit": code, "stdout": fact_bytes(std),
        "stderr": fact_bytes(err), "source": file_fact(probe), "syntaxOnly": True, "linked": False}
    need(code == 0, "HEADER_SYNTAX_PROBE")
    need(not list(base.glob("*.obj")) and not list(base.glob("*.dll")) and not list(base.glob("*.exe")),
         "UNEXPECTED_BUILD_OUTPUT")


def main():
    result = {"status": "HOLD_STATIC_PREFLIGHT", "scope": SCOPE, "runtimeCanaryExecuted": False,
        "targetPatchCompiled": False, "targetPatchApplied": False, "targetDllExecuted": False,
        "postgresStarted": False, "oldArtifactRead": False, "actualRegressionRan": False,
        "sdkCoreContractProved": False, "productAcceptance": False, "formalBindingCount": 0,
        "diagnosticSlotsAccepted": 0, "workspaceRemoved": True}
    base = None
    code = 1
    try:
        pin = json.loads(PIN_PATH.read_bytes())
        result["pin"] = file_fact(PIN_PATH)
        result["approval"] = identity(pin)
        result["priorBaselineReference"] = pin["priorBaselineReference"]
        result["phase"] = "PROPOSAL_BINDING"
        result["proposal"] = verify_proposal(pin)
        result["phase"] = "SDK_STATIC_MEMBERS"
        result["approvalSdkAccessAgeSeconds"] = identity(pin)["approvalAgeSecondsAtAccess"]
        temp = Path(os.environ["RUNNER_TEMP"]).resolve()
        base = Path(tempfile.mkdtemp(prefix="pg-tle-static-pg17-", dir=temp))
        result["workspaceRemoved"] = False
        pg = sdk_inventory(pin, base, result)
        result["phase"] = "STATIC_ABI_TOOL_INVENTORY"
        static_toolchain_inventory(pin, pg, base, result)
        need(not result["missingHeaderCandidates"] and result["win32MsvcHeaderCount"] > 0 and
             result["win32PortHeaderCount"] > 0, "SDK_HEADER_CANDIDATES_INCOMPLETE")
        result["status"] = "STATIC_SDK_ABI_PREFLIGHT_COMPLETE_RUNTIME_HOLD"
        code = 0
    except Hold as e:
        result["reasonCode"] = str(e)
    except Exception as e:
        # No traceback, raw tool output, credentials or original contents in receipts.
        result["reasonCode"] = "STATIC_PREFLIGHT_EXCEPTION"
        result["exceptionClass"] = type(e).__name__
    finally:
        if base is not None:
            try:
                need(base.parent == Path(os.environ["RUNNER_TEMP"]).resolve() and
                     base.name.startswith("pg-tle-static-pg17-"), "CLEANUP_SCOPE")
                shutil.rmtree(base)
                result["workspaceRemoved"] = not base.exists()
            except Exception:
                result["workspaceRemoved"] = False
        if not result["workspaceRemoved"]:
            result["status"] = "HOLD_STATIC_CLEANUP_INCOMPLETE"
            code = 1
        OUT.parent.mkdir(exist_ok=True)
        with OUT.open("x", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, indent=2, ensure_ascii=True)
            f.write("\n")
        print("pg_tle PG17 static preflight: " + result["status"])
    return code


if __name__ == "__main__":
    raise SystemExit(main())
