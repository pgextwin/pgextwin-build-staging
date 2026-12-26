#!/usr/bin/env python3
"""Resolve the frozen NOTICE-83 prerequisite input pack, using existing #1033
private-tree verification. No acquisition, frame, approval, envelope or dispatch.
Outputs are private candidate-input records, never formal or Run evidence.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACK = HERE / "notice83-frozen-inputs.json"
HEAD = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
INDEX = "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63"
COMMON = "43eada5572f3f4037ea263743fa50dcc267f22ccd224ea07ef3d2fa7942de7be"
INDEX_PATH = "metadata/final-private-prep/effective-recipes.json"


def need(ok, name):
    if not ok:
        raise ValueError(name)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load_pack(path=PACK):
    p = json.loads(Path(path).read_bytes())
    t, f = p["target"], p["frozenRoot"]
    need(t["expected_commit"] == HEAD and t["repository"] == "pgextwin/private-prep"
         and t["ref"] == "refs/heads/candidate/final-296-v1", "PACK_TARGET")
    need(f["privateIndexSha256"] == INDEX and f["commonSha256"] == COMMON
         and f["effectiveRecipesPath"] == INDEX_PATH, "PACK_FREEZE")
    rows = p["slots"]
    need(len(rows) == len({r["slot"] for r in rows}) == 83, "PACK_ROSTER")
    need(sum(r["routeTier"] == "notice_61" for r in rows) == 61
         and sum(r["routeTier"] == "priority_45" for r in rows) == 22, "PACK_TIERS")
    need(sum(len(r["noticeDeclarations"]["delta"]) for r in rows) == 163
         and sum(r["noticeDeclarations"]["zipOnlyTotal"] for r in rows) == 397,
         "PACK_NOTICE_MEMBERS")
    need(sum(r["needsWinFlex"] for r in rows) == 8 and sum(r["needsCurl"] for r in rows) == 5
         and sum(r["adapterExternalFetchKind"] == "meson-ninja-pypi-wheels" for r in rows) == 10
         and sum(r["adapterExternalFetchKind"] == "h3-core-cmake-fetchcontent" for r in rows) == 5,
         "PACK_TOOL_ROSTER")
    return p


def resolve_rows(p, index):
    # The caller has already run the unchanged #1033 verifier and checked exact raw INDEX.
    # This function is also testable on clearly synthetic 296-slot projections.
    all_rows = index["slots"]
    need(len(all_rows) == len({r["slot_key"] for r in all_rows}) == 296,
         "PRIVATE_296_RECIPE_ROSTER")
    need(index["formalBindingCount"] == 0, "FORMAL_BINDING_NONZERO")
    by_slot = {r["slot_key"]: r for r in all_rows}
    result = []
    for static in p["slots"]:
        slot = static["slot"]
        r = by_slot[slot]
        sdk = p["sdkByPgMajor"][str(static["pgMajor"])]
        need(r["slot_key"] == static["recipeIndexSlot"]
             and r["extension"] == static["extension"]
             and r["pg_major"] == static["pgMajor"]
             and r["pg_version"] == static["pgVersion"]
             and r["upstream_commit"] == static["expectedUpstreamCommit"]
             and r["upstream_ref"] == static["expectedUpstreamRef"]
             and r["expected_sdk_bytes"] == sdk["bytes"]
             and r["expected_sdk_sha256"] == sdk["sha256"]
             and r["common_candidate_files_sha256"] == COMMON,
             "LIVE_RECIPE_SOURCE_OR_SDK:" + slot)
        expected = static["knownProjectedRecipeSha256"]
        need(expected is None or r["effective_recipe_sha256"] == expected,
             "EXISTING_PROJECTED_RECIPE:" + slot)
        need(r["actual_final_runtime_recipe_sha256"] is None
             and r["runtime_input_state"].startswith("HOLD"), "NOT_DIAGNOSTIC:" + slot)
        reuse = static["duplicateRunPolicy"] == "REUSE_EXISTING_BRIDGE_FROZEN_PRODUCER_NO_REDISPATCH"
        # Do not produce a new cron ticket (nor any other ticket). Source-reference command
        # is a local, non-acquiring preparatory command; no live execution here.
        if reuse:
            reference = {"action": "REUSE_EXISTING_FROZEN_BRIDGE_SOURCE_REFERENCE_AND_ACTUAL_PRODUCER",
                         "newDispatchRequested": False}
        elif static["sourceReferenceMethod"] == "REUSE_OWNER_PRIVATE_RETAINED_SOURCE_REFERENCE":
            reference = {"action": "SUPPLY_EXISTING_PRIVATE_PG_TLE_REFERENCE_RAW",
                         "validateWithExistingSourceReferenceHelper": True,
                         "newDispatchRequested": False}
        else:
            reference = {"action": "LOCAL_PLANNED_SOURCE_REFERENCE_ONLY",
                         "argv": ["python3", "-B", "scripts/final-private-prep/" + static["sourceReferenceMethod"],
                                  "source-reference", "--slot", slot, "--out", "<new-private-source-reference.json>"],
                         "newDispatchRequested": False}
        result.append({
            "schema": "pgextwin.notice-frozen-prerequisite-slot-input/v1",
            "slot": slot, "expected_commit": HEAD,
            "recipeInput": {"effectiveRecipeSha256": r["effective_recipe_sha256"],
                            "manifestSha256": r["manifest_sha256"],
                            "manifestPath": "build/" + r["recipe_path"],
                            "actualIndexSha256": INDEX},
            "indexedUpstreamCommit": r["upstream_commit"], "indexedUpstreamRef": r["upstream_ref"],
            "pgVersion": r["pg_version"], "sdk": sdk,
            "scope": static["scope"], "sourceIntakeMode": static["sourceIntakeMode"],
            "requiredEnvelopeReceipts": static["requiredEnvelopeReceipts"],
            "extraPrepareFlags": static["extraPrepareFlags"],
            "needsWinFlex": static["needsWinFlex"], "needsCurl": static["needsCurl"],
            "adapterExternalFetchKind": static["adapterExternalFetchKind"],
            "noticeDeclarations": static["noticeDeclarations"],
            "retainedComponentReference": static["retainedComponentReference"],
            "sourceReferencePreparation": reference,
            "upstreamCurrentBytesVerifiedByThisGenerator": False,
            "previousOutputReusedAsNewRunEvidence": False,
            "duplicateRunPolicy": static["duplicateRunPolicy"],
            "orafceVersionDecision": static["orafceVersionDecision"],
            "operation": "FROZEN_PREREQUISITE_INPUT_ONLY",
            "genuineApproval": None, "sdkPreflight": None, "privateInputEnvelope": None,
            "newDispatchRequested": False, "formalBindingCount": 0,
        })
    need(len(result) == 83, "RESOLVED_SLOT_COUNT")
    return result


def git_value(candidate, *args):
    e = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    return subprocess.check_output(["git", "-C", str(candidate), *args], env=e).decode().strip()


def verify_and_resolve(candidate, p):
    candidate = candidate.resolve(strict=True)
    need(git_value(candidate, "rev-parse", "HEAD") == HEAD, "FROZEN_HEAD_MISMATCH")
    need(not git_value(candidate, "status", "--porcelain", "--untracked-files=all"),
         "FROZEN_WORKTREE_NOT_CLEAN")
    res = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/verify-bridge-final-integration.py"),
                          "verify-combined-tree", "--candidate-dir", str(candidate)],
                         cwd=ROOT, capture_output=True, check=True, text=True)
    actual = json.loads(res.stdout)
    need(actual == {"status": "PASS_COMBINED_CANDIDATE_TREE", "q3cPins": 35,
                    "sharedFiles": 148, "recipes": 296, "commonSha256": COMMON,
                    "privateIndexSha256": INDEX, "formalBindingCount": 0},
         "EXISTING_1033_COMBINED_VERIFIER_RESULT")
    raw = (candidate / INDEX_PATH).read_bytes()
    need(sha(raw) == INDEX, "FROZEN_INDEX_CHANGED")
    resolved = resolve_rows(p, json.loads(raw))
    need(git_value(candidate, "rev-parse", "HEAD") == HEAD
         and not git_value(candidate, "status", "--porcelain", "--untracked-files=all")
         and sha((candidate / INDEX_PATH).read_bytes()) == INDEX, "CANDIDATE_CHANGED")
    return resolved


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    candidate = a.candidate_dir.resolve(strict=True)
    out = a.out.resolve()
    need(not out.is_relative_to(candidate) and not out.is_relative_to(ROOT.resolve()),
         "OUTPUT_MUST_BE_OUTSIDE_CHECKOUTS")
    need(out.parent.is_dir() and not out.exists(), "NEW_PRIVATE_OUTPUT_REQUIRED")
    rows = verify_and_resolve(candidate, load_pack())
    raw = b"".join((json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n").encode() for r in rows)
    # Create only private output, outside both checkouts, after all 83 rows are resolved.
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(raw)
    print(json.dumps({"status": "NOTICE_83_FROZEN_PREREQUISITE_INPUTS_GENERATED",
                      "candidateHead": HEAD, "privateIndexSha256": INDEX, "rows": len(rows),
                      "outputSha256": sha(raw), "newDispatches": 0, "formalBindingCount": 0}))


if __name__ == "__main__":
    main()
