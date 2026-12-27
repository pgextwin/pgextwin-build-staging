#!/usr/bin/env python3
"""Generate clean Q3C lock and frame metadata from actual bytes. No approvals or dispatch."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

Q3C_COMMIT = "36a237667878cb8e8ece5fe98cc0d703cb056a28"
PROFILE = "extensions/q3c/corresponding-source.json"
RECIPE = "extensions/q3c/extension.json"
WORKFLOW = ".github/workflows/build-extension.yml"
SHA40 = re.compile(r"[0-9a-f]{40}\Z")
SHA64 = re.compile(r"[0-9a-f]{64}\Z")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def git(root, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), *args])

def safe_path(root, relative):
    p = PurePosixPath(relative)
    need(relative == p.as_posix() and not p.is_absolute()
         and re.fullmatch(r"[A-Za-z0-9._/-]+", relative)
         and all(x not in ("", ".", "..") for x in p.parts),
         "UNSAFE_CONTROL_PATH")
    path = root.joinpath(*p.parts)
    need(path.is_file() and not path.is_symlink()
         and path.resolve().is_relative_to(root)
         and not any(x.is_symlink() for x in path.parents if x.is_relative_to(root)),
         "CONTROL_FILE_MISSING_OR_LINK:" + relative)
    return path

def git_bytes(root, head, relative):
    p = safe_path(root, relative)
    raw = p.read_bytes()
    need(raw == git(root, "cat-file", "blob", head + ":" + relative),
         "WORKTREE_CONTROL_DIFFERS_FROM_NEW_HEAD:" + relative)
    return raw

def write_exclusive(path, raw):
    with path.open("xb") as f:
        f.write(raw)
    try:
        path.chmod(0o600)
    except OSError:
        pass

def sdk_facts(major, pg_version, metadata, archive=None):
    # Explicit projection of a real, measured SDK receipt. Not an approval.
    need(type(metadata["pgMajor"]) is int and metadata["pgMajor"] == major
         and metadata["pgVersion"] == pg_version,
         "SDK_METADATA_SLOT_OR_VERSION")
    need(isinstance(metadata["sha256"], str) and SHA64.fullmatch(metadata["sha256"])
         and type(metadata["bytes"]) is int and metadata["bytes"] > 0,
         "SDK_METADATA_MEASURED_FACTS_REQUIRED")
    if archive is not None:
        h = hashlib.sha256()
        count = 0
        with archive.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                h.update(block)
                count += len(block)
        need(h.hexdigest() == metadata["sha256"] and count == metadata["bytes"],
             "SDK_ARCHIVE_OBSERVATION_MISMATCH")
    return {"sha256": metadata["sha256"], "bytes": metadata["bytes"]}

def prepare(root, expected_head, major, sdk_metadata, out, sdk_archive=None,
            modification_date=None):
    root = root.resolve(strict=True)
    need(SHA40.fullmatch(expected_head) and
         git(root, "rev-parse", "HEAD").decode().strip() == expected_head,
         "ACTUAL_NEW_CLEAN_HEAD_REQUIRED")
    # The clean route exists only after #1371 is applied and reviewed.
    profile_raw = git_bytes(root, expected_head, PROFILE)
    profile = json.loads(profile_raw)
    need(profile["schema"] == "pgextwin.q3c-corresponding-source/v3"
         and profile["upstreamCommit"] == Q3C_COMMIT,
         "EXISTING_Q3C_PROFILE_REQUIRED")
    controls = profile["correspondingBuildFiles"]
    need(len(controls) == len(set(controls)) == 35 and WORKFLOW in controls,
         "REVIEWED_35_CONTROL_PROFILE_REQUIRED")
    need(".github/workflows/central-extension-attested.yml" not in controls
         and "scripts/invoke-final-private-diagnostic.ps1" not in controls,
         "NOT_CLEAN_PROFILE")
    digests = {p: sha(git_bytes(root, expected_head, p)) for p in sorted(controls)}
    recipe_raw = git_bytes(root, expected_head, RECIPE)
    recipe = json.loads(recipe_raw)
    need(recipe["name"] == "q3c" and recipe["upstream"]["commit"] == Q3C_COMMIT
         and recipe["upstream"]["ref"] == "v2.0.6"
         and major in recipe["postgresql"]["majors"], "Q3C_PIN_OR_SLOT")
    pg = json.loads(git_bytes(root, expected_head, "metadata/postgresql.json"))
    rows = [row for row in pg["postgresql"] if row["major"] == major]
    need(len(rows) == 1, "PG_SLOT_NOT_UNIQUE")
    version = rows[0]["minor"]
    observed = sdk_facts(major, version, sdk_metadata, sdk_archive)

    # The historical helper accepts an actual ISO modification date. Default
    # to the reviewed clean candidate's commit date, or use the recorded date.
    date = modification_date or git(root, "show", "-s", "--format=%cs", expected_head).decode().strip()
    need(datetime.date.fromisoformat(date).isoformat() == date, "MODIFICATION_DATE")
    lock = {
        "schema": "pgextwin.q3c-reviewed-control-lock/v1",
        "candidateSourceHead": expected_head,
        "modificationDate": date,
        "buildFilesSHA256": digests,
    }
    lock_raw = canonical(lock) + b"\n"
    # Reuse the historical canonical effective-recipe material fields, but
    # calculate common bytes from the actual clean controls, never old pins.
    # This identifies this clean recipe, not an original private receipt.
    common = sha(canonical(digests))
    material = {
        "slot_key": "q3c|" + str(major), "pg_major": major, "pg_version": version,
        "extension": "q3c", "recipe_path": RECIPE, "manifest_sha256": sha(recipe_raw),
        "upstream_commit": Q3C_COMMIT, "upstream_ref": recipe["upstream"]["ref"],
        "expected_sdk_sha256": observed["sha256"], "expected_sdk_bytes": observed["bytes"],
        "common_candidate_files_sha256": common,
    }
    frame = {
        "schema": "pgextwin.final-candidate-private-frame/v1",
        "slot_key": material["slot_key"], "mode": "BUILD_COMPARE",
        "candidate_source_head": expected_head,
        "effective_recipe_sha256": sha(canonical(material)),
        "extension_upstream_commit": Q3C_COMMIT,
        "q3c_control_lock_sha256": sha(lock_raw), "sdk": observed,
    }
    frame_raw = canonical(frame) + b"\n"
    out = out.resolve()
    need(not out.is_relative_to(root), "KEEP_FRAME_OUTSIDE_PUBLIC_CHECKOUT")
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    write_exclusive(out / "q3c-control-lock.json", lock_raw)
    write_exclusive(out / "private-frame.json", frame_raw)
    write_exclusive(out / "recipe-material.json", canonical(material)+b"\n")
    result = {
        "slot": frame["slot_key"], "candidateHead": expected_head,
        "controlCount": len(digests), "lockSha256": sha(lock_raw),
        "frameSha256": sha(frame_raw), "effectiveRecipeSha256": frame["effective_recipe_sha256"],
        "sdkArchiveRehashed": sdk_archive is not None,
        "genuineApprovalCreated": False, "dispatch": False, "formalBindingCount": 0,
    }
    write_exclusive(out / "generation-receipt.json", canonical(result)+b"\n")
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--clean-root", type=Path, required=True)
    p.add_argument("--expected-head", required=True)
    p.add_argument("--pg-major", type=int, choices=range(15,20), required=True)
    p.add_argument("--sdk-metadata", type=Path, required=True)
    p.add_argument("--sdk-archive", type=Path)
    p.add_argument("--modification-date")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    result = prepare(a.clean_root, a.expected_head, a.pg_major,
                     json.loads(a.sdk_metadata.read_bytes()), a.out,
                     a.sdk_archive, a.modification_date)
    print(json.dumps(result, sort_keys=True))

if __name__ == "__main__":
    main()
