#!/usr/bin/env python3
"""Materialize the already-reviewed Catalog patch as a reproducible local Git commit.
No checkout, ref update, Git push, workflow dispatch, signature or release.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
BASE = "75b7d405f459c2a9afac62feb8b08974f950b27c"
PATCH_SHA256 = "a68cc5e4ebd5257840c7f1136984c02111cbbc9a17a2ec7a6fbf32f15f33a364"
REF = "candidate/pg-statsinfo-monitoring-catalog-install-v1"
IDENTITY = "pgextwin fixture candidate"
EMAIL = "candidate@example.invalid"
DATE = "2026-12-28T21:15:31+00:00"
MESSAGE = b"candidate: pg_statsinfo exact monitoring install contract (Catalog/CLI)\n"


def require(ok: bool, detail: str) -> None:
    if not ok:
        raise ValueError(detail)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def materialize(repo: Path, delivery: dict, patch: bytes) -> dict:
    require(delivery["baseCommit"] == BASE, "Catalog base mismatch")
    require(delivery["catalogRepository"] == "pgextwin/catalog" and delivery["catalogRepositoryId"] == 1512723737,
            "Catalog identity mismatch")
    require(sha256(patch) == PATCH_SHA256 == delivery["patchSha256"] and len(patch) == delivery["patchBytes"],
            "Reviewed patch byte/hash mismatch")
    files = {row["path"]: row for row in delivery["files"]}
    require(len(files) == len(delivery["files"]) == 11, "Reviewed file scope mismatch")
    env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_INDEX_FILE"):
        env.pop(key, None)
    env.update(GIT_AUTHOR_NAME=IDENTITY, GIT_COMMITTER_NAME=IDENTITY,
               GIT_AUTHOR_EMAIL=EMAIL, GIT_COMMITTER_EMAIL=EMAIL,
               GIT_AUTHOR_DATE=DATE, GIT_COMMITTER_DATE=DATE)
    # An independent temporary index keeps the caller's index and checkout unchanged.
    with tempfile.TemporaryDirectory(prefix="pgextwin-catalog-index-") as temp:
        env["GIT_INDEX_FILE"] = str(Path(temp) / "index")

        def git(*args: str, data: bytes | None = None) -> bytes:
            return subprocess.run(
                ["git", "-C", str(repo), "-c", "core.autocrlf=false",
                 "-c", "commit.gpgsign=false", "-c", "i18n.commitEncoding=UTF-8", *args],
                input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                env=env, check=True,
            ).stdout

        require(git("rev-parse", "HEAD").strip().decode() == BASE,
                "Use an isolated checkout at the pinned Catalog base")
        require(git("rev-parse", "--show-object-format").strip() == b"sha1",
                "Catalog Git object algorithm mismatch")
        git("read-tree", BASE)
        for path, pin in files.items():
            require(sha256(git("show", BASE + ":" + path)) == pin["preSha256"],
                    "Preimage mismatch: " + path)
        git("apply", "--cached", "--check", "-", data=patch)
        git("apply", "--cached", "-", data=patch)
        changed = git("diff", "--cached", "--name-only", "-z", BASE).decode().split("\0")
        require(set(p for p in changed if p) == set(files), "Changed path set differs from reviewed patch")
        for path, pin in files.items():
            raw = git("show", ":" + path)
            require(sha256(raw) == pin["postSha256"] and len(raw) == pin["postBytes"],
                    "Postimage mismatch: " + path)
        tree = git("write-tree").strip().decode()
        commit = git("commit-tree", tree, "-p", BASE, data=MESSAGE).strip().decode()
        require(git("rev-parse", commit + "^{tree}").strip().decode() == tree, "Commit tree mismatch")
        require(git("rev-parse", commit + "^").strip().decode() == BASE, "Commit parent mismatch")
        raw_commit = git("cat-file", "commit", commit)
        require(git("hash-object", "-t", "commit", "--stdin", data=raw_commit).strip().decode() == commit,
                "Git raw commit object hash mismatch")
        git("apply", "--cached", "--reverse", "--check", "-", data=patch)
        git("apply", "--cached", "--reverse", "-", data=patch)
        require(git("write-tree") == git("rev-parse", BASE + "^{tree}"), "Reverse did not restore base tree")
    return {"base": BASE, "tree": tree, "commit": commit, "ref": REF,
            "workflow": "cli-contract-fixtures.yml", "inputs": {"expected_commit": commit},
            "postimages": len(files), "indexReversed": True,
            "pushed": False, "dispatched": False}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True, help="Isolated Catalog checkout at its pinned base")
    args = parser.parse_args()
    delivery = json.loads((HERE / "execution-input.json").read_bytes())
    result = materialize(args.repo.resolve(), delivery, (HERE / "catalog-candidate.patch").read_bytes())
    expected = delivery["reproducibleCommit"]
    require(result["commit"] == expected["commit"] and result["tree"] == expected["tree"]
            and result["ref"] == expected["ref"], "Reproduced commit/tree/ref mismatch")
    require(delivery["dispatch"]["inputs"]["expected_commit"] == result["commit"] and
            delivery["dispatch"]["ref"] == REF, "Pinned dispatch input mismatch")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
