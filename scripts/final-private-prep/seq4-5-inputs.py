#!/usr/bin/env python3
"""RUM seq2/4 fixed retained reference for same-Run diagnostic input.
This module never acquires an original, dispatches, creates an approval, or
claims a retained source reference is an actual Windows checkout/build.
"""
import hashlib, io, json, pathlib, tarfile

RUM_COMMIT = "d66640112d88572d21dc93ff873cafe3b11c9521"
RUM_URL = "https://github.com/postgrespro/rum.git"
RUM_TAR_SHA = "2f8d691ae675c8caaaefe20b67c14a0c3976b45b7b3b32f1e1f450050094041b"
RUM_TAR_BYTES = 558950
SCHEMA = "pgextwin.retained-source-reference/v1"
RUM_COUNT = 143

def need(ok, code):
    if not ok:
        raise ValueError(code)

def fact(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def candidate_inputs(root):
    ext = pathlib.Path(root) / "build/extensions/rum"
    lock = json.loads((ext / "final-ten-input-lock.json").read_bytes())
    manifest = json.loads((ext / "extension.json").read_bytes())
    need(lock["schema"] == "pgextwin.final-ten-adapter-input-lock/v1"
         and lock["extension"] == "rum" and lock["sourceCommit"] == RUM_COMMIT
         and lock["sourceTar"] == {"bytes": RUM_TAR_BYTES, "sha256": RUM_TAR_SHA}
         and len(lock["sourceFiles"]) == RUM_COUNT
         and manifest["name"] == "rum"
         and manifest["upstream"]["repository"] == "postgrespro/rum"
         and manifest["upstream"]["commit"] == RUM_COMMIT,
         "RUM_FIXED_RETAINED_SOURCE_AND_MANIFEST")
    return ext, lock, manifest

def notice_inputs(ext, lock, manifest):
    records = {}
    for v in manifest["license"]["files"]:
        name = v["repositoryPath"]
        actual = fact((ext / name).read_bytes())
        if "upstreamPath" in v:
            need(actual == lock["sourceFiles"][v["upstreamPath"]],
                 "RUM_RETAINED_UPSTREAM_LICENSE_BYTES")
        else:
            need(actual["sha256"] == v["sha256"], "RUM_PACKAGING_LICENSE_BYTES")
        need(name not in records, "RUM_DUPLICATE_LICENSE_MEMBER")
        records[name] = {"origin": v.get("origin", "upstream"), **actual}
    need(set(records) == {"licenses/LICENSE"}, "RUM_EXACT_LICENSE_INPUT_ROSTER")
    return records

def source_reference(root, obj):
    ext, lock, manifest = candidate_inputs(root)
    need(obj["schema"] == SCHEMA and obj["sourceCommit"] == RUM_COMMIT
         and obj["sourceArchive"] == lock["sourceTar"]
         and obj["sourceRoster"] == lock["sourceFiles"]
         and obj["actualGitCheckoutVerified"] is False,
         "EXACT_RUM_RETAINED_SOURCE_REFERENCE")
    return lock

def notice_reference(root, source, notice):
    ext, lock, manifest = candidate_inputs(root)
    source_reference(root, source)
    obs = notice_inputs(ext, lock, manifest)
    need(source["noticeInputRoster"] == obs and notice["members"] == obs
         and notice["actualFinalZipClosure"] is False,
         "ACTUAL_RUM_LICENSE_INPUT_ROSTER")
    return obs

def generate_source_reference(root, raw):
    """Recompute a private reference from already-retained original tar bytes."""
    ext, lock, manifest = candidate_inputs(root)
    need(fact(raw) == lock["sourceTar"], "ACTUAL_RUM_RETAINED_ARCHIVE_BYTES")
    prefix = "rum-" + RUM_COMMIT + "/"
    found = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        for member in archive:
            if member.isdir():
                continue
            need(member.isfile() and member.name.startswith(prefix),
                 "RUM_RETAINED_REGULAR_MEMBER")
            name = member.name[len(prefix):]
            need(name and name not in found, "RUM_RETAINED_UNIQUE_MEMBER")
            f = archive.extractfile(member)
            need(f is not None, "RUM_RETAINED_MEMBER_BYTES")
            found[name] = fact(f.read())
    need(found == lock["sourceFiles"], "ACTUAL_RUM_RETAINED_ALL_MEMBER_BYTES")
    obj = {"schema": SCHEMA, "sourceCommit": RUM_COMMIT,
           "sourceArchive": fact(raw), "sourceRoster": found,
           "exactSourceLockEntries": len(found),
           "noticeInputRoster": notice_inputs(ext, lock, manifest),
           "actualGitCheckoutVerified": False,
           "actualWindowsToolchainVerified": False, "formalBindingCount": 0}
    source_reference(root, obj)
    return obj
