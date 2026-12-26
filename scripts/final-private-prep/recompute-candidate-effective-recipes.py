#!/usr/bin/env python3
"""Offline deterministic effective-recipe recalculation for candidate/final-296-v1.

Binds all 296 slots from metadata/final-private-prep/effective-recipes-delivery-index.json
to the exact SHA-256 digests of the shared candidate files introduced/updated across
#842 + #847 + #850 + #926 + #929. Purely local/offline: no network, no dispatch,
no approval, formalBindingCount = 0.
"""
import argparse
import hashlib
import json
import pathlib
import re

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_INDEX = REPO_ROOT / "metadata/final-private-prep/effective-recipes-delivery-index.json"
DEFAULT_Q3C_ROSTER = REPO_ROOT / "metadata/final-private-prep/q3c-control-roster-candidate.json"

SHARED_CANDIDATE_FILES = (
    ".github/workflows/central-extension-attested.yml",
    ".github/workflows/record16-extension-attested.yml",
    ".github/workflows/single-slot-final.yml",
    "build/scripts/invoke-final-private-diagnostic.ps1",
    "metadata/final-private-prep/q3c-control-roster-candidate.json",
    "metadata/final-private-prep/slot-plan.json",
    "scripts/final-private-prep/analyze-runtime.py",
    "scripts/final-private-prep/same-run-own-package-artifact.py",
    "scripts/final-private-prep/single-slot-final.py",
    "scripts/final-private-prep/timeseries-runtime.py",
)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def canon_bytes(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def hex64(value) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def verify_q3c_roster(repo_root: pathlib.Path, roster_path: pathlib.Path | None = None) -> dict:
    rp = roster_path or (repo_root / "metadata/final-private-prep/q3c-control-roster-candidate.json")
    roster = json.loads(rp.read_bytes().decode("utf-8"))
    files = roster.get("buildFilesSHA256")
    need(isinstance(files, dict) and len(files) == 35, "Q3C_ROSTER_35_FILES_REQUIRED")
    need(roster.get("actualWindowsControlProof") == 0, "Q3C_ROSTER_PROOF_ZERO_REQUIRED")
    checked = 0
    for rel, expected_sha in files.items():
        need(hex64(expected_sha), f"Q3C_ROSTER_BAD_SHA:{rel}")
        target = repo_root / "build" / rel
        if target.is_file():
            actual = sha256_bytes(target.read_bytes())
            need(actual == expected_sha, f"Q3C_ROSTER_SHA_MISMATCH:{rel}")
            checked += 1
    driver_rel = "scripts/invoke-final-private-diagnostic.ps1"
    driver_path = repo_root / "build" / driver_rel
    need(driver_path.is_file(), "Q3C_DRIVER_FILE_MISSING")
    driver_sha = sha256_bytes(driver_path.read_bytes())
    need(driver_sha == files[driver_rel], "Q3C_DRIVER_SHA_MISMATCH")
    return {
        "totalEntries": len(files),
        "stagedVerifiedEntries": checked,
        "driverSha256": driver_sha,
    }


def compute_shared_files_digest(
    repo_root: pathlib.Path,
    shared_files: tuple[str, ...] = SHARED_CANDIDATE_FILES,
) -> tuple[dict[str, str], str]:
    file_hashes: dict[str, str] = {}
    for rel in sorted(shared_files):
        p = repo_root / rel
        need(p.is_file() and not p.is_symlink(), f"SHARED_CANDIDATE_FILE_MISSING:{rel}")
        file_hashes[rel] = sha256_bytes(p.read_bytes())
    common_sha = sha256_bytes(canon_bytes(file_hashes))
    return file_hashes, common_sha


def recompute_effective_recipes(
    repo_root: pathlib.Path = REPO_ROOT,
    index_path: pathlib.Path | None = None,
    shared_files: tuple[str, ...] = SHARED_CANDIDATE_FILES,
) -> dict:
    idx_path = index_path or (repo_root / "metadata/final-private-prep/effective-recipes-delivery-index.json")
    data = json.loads(idx_path.read_bytes().decode("utf-8"))
    need(
        data.get("schema") == "pgextwin.private-prep-candidate-effective-recipe/v1",
        "INVALID_EFFECTIVE_RECIPE_SCHEMA",
    )
    need(data.get("actualRuntimeRecipeBindings") == 0, "RUNTIME_BINDINGS_MUST_BE_ZERO")
    need(data.get("formalBindingCount") == 0, "FORMAL_BINDING_COUNT_MUST_BE_ZERO")
    slots = data.get("slots")
    need(isinstance(slots, list) and len(slots) == 296, "EXACT_296_SLOTS_REQUIRED")
    need(len({s["slot_key"] for s in slots}) == 296, "UNIQUE_296_SLOT_KEYS_REQUIRED")

    q3c_summary = verify_q3c_roster(repo_root)
    file_hashes, common_sha = compute_shared_files_digest(repo_root, shared_files)

    staged_manifests_verified = 0
    recomputed_slots = []
    for row in slots:
        need(hex64(row.get("manifest_sha256")), f"INVALID_MANIFEST_SHA:{row.get('slot_key')}")
        need(hex64(row.get("effective_recipe_sha256")), f"INVALID_BASE_RECIPE_SHA:{row.get('slot_key')}")
        manifest_file = repo_root / "build" / row["recipe_path"]
        if manifest_file.is_file():
            actual_manifest_sha = sha256_bytes(manifest_file.read_bytes())
            need(
                actual_manifest_sha == row["manifest_sha256"],
                f"MANIFEST_SHA256_MISMATCH:{row['slot_key']}",
            )
            staged_manifests_verified += 1

        material = {
            "slot_key": row["slot_key"],
            "pg_major": row["pg_major"],
            "pg_version": row["pg_version"],
            "extension": row["extension"],
            "recipe_path": row["recipe_path"],
            "manifest_sha256": row["manifest_sha256"],
            "upstream_commit": row["upstream_commit"],
            "upstream_ref": row["upstream_ref"],
            "expected_sdk_sha256": row["expected_sdk_sha256"],
            "expected_sdk_bytes": row["expected_sdk_bytes"],
            "common_candidate_files_sha256": common_sha,
        }
        new_sha = sha256_bytes(canon_bytes(material))
        updated = dict(row)
        updated["base_effective_recipe_sha256"] = row["effective_recipe_sha256"]
        updated["effective_recipe_sha256"] = new_sha
        recomputed_slots.append(updated)

    return {
        "schema": "pgextwin.private-prep-candidate-effective-recipe/v1",
        "status": "CANDIDATE_HOLD_LIVE_01_APPLIED_RECOMPUTED_OFFLINE_ONLY",
        "sourceFilesShared": file_hashes,
        "common_candidate_files_sha256": common_sha,
        "q3cControlRosterSummary": q3c_summary,
        "stagedManifestsVerified": staged_manifests_verified,
        "slots": recomputed_slots,
        "actualRuntimeRecipeBindings": 0,
        "formalBindingCount": 0,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Recompute 296-slot candidate effective recipes offline.")
    ap.add_argument("--repo-root", type=pathlib.Path, default=REPO_ROOT)
    ap.add_argument("--index", type=pathlib.Path, default=None)
    ap.add_argument("--out", type=pathlib.Path, default=None)
    args = ap.parse_args()

    out_doc = recompute_effective_recipes(repo_root=args.repo_root, index_path=args.index)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(out_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    pg_cron16 = next(s for s in out_doc["slots"] if s["slot_key"] == "pg_cron|16")
    print(
        json.dumps(
            {
                "slots": len(out_doc["slots"]),
                "stagedManifestsVerified": out_doc["stagedManifestsVerified"],
                "commonCandidateFilesSha256": out_doc["common_candidate_files_sha256"],
                "driverSha256": out_doc["q3cControlRosterSummary"]["driverSha256"],
                "pgCron16BaseEffectiveRecipeSha256": pg_cron16["base_effective_recipe_sha256"],
                "pgCron16EffectiveRecipeSha256": pg_cron16["effective_recipe_sha256"],
                "formalBindingCount": out_doc["formalBindingCount"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
