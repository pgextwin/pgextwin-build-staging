#!/usr/bin/env python3
"""Render private effective recipes after the bridge preparation and runtime edits.

Run outside the candidate. Read a clean private checkout, compute the overlay
in memory and write only to a new private file. No Git changes or network.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = Path("metadata/final-private-prep")
PREPARERS = ("scripts/final-private-prep/prepare-seq1-dispatch.py",) + tuple(
    f"scripts/final-private-prep/{name}-runtime.py"
    for name in ("record16", "analyze", "timeseries"))
KEYS = ("common_candidate_files_sha256", "expected_sdk_bytes", "expected_sdk_sha256",
        "extension", "extension_tree_sha256", "manifest_sha256", "pg_major", "pg_version",
        "recipe_path", "reviewed_public_delivery_blob_refs", "slot_key", "source_identity")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(obj):
    return sha(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def facts(raw, prior):
    out = {"bytes": len(raw), "sha256": sha(raw)}
    if "blob" in prior:
        out["blob"] = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    return out


def render(private):
    raw = (private / META / "effective-recipes.json").read_bytes()
    # The public delivery index uses a different hash recipe. Never substitute
    # it or overlay these source files on top of a later private revision.
    need(sha(raw) == "f21aeec7b2f9700b93f4bef9003dd0ea8d3ca850fb35c65f73dd99ea1b18a7ee",
         "EXPECTED_1717DA22_PRIVATE_INDEX")
    index = json.loads(raw)
    rows = index["slots"]
    shared = index["sourceFilesShared"]
    need(index["formalBindingCount"] == index["actualRuntimeRecipeBindings"] == 0
         and len(rows) == len({r["slot_key"] for r in rows}) == 296, "PRIVATE_BASE_REQUIRED")
    roster = json.loads((private / META / "q3c-control-roster-candidate.json").read_bytes())
    pins = roster["buildFilesSHA256"]
    need(len(pins) == 35 and all(sha((private / "build" / k).read_bytes()) == v
                                for k, v in pins.items()), "PRIVATE_Q3C_DRIFT")
    for name, prior in shared.items():
        need(facts((private / name).read_bytes(), prior) == prior, "PRIVATE_SHARED_FILE_DRIFT")
    before = digest(shared)
    for row in rows:
        need(sha((private / "build" / row["recipe_path"]).read_bytes()) == row["manifest_sha256"]
             and row["common_candidate_files_sha256"] == before
             and row["effective_recipe_sha256"] == digest({k: row[k] for k in KEYS}),
             "PRIVATE_RECIPE_DRIFT")
    for name in (*PREPARERS, "scripts/final-private-prep/test-bridge-first-inputs.py",
                 "scripts/final-private-prep/timeseries-runtime/probe.py"):
        shared[name] = facts((ROOT / name).read_bytes(), shared[name])
    after = digest(shared)
    for row in rows:
        row["common_candidate_files_sha256"] = after
        row["effective_recipe_sha256"] = digest({k: row[k] for k in KEYS})
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-base", type=Path, required=True)
    parser.add_argument("--private-out", type=Path, required=True)
    args = parser.parse_args()
    need(not args.private_out.resolve().is_relative_to(ROOT), "PRIVATE_OUTPUT_OUTSIDE_STAGING")
    index = render(args.private_base)
    raw = (json.dumps(index, sort_keys=True, indent=2) + "\n").encode()
    with os.fdopen(os.open(args.private_out, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as f:
        f.write(raw)
    print(json.dumps({"privateIndexSha256": sha(raw), "slots": len(index["slots"]),
                      "shared": len(index["sourceFilesShared"]),
                      "commonSha256": digest(index["sourceFilesShared"]), "formalBindingCount": 0}))


if __name__ == "__main__":
    main()
