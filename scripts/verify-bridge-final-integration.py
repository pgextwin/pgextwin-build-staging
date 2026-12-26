#!/usr/bin/env python3
"""Verify bridge final integration (1/1) and combined candidate-freeze readiness.

Offline only. No network, Git push, merge, dispatch, signing or formal action.
Never writes private originals or generated private indexes inside staging.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "docs/bridge-final-integration/manifest.json"
META = Path("metadata/final-private-prep")
RECIPE_KEYS = (
    "common_candidate_files_sha256",
    "expected_sdk_bytes",
    "expected_sdk_sha256",
    "extension",
    "extension_tree_sha256",
    "manifest_sha256",
    "pg_major",
    "pg_version",
    "recipe_path",
    "reviewed_public_delivery_blob_refs",
    "slot_key",
    "source_identity",
)


def need(ok, code):
    if not ok:
        raise ValueError(code)


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def digest(obj) -> str:
    return sha(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def facts(raw: bytes, prior: dict) -> dict:
    out = {"bytes": len(raw), "sha256": sha(raw)}
    if "blob" in prior:
        out["blob"] = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    return out


def load_manifest(path: Path = MANIFEST_PATH) -> dict:
    raw = path.read_bytes()
    data = json.loads(raw)
    need(data.get("schema") == "pgextwin.bridge-final-integration-freeze-manifest/v1",
         "MANIFEST_SCHEMA")
    need(data.get("outOfScopeHeldCounters", {}).get("formalBindingCount") == 0,
         "FORMAL_BINDING_MUST_BE_ZERO")
    need(data.get("bridgeFinalIntegration") == {
        "numerator": 1,
        "denominator": 1,
        "status": "COMPLETE_IMPLEMENTATION_AND_OFFLINE_VERIFICATION",
    }, "BRIDGE_INTEGRATION_STATUS")
    return data


def verify_staging(root: Path = ROOT, manifest_path: Path | None = None) -> dict:
    mpath = manifest_path or (root / "docs/bridge-final-integration/manifest.json")
    m = load_manifest(mpath)
    need(not (root / META / "effective-recipes.json").exists(),
         "NO_PRIVATE_INDEX_IN_STAGING")
    bases = m["bases"]
    pins_raw = (root / bases["bridgeScopedPinsPath"]).read_bytes()
    need(sha(pins_raw) == bases["bridgeScopedPinsSha256"], "SCOPED_PINS_SHA256")
    pins = json.loads(pins_raw)
    ops = pins["operations"]
    need(pins["formalBindingCount"] == 0 and pins["dispatches"] == 0
         and len(ops) == 24
         and sum(1 for o in ops if o["mode"] == "BUILD_COMPARE") == 12
         and sum(1 for o in ops if o["mode"] != "BUILD_COMPARE") == 12,
         "SCOPED_PINS_24_OPERATIONS")

    for wf_rel, expected_sha in m["workflowSha256"].items():
        need(sha((root / wf_rel).read_bytes()) == expected_sha, f"WORKFLOW_SHA:{wf_rel}")

    overlay = m["candidateOverlayFiles"]
    need(len(overlay) == 8
         and sum(1 for e in overlay if e["inSourceFilesShared"]) == 7,
         "OVERLAY_FILE_COUNTS")
    for entry in overlay:
        raw = (root / entry["path"]).read_bytes()
        need(len(raw) == entry["bytes"] and sha(raw) == entry["sha256"],
             f"OVERLAY_FILE_PIN:{entry['path']}")

    wl = m["witnessLock"]
    lock_json_raw = (root / META / "plpgsql-http-runtime-fixed-inputs.json").read_bytes()
    need(sha(lock_json_raw) == wl["newLockSha256"], "WITNESS_LOCK_JSON_SHA256")
    lock_doc = json.loads(lock_json_raw)
    need(lock_doc["formalBindingCount"] == 0 and len(lock_doc["slots"]) == 9,
         "WITNESS_LOCK_SLOTS")
    for slot, expected_run in wl["plpgsqlRuns"].items():
        row = lock_doc["slots"][slot]
        need(row["producerHead"] == wl["plpgsqlProducerHead"]
             and row["producerRun"] == expected_run,
             f"WITNESS_PLPGSQL_SLOT:{slot}")
    for slot in wl["httpSlotsPreserved"]:
        need(slot in lock_doc["slots"] and lock_doc["slots"][slot]["extension"] == "http",
             f"WITNESS_HTTP_SLOT:{slot}")
    need("http|16" not in lock_doc["slots"], "HTTP16_MUST_REMAIN_EXCLUDED")

    wl_py = (root / "scripts/final-private-prep/plpgsql-http-runtime-inputs.py").read_text(encoding="utf-8")
    match = re.search(r'^LOCK\s*=\s*"([0-9a-f]{64})"$', wl_py, re.MULTILINE)
    need(match is not None and match.group(1) == wl["newLockSha256"], "WITNESS_LOCK_CONSTANT")

    driver_staging_sha = sha((root / bases["privateDriverPath"]).read_bytes())
    need(driver_staging_sha == bases["public930DriverSha256"]
         and driver_staging_sha != bases["privateDriverSha256"],
         "STAGING_DRIVER_SEPARATION")

    return {
        "status": "PASS_STAGING",
        "bridgeFinalIntegration": "1/1",
        "overlayFilesVerified": len(overlay),
        "workflowsVerified": len(m["workflowSha256"]),
        "scopedOperations": len(ops),
        "witnessLockSha256": wl["newLockSha256"],
        "formalBindingCount": 0,
    }


def _recompute(index: dict, overlay_root: Path, shared_paths: list[str]) -> tuple[dict, bytes, str, str]:
    cloned = json.loads(json.dumps(index))
    shared = cloned["sourceFilesShared"]
    for rel in shared_paths:
        need(rel in shared, f"NOT_IN_SOURCE_FILES_SHARED:{rel}")
        shared[rel] = facts((overlay_root / rel).read_bytes(), shared[rel])
    common = digest(shared)
    for row in cloned["slots"]:
        row["common_candidate_files_sha256"] = common
        row["effective_recipe_sha256"] = digest({k: row[k] for k in RECIPE_KEYS})
    raw = (json.dumps(cloned, sort_keys=True, indent=2) + "\n").encode()
    return cloned, raw, common, sha(raw)


def _check_q3c_and_recipes(candidate_dir: Path, expected_index_sha: str, expected_common_sha: str) -> dict:
    raw = (candidate_dir / META / "effective-recipes.json").read_bytes()
    need(sha(raw) == expected_index_sha, "CANDIDATE_INDEX_SHA256")
    index = json.loads(raw)
    rows = index["slots"]
    shared = index["sourceFilesShared"]
    need(index["formalBindingCount"] == 0 and index["actualRuntimeRecipeBindings"] == 0
         and len(rows) == len({r["slot_key"] for r in rows}) == 296
         and len(shared) == 148,
         "CANDIDATE_INDEX_COUNTS")
    roster = json.loads((candidate_dir / META / "q3c-control-roster-candidate.json").read_bytes())
    pins = roster["buildFilesSHA256"]
    need(len(pins) == 35
         and all(sha((candidate_dir / "build" / k).read_bytes()) == v for k, v in pins.items()),
         "PRIVATE_Q3C_35_PINS")
    for name, prior in shared.items():
        need(facts((candidate_dir / name).read_bytes(), prior) == prior,
             f"PRIVATE_SHARED_DRIFT:{name}")
    common = digest(shared)
    need(common == expected_common_sha, "CANDIDATE_COMMON_SHA256")
    for row in rows:
        need(sha((candidate_dir / "build" / row["recipe_path"]).read_bytes()) == row["manifest_sha256"]
             and row["common_candidate_files_sha256"] == common
             and row["effective_recipe_sha256"] == digest({k: row[k] for k in RECIPE_KEYS}),
             f"CANDIDATE_RECIPE_DRIFT:{row['slot_key']}")
    return index


def verify_private(
    private_base: Path,
    root: Path = ROOT,
    manifest_path: Path | None = None,
    private_out: Path | None = None,
    materialize_scratch: Path | None = None,
) -> dict:
    verify_staging(root, manifest_path)
    m = load_manifest(manifest_path or (root / "docs/bridge-final-integration/manifest.json"))
    bases = m["bases"]

    index = _check_q3c_and_recipes(
        private_base,
        bases["privateBaseEffectiveRecipesSha256"],
        bases["privateBaseCommonSha256"],
    )

    for rel, expected_sha in m["preservedPrivateOriginals"].items():
        need(sha((private_base / rel).read_bytes()) == expected_sha,
             f"PRESERVED_PRIVATE_ORIGINAL:{rel}")

    for wf_rel, expected_sha in m["workflowSha256"].items():
        need(sha((private_base / wf_rel).read_bytes()) == expected_sha,
             f"PRIVATE_WORKFLOW_MATCH:{wf_rel}")

    own_pkg_rel = "scripts/final-private-prep/same-run-own-package-artifact.py"
    need(sha((private_base / own_pkg_rel).read_bytes()) == sha((root / own_pkg_rel).read_bytes()),
         "OWN_PACKAGE_HELPER_MATCH")
    ssf_text = (private_base / "scripts/final-private-prep/single-slot-final.py").read_text(encoding="utf-8")
    need("def project_build_compare_stage(" in ssf_text
         and 'result["stage"]["installedMemberCount"]' in ssf_text
         and "ACTUAL_BUILD_PREFLIGHT_READBACK_BINDING" in ssf_text,
         "SINGLE_SLOT_FINAL_850_929_WIRE")

    bridge6 = [e["path"] for e in m["candidateOverlayFiles"] if e["group"] == "bridge-956-965"]
    need(len(bridge6) == 6, "BRIDGE6_COUNT")
    _, _, common6, idx6_sha = _recompute(index, root, bridge6)
    p6 = m["recomputedProjections"]["bridgeOnlySixFiles"]
    need(common6 == p6["commonSha256"] and idx6_sha == p6["privateIndexSha256"],
         "BRIDGE6_PROJECTION_MISMATCH")

    shared7 = [e["path"] for e in m["candidateOverlayFiles"] if e["inSourceFilesShared"]]
    need(len(shared7) == 7, "SHARED7_COUNT")
    combined_idx, combined_raw, common7, idx7_sha = _recompute(index, root, shared7)
    p7 = m["recomputedProjections"]["combinedFreezeEightFiles"]
    need(common7 == p7["commonSha256"] and idx7_sha == p7["privateIndexSha256"],
         "COMBINED8_PROJECTION_MISMATCH")

    by_slot = {r["slot_key"]: r["effective_recipe_sha256"] for r in combined_idx["slots"]}
    for slot, expected_recipe in m["combinedFreezeSlotRecipes"].items():
        need(by_slot.get(slot) == expected_recipe, f"COMBINED_SLOT_RECIPE:{slot}")

    if private_out is not None:
        resolved_out = private_out.resolve()
        need(not resolved_out.is_relative_to(root.resolve()), "PRIVATE_OUTPUT_OUTSIDE_STAGING")
        with os.fdopen(os.open(resolved_out, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as f:
            f.write(combined_raw)

    if materialize_scratch is not None:
        resolved_dir = materialize_scratch.resolve()
        need(not resolved_dir.is_relative_to(root.resolve()), "SCRATCH_OUTSIDE_STAGING")
        need(not resolved_dir.exists(), "SCRATCH_DIR_MUST_NOT_EXIST")
        shutil.copytree(
            private_base,
            resolved_dir,
            ignore=shutil.ignore_patterns(".git"),
            symlinks=True,
        )
        for entry in m["candidateOverlayFiles"]:
            dst = resolved_dir / entry["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / entry["path"], dst)
        (resolved_dir / META / "effective-recipes.json").write_bytes(combined_raw)
        verify_combined_tree(resolved_dir, root=root, manifest_path=manifest_path)

    return {
        "status": "PASS_PRIVATE_AND_COMBINED_FREEZE_READY",
        "bridgeFinalIntegration": "1/1",
        "q3cPins": 35,
        "sharedFiles": 148,
        "recipes": 296,
        "bridgeOnlyIndexSha256": idx6_sha,
        "combinedFreezeCommonSha256": common7,
        "combinedFreezeIndexSha256": idx7_sha,
        "combinedTrackedFiles": len(m["candidateOverlayFiles"]),
        "formalBindingCount": 0,
    }


def verify_combined_tree(candidate_dir: Path, root: Path = ROOT, manifest_path: Path | None = None) -> dict:
    m = load_manifest(manifest_path or (root / "docs/bridge-final-integration/manifest.json"))
    p7 = m["recomputedProjections"]["combinedFreezeEightFiles"]
    index = _check_q3c_and_recipes(candidate_dir, p7["privateIndexSha256"], p7["commonSha256"])

    for entry in m["candidateOverlayFiles"]:
        raw = (candidate_dir / entry["path"]).read_bytes()
        need(len(raw) == entry["bytes"] and sha(raw) == entry["sha256"],
             f"COMBINED_OVERLAY_FILE:{entry['path']}")

    for rel, expected_sha in m["preservedPrivateOriginals"].items():
        if rel == "metadata/final-private-prep/effective-recipes.json":
            continue
        need(sha((candidate_dir / rel).read_bytes()) == expected_sha,
             f"COMBINED_PRESERVED_ORIGINAL:{rel}")

    by_slot = {r["slot_key"]: r["effective_recipe_sha256"] for r in index["slots"]}
    for slot, expected_recipe in m["combinedFreezeSlotRecipes"].items():
        need(by_slot.get(slot) == expected_recipe, f"COMBINED_TREE_SLOT_RECIPE:{slot}")

    return {
        "status": "PASS_COMBINED_CANDIDATE_TREE",
        "q3cPins": 35,
        "sharedFiles": 148,
        "recipes": 296,
        "commonSha256": p7["commonSha256"],
        "privateIndexSha256": p7["privateIndexSha256"],
        "formalBindingCount": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify-staging")

    vp = sub.add_parser("verify-private")
    vp.add_argument("--private-base", type=Path, required=True)
    vp.add_argument("--private-out", type=Path, default=None)
    vp.add_argument("--materialize-scratch", type=Path, default=None)

    vc = sub.add_parser("verify-combined-tree")
    vc.add_argument("--candidate-dir", type=Path, required=True)

    args = parser.parse_args()
    if args.cmd == "verify-staging":
        res = verify_staging()
    elif args.cmd == "verify-private":
        res = verify_private(
            args.private_base,
            private_out=args.private_out,
            materialize_scratch=args.materialize_scratch,
        )
    else:
        res = verify_combined_tree(args.candidate_dir)
    print(json.dumps(res, sort_keys=True))


if __name__ == "__main__":
    main()
