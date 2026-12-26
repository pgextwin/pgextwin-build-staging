#!/usr/bin/env python3
"""Owner-authorized same-Run Q3C (PG15-19) source/control intake and private
dispatch receipt transport only. Reuses the existing single-slot-final /
build-extension / central-extension-attested / invoke-final-private-diagnostic
route and existing q3c-corresponding-source-v3 / q3c-source-byte-join checks.
Never emits raw originals, creates approvals, adds new gates, or dispatches.
"""
import base64, datetime, hashlib, json, os, pathlib, re, subprocess

SOURCE = "https://github.com/segasai/q3c.git"
COMMIT = "36a237667878cb8e8ece5fe98cc0d703cb056a28"
VERSION = "2.0.6"
MAJORS = (15, 16, 17, 18, 19)
SLOTS = frozenset(f"q3c|{m}" for m in MAJORS)
MODE = "SAME_RUN_PINNED_Q3C_SOURCE_AND_SDK"
ROUTES = frozenset({
    ".github/workflows/build-extension.yml",
    ".github/workflows/central-extension-attested.yml",
})
FORBIDDEN = frozenset({
    ".github/workflows/fleet-rehearsal.yml",
    "metadata/q3c-rehearsal.json",
    "scripts/q3c-rehearsal.py",
})
FIELDS = frozenset({
    "private-frame.json",
    "approval.json",
    "q3c-control-lock.json",
    "receipts/source.json",
    "receipts/notice.json",
    "receipts/isolation.json",
    "receipts/sdk.json",
})
SDK_ORIGINS = {
    15: "https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip",
    16: "https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip",
    17: "https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip",
    18: "https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip",
    19: "https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip",
}
ENVELOPE_LIMIT = 48000
SHA64_RE = re.compile(r"[0-9a-f]{64}\Z")
SHA40_RE = re.compile(r"[0-9a-f]{40}\Z")


def need(ok, code):
    if not ok:
        raise ValueError(code)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def fact(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def parse(raw):
    def pairs(xs):
        out = {}
        for k, v in xs:
            need(k not in out, "DUPLICATE_INPUT_FIELD")
            out[k] = v
        return out

    def constant(_):
        raise ValueError("NONFINITE_JSON")

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def planned_scope(pg_version):
    return f"build-final-q3c-pg{pg_version.replace('.', '-')}-private-compare-v1"


def slot_row(plan, host_specs, slot_key):
    need(slot_key in SLOTS, "EXACT_Q3C_SLOT_REQUIRED")
    matches = [r for r in plan.get("otherSlots", []) if r.get("slot_key") == slot_key]
    need(len(matches) == 1, "Q3C_SLOT_NOT_IN_REVIEWED_PLAN")
    raw = matches[0]
    major = raw.get("pgMajor")
    ver = raw.get("pgVersion")
    need(
        raw.get("extension") == "q3c"
        and type(major) is int
        and major in MAJORS
        and isinstance(ver, str)
        and ver.startswith(f"{major}.")
        and raw.get("sourceCommit") == COMMIT
        and raw.get("ref") == f"v{VERSION}"
        and raw.get("manifest") == "extensions/q3c/extension.json",
        "EXACT_Q3C_PLAN_METADATA",
    )
    sdk_spec = host_specs[f"sdk:{major}"]
    need(sdk_spec["version"] == ver, "Q3C_SDK_VERSION_MATCH")
    return {
        "slot_key": slot_key,
        "extension": "q3c",
        "kind": "BUILD_COMPARE",
        "planned_scope": planned_scope(ver),
        "pg_major": major,
        "pg_version": ver,
        "selected_SDK_edge": False,
        "candidate_source": {"upstreamCommit": COMMIT},
        "sdk_expected": {
            "sha256": sdk_spec["sha256"],
            "bytes": sdk_spec["bytes"],
            "entryCount": sdk_spec["entryCount"],
        },
        "depends_on_provider_slots": [],
    }


def read_files(envelope):
    need(isinstance(envelope, str) and envelope.isascii() and 0 < len(envelope) <= ENVELOPE_LIMIT, "PRIVATE_EVENT_ENVELOPE_SIZE")
    obj = parse(envelope)
    need(type(obj) is dict and set(obj) == FIELDS, "EXACT_Q3C_EVENT_RECEIPT_NAMES")
    result = {}
    for n, s in obj.items():
        need(isinstance(s, str) and s.isascii(), "PRIVATE_EVENT_ENCODING")
        raw = base64.b64decode(s, validate=True)
        need(0 < len(raw) <= 36000 and base64.b64encode(raw).decode() == s, "PRIVATE_EVENT_FILE_BYTES")
        need(type(parse(raw)) is dict, "PRIVATE_EVENT_JSON_OBJECT")
        result[n] = raw
    return result


def extract_event(event_path, root):
    with pathlib.Path(event_path).open("rb") as f:
        event = parse(f.read(2 * 1024 * 1024 + 1))
    envelope = event["inputs"]["private_input_envelope"]
    files = read_files(envelope)
    root.mkdir(exist_ok=False)
    for n, raw in sorted(files.items()):
        p = root / n
        p.parent.mkdir(exist_ok=True, parents=True)
        with p.open("xb") as f:
            f.write(raw)
    return {
        "mode": "PRIVATE_WORKFLOW_DISPATCH_EVENT",
        "actual_envelope_sha256": sha(envelope.encode("ascii")),
        "actual_receipt_bytes_by_file": {n: fact(b) for n, b in sorted(files.items())},
        "rawOriginalsInEnvelope": False,
    }


def approved(a, major, sdk_sha256):
    return (
        type(major) is int
        and major in MAJORS
        and a.get("source_intake_mode") == MODE
        and a.get("allow_pinned_source_get") is True
        and a.get("source_git_url") == SOURCE
        and a.get("source_commit") == COMMIT
        and a.get("allow_pinned_get") is True
        and a.get("sdk_url") == SDK_ORIGINS[major]
        and a.get("sdk_sha256") == sdk_sha256
        and a.get("allow_pinned_winflex_get", False) is False
        and a.get("private_dispatch_inputs_only") is True
        and a.get("no_other_external_get_or_public_output") is True
    )


def source_manifest(root):
    p = root / "build/extensions/q3c/corresponding-source.json"
    m = parse(p.read_bytes())
    expected = set(m.get("correspondingBuildFiles", []))
    need(
        m.get("schema") == "pgextwin.q3c-corresponding-source/v3"
        and m.get("upstreamCommit") == COMMIT
        and len(m.get("upstreamFilesSHA256", {})) == 69
        and len(expected) == len(m.get("correspondingBuildFiles", [])) == 35
        and ROUTES <= expected
        and not (expected & FORBIDDEN),
        "Q3C_PRODUCTION_MANIFEST_REQUIRED",
    )
    return m, p


def safe_rel(p):
    return (
        isinstance(p, str)
        and re.fullmatch(r"[A-Za-z0-9._/-]+", p) is not None
        and not p.startswith("/")
        and all(x not in ("", ".", "..") for x in p.split("/"))
    )


def build_control_lock(root, expected_head, modification_date):
    need(isinstance(expected_head, str) and SHA40_RE.fullmatch(expected_head) is not None, "EXPECTED_HEAD_SHA40")
    need(isinstance(modification_date, str) and datetime.date.fromisoformat(modification_date).isoformat() == modification_date, "ISO_MODIFICATION_DATE")
    manifest, _ = source_manifest(root)
    build_root = (root / "build").resolve(strict=True)
    digests = {}
    for rel in sorted(manifest["correspondingBuildFiles"]):
        need(safe_rel(rel), "UNSAFE_CONTROL_PATH")
        f = build_root / rel
        need(
            f.is_file()
            and not f.is_symlink()
            and f.resolve().is_relative_to(build_root)
            and not any(q.is_symlink() for q in f.parents if q.is_relative_to(build_root)),
            "Q3C_CONTROL_FILE_MISSING_OR_LINK",
        )
        digests[rel] = sha(f.read_bytes())
    return {
        "schema": "pgextwin.q3c-reviewed-control-lock/v1",
        "candidateSourceHead": expected_head,
        "modificationDate": modification_date,
        "buildFilesSHA256": digests,
    }


def verify_control_lock(root, lock_raw, expected_head):
    manifest, manifest_path = source_manifest(root)
    lock = parse(lock_raw)
    date = lock.get("modificationDate")
    need(
        lock.get("schema") == "pgextwin.q3c-reviewed-control-lock/v1"
        and lock.get("candidateSourceHead") == expected_head
        and isinstance(date, str)
        and datetime.date.fromisoformat(date).isoformat() == date,
        "Q3C_REVIEWED_CONTROL_LOCK_HEADER",
    )
    files_map = lock.get("buildFilesSHA256")
    need(type(files_map) is dict, "Q3C_CONTROL_LOCK_MAP")
    expected = set(manifest["correspondingBuildFiles"])
    need(set(files_map) == expected and ROUTES <= expected and not (expected & FORBIDDEN), "Q3C_CONTROL_ROSTER_MISMATCH")
    need(files_map["extensions/q3c/corresponding-source.json"] == sha(manifest_path.read_bytes()), "Q3C_MANIFEST_BYTE_IDENTITY")
    build_root = (root / "build").resolve(strict=True)
    for rel, expected_sha in files_map.items():
        need(safe_rel(rel) and isinstance(expected_sha, str) and SHA64_RE.fullmatch(expected_sha) is not None, "Q3C_CONTROL_ENTRY")
        f = build_root / rel
        need(
            f.is_file()
            and not f.is_symlink()
            and f.resolve().is_relative_to(build_root)
            and not any(q.is_symlink() for q in f.parents if q.is_relative_to(build_root)),
            "Q3C_CONTROL_FILE_MISSING_OR_LINK",
        )
        need(sha(f.read_bytes()) == expected_sha, "Q3C_CONTROL_HASH_DRIFT")
    return lock


def make_source_reference(root):
    manifest, _ = source_manifest(root)
    return {
        "schema": "pgextwin.q3c.pinned-source-reference/v1",
        "sourceRepository": "segasai/q3c",
        "sourceGitUrl": SOURCE,
        "sourceRef": f"v{VERSION}",
        "sourceCommit": COMMIT,
        "upstreamFilesSHA256": dict(sorted(manifest["upstreamFilesSHA256"].items())),
        "actualGitCheckoutVerified": False,
        "formalBindingCount": 0,
    }


def source_reference(root, obj):
    manifest, _ = source_manifest(root)
    need(
        obj.get("schema") == "pgextwin.q3c.pinned-source-reference/v1"
        and obj.get("sourceGitUrl") == SOURCE
        and obj.get("sourceCommit") == COMMIT
        and obj.get("upstreamFilesSHA256") == manifest["upstreamFilesSHA256"]
        and obj.get("actualGitCheckoutVerified") is False
        and obj.get("formalBindingCount") == 0,
        "EXACT_Q3C_SOURCE_REFERENCE",
    )
    return manifest


def make_notice_reference(root, slot_key, candidate_head):
    manifest, _ = source_manifest(root)
    ext = root / "build/extensions/q3c"
    decl = parse((ext / "extension.json").read_bytes())
    obs = {}
    for v in decl["license"]["files"]:
        p = v["repositoryPath"]
        b = (ext / p).read_bytes()
        if "upstreamPath" in v:
            need(sha(b) == manifest["upstreamFilesSHA256"][v["upstreamPath"]], "Q3C_UPSTREAM_LICENSE_BYTES")
        else:
            need(sha(b) == v["sha256"], "Q3C_PACKAGING_NOTICE_BYTES")
        obs[p] = {"origin": v.get("origin", "upstream"), **fact(b)}
    need(len(obs) == 2, "Q3C_EXACT_NOTICE_INPUT_COUNT")
    return {
        "schema": "pgextwin.q3c.notice-input-roster/v1",
        "slot": slot_key,
        "candidateHead": candidate_head,
        "sourceCommit": COMMIT,
        "members": obs,
        "actualFinalZipClosure": False,
        "formalBindingCount": 0,
    }


def notice_reference(root, source, notice, slot_key, candidate_head):
    source_reference(root, source)
    expected = make_notice_reference(root, slot_key, candidate_head)
    need(
        notice.get("schema") == expected["schema"]
        and notice.get("slot") == slot_key
        and notice.get("candidateHead") == candidate_head
        and notice.get("sourceCommit") == COMMIT
        and notice.get("members") == expected["members"]
        and notice.get("actualFinalZipClosure") is False
        and notice.get("formalBindingCount") == 0,
        "ACTUAL_Q3C_NOTICE_INPUT_ROSTER",
    )
    return expected["members"]


def prior_host_receipt(obj, key):
    need(
        obj.get("schema") == "pgextwin.static-local-original-receipt/v1"
        and obj.get("status") == "EXACT_STATIC_LOCAL_BYTES_ONLY"
        and obj.get("key") == key
        and obj.get("platformObserved") == "Windows"
        and obj.get("originalDeleted") is True
        and obj.get("bytesUploaded") is False
        and obj.get("formalBindingCount") == 0,
        "GENUINE_HOST_STATIC_RECEIPT",
    )
    return obj


def observed_isolation(obj):
    need(
        obj.get("schema") == "pgextwin.private-pgport-live/v1"
        and obj.get("status") == "PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL"
        and obj.get("repo") == "pgextwin/private-prep"
        and obj.get("port") == 15432
        and obj.get("formalBindingCount") == 0
        and all(
            obj.get(k) is True
            for k in (
                "netshObserved",
                "actualBindObserved",
                "actualPgStarted",
                "actualPgStopped",
                "ownedLoopbackObserved",
                "cleanupSafe",
            )
        ),
        "POSITIVE_PRIOR_PGPORT_OBSERVATION_REQUIRED",
    )


def git_env():
    e = {
        k: v
        for k, v in os.environ.items()
        if not any(t in k.upper() for t in ("TOKEN", "SECRET", "PASSWORD", "CREDENTIAL", "ASKPASS", "GIT_CONFIG", "GITHUB_", "ACTIONS_"))
    }
    e.update({
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_LFS_SKIP_SMUDGE": "1",
    })
    return e


def git(where, *args, timeout=60):
    p = subprocess.run(
        [
            "git",
            "--no-replace-objects",
            "-c",
            "credential.helper=",
            "-c",
            "http.followRedirects=false",
            "-c",
            "core.autocrlf=false",
            "-c",
            "core.eol=lf",
            "-C",
            str(where),
            *args,
        ],
        env=git_env(),
        capture_output=True,
        timeout=timeout,
    )
    need(p.returncode == 0, "PINNED_GIT_OPERATION_FAILED")
    return p.stdout


def acquire_source(root, work, prior):
    manifest = source_reference(root, prior)
    up = work / "upstream"
    up.mkdir(exist_ok=False)
    git(up, "init", "--quiet")
    # Fixed upstream Git URL and commit only; no tags, branches, credentials, or submodules.
    git(up, "fetch", "--quiet", "--depth=1", "--no-tags", "--no-recurse-submodules", SOURCE, COMMIT, timeout=180)
    need(git(up, "cat-file", "-t", COMMIT).strip() == b"commit", "ACTUAL_UPSTREAM_COMMIT_OBJECT")
    git(up, "checkout", "--quiet", "--detach", COMMIT)
    need(git(up, "rev-parse", "HEAD").strip().decode() == COMMIT, "ACTUAL_PINNED_GIT_HEAD")
    need(git(up, "status", "--porcelain", "--untracked-files=all") == b"", "ACTUAL_CLEAN_SOURCE_CHECKOUT")
    tracked = set(git(up, "ls-files", "-z").decode("utf-8").split("\0")) - {""}
    expected_map = manifest["upstreamFilesSHA256"]
    need(tracked == set(expected_map), "ACTUAL_Q3C_TRACKED_ROSTER")
    verified = {}
    for n, expected_sha in sorted(expected_map.items()):
        p = up / n
        need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(up.resolve()), "ACTUAL_SOURCE_REGULAR_MEMBER")
        raw = p.read_bytes()
        need(sha(raw) == expected_sha and git(up, "cat-file", "blob", COMMIT + ":" + n) == raw, "ACTUAL_GIT_SOURCE_BYTES")
        verified[n] = fact(raw)
    return up, {
        "status": "ACTUAL_PINNED_GIT_CHECKOUT_MATCH",
        "gitOrigin": SOURCE,
        "actualCommit": COMMIT,
        "matchedSourceFiles": len(verified),
        "sourceRosterSha256": sha(canonical(verified)),
        "actualGitCheckoutVerified": True,
        "formalBindingCount": 0,
    }
