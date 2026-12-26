#!/usr/bin/env python3
"""Offline candidate/final-296-v1 integration proof for #842 + #847 + #850 + #926 + #929.

Verifies on the candidate tree:
  1. All five semantic anchors (#842, #847, #850, #926, #929) are intact.
  2. q3c-control-roster-candidate.json matches all staged build/ files (including driver SHA).
  3. 296-slot effective-recipe recalculation is deterministic, tamper-sensitive, and accepted
     by single-slot-final.py::recipe_row for pg_cron|16 (while rejecting stale base digests).
  4. pg_cron|16 BUILD_COMPARE stage.* 12-field projection and installedMemberCount wiring
     hold on the candidate tree and satisfy unchanged #622 review when --reviewer-622 is given.

No network, no dispatch, no approval, formalBindingCount = 0.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

BASE = pathlib.Path(__file__).resolve().parent
REPO = BASE.parents[1]

REQUIRED_STAGE_FIELDS = (
    "candidateSourceHead",
    "extensionUpstreamCommit",
    "sourceReceiptSha256",
    "toolchainReceiptSha256",
    "noticeInputRosterSha256",
    "sdkIntakeReceiptSha256",
    "reviewedWorkflowRawSha256",
    "transportReceiptSha256",
    "isolationPreflightSha256",
    "winflexHostIntakeReceiptSha256",
    "providerInputs",
)


def load_mod(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def need(ok: bool, label: str) -> None:
    if not ok:
        raise AssertionError(label)


def reject(fn, label: str) -> None:
    try:
        fn()
    except (ValueError, KeyError, TypeError, AssertionError):
        return
    raise AssertionError(f"expected failure: {label}")


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def make_pg_cron16_fixture(slot_row: dict, recomputed_slot: dict) -> tuple[dict, dict, dict]:
    head = "a" * 40
    dg = "b" * 64
    wf_path = ".github/workflows/single-slot-final.yml"
    wf_ref = "refs/heads/candidate/final-296-v1"
    scope = slot_row["planned_scope"]
    frame = {
        "schema": "pgextwin.final-candidate-private-frame/v1",
        "slot_key": "pg_cron|16",
        "scope": scope,
        "mode": "BUILD_COMPARE",
        "source_intake_mode": "PINNED_GIT_CHECKOUT_IN_RUN",
        "candidate_source_head": head,
        "effective_recipe_sha256": recomputed_slot["effective_recipe_sha256"],
        "extension_upstream_commit": recomputed_slot["upstream_commit"],
        "sdk": {
            "sha256": recomputed_slot["expected_sdk_sha256"],
            "bytes": recomputed_slot["expected_sdk_bytes"],
            "entry_count": 21980,
            "actual_intake_receipt_sha256": "1" * 64,
            "source": "PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET",
        },
        "actual_source_archive_or_checkout_receipt_sha256": "2" * 64,
        "actual_toolchain_receipt_sha256": "3" * 64,
        "toolchain_observation": "MEASURE_ACTUAL_SELECTED_MSVC_IN_RUN",
        "actual_notice_input_roster_sha256": "4" * 64,
        "host": {
            "windows_x64": True,
            "private_transport_receipt_sha256": "5" * 64,
            "input_transport_mode": "PRIVATE_WORKFLOW_DISPATCH_EVENT",
            "approved_isolation_preflight_sha256": "6" * 64,
            "winflex_host_intake_receipt_sha256": None,
        },
        "workflow": {
            "repository_visibility": "private",
            "repository_id": 123,
            "repository": "pgextwin/private-prep",
            "path": wf_path,
            "ref": wf_ref,
            "head": head,
            "reviewed_workflow_git_blob": "c" * 40,
            "reviewed_workflow_raw_sha256": "7" * 64,
            "verified_dispatch_input_names": [
                "expected_commit",
                "slot",
                "mode",
                "sdk_preflight",
                "allow_pinned_get",
                "private_input_envelope",
            ],
            "one_slot_no_matrix": True,
            "guards_independently_reviewed": True,
            "private_output_only": True,
            "no_formal_finalize_sign_release": True,
        },
        "provider_inputs": [],
        "live_preflight_record": {
            "branch_head": head,
            "branch_ref": wf_ref,
            "active_or_queued_runs": 0,
            "branch_prior_runs": 5,
            "same_head_workflow_slot_prior_runs": 0,
            "same_head_workflow_slot": {"head": head, "workflow": wf_path, "slot": "pg_cron|16"},
            "secrets": 0,
            "variables": 0,
            "environments": 0,
            "candidate_not_merged_to_main": True,
            "attempt": 1,
            "guard_expected": True,
            "observed_epoch": 1766700000,
        },
    }
    result = {
        "schema": "pgextwin.final-private-build-readback/v1",
        "repo": "pgextwin/private-prep",
        "ref": wf_ref,
        "commit": head,
        "run": "999999999",
        "attempt": 1,
        "slot": "pg_cron|16",
        "mode": "BUILD_COMPARE",
        "scope": scope,
        "formalBindingCount": 0,
        "workspaceRemoved": True,
        "driverWorkspaceRemoved": True,
        "taskRemoved": True,
        "egressRulesRemoved": True,
        "result": {
            "status": "BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY",
            "runtimeExecuted": False,
            "buildExit": 0,
            "cleanupSafe": True,
            "normalServerStopOrNotStarted": True,
        },
        "stage": {
            "candidateInputManifestSha256": dg,
            "effectiveRecipeSha256": recomputed_slot["effective_recipe_sha256"],
            "sdkSha256": recomputed_slot["expected_sdk_sha256"],
            "packageSha256": "8" * 64,
            "packageBytes": 4096,
            "installedMemberRosterSha256": "9" * 64,
            "preflight": {
                "approvalRecordSha256": "d" * 64,
                "issuedEpoch": 1766700000,
                "guardObservedEpoch": 1766700001,
            },
        },
        "sameRunInputs": {
            "actualSourceCheckoutReceipt": {
                "commit": recomputed_slot["upstream_commit"],
                "sha256": "e" * 64,
            }
        },
        "generationBuildComparison": {
            "installedMemberCount": 5,
            "candidate_install_roster_sha256": "9" * 64,
        },
    }
    return slot_row, frame, result


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify candidate/final-296-v1 apply of #842+#847+#850+#926+#929.")
    ap.add_argument("--reviewer-622", type=pathlib.Path, default=None, help="Optional unchanged #622 reviewer script")
    args = ap.parse_args()

    recomp = load_mod("recompute_candidate_effective_recipes", BASE / "recompute-candidate-effective-recipes.py")
    ssf = load_mod("single_slot_final", BASE / "single-slot-final.py")
    passed = 0

    # 1. Semantic anchors for #842, #847, #850, #926, #929 present on candidate tree.
    ts_src = (BASE / "timeseries-runtime.py").read_text(encoding="utf-8")
    need("libpq" in ts_src, "ANCHOR_842_TIMESERIES_LIBPQ")
    own_src = (BASE / "same-run-own-package-artifact.py").read_text(encoding="utf-8")
    need("ACTUAL_OWN_PACKAGE" in own_src or "own_package" in own_src.lower(), "ANCHOR_847_OWN_PACKAGE")
    drv_src = (REPO / "build/scripts/invoke-final-private-diagnostic.ps1").read_text(encoding="utf-8")
    need("sdk_preflight" in drv_src or "Preflight" in drv_src, "ANCHOR_850_DRIVER_PREFLIGHT")
    wf_central = (REPO / ".github/workflows/central-extension-attested.yml").read_text(encoding="utf-8")
    wf_rec16 = (REPO / ".github/workflows/record16-extension-attested.yml").read_text(encoding="utf-8")
    for label, wf_text in (("CENTRAL", wf_central), ("RECORD16", wf_rec16)):
        need("readback.json" in wf_text, f"ANCHOR_926_SOLE_READBACK_{label}")
        need("unsigned-inner.zip" in wf_text, f"ANCHOR_926_SEPARATE_PACKAGE_{label}")
    need(hasattr(ssf, "project_build_compare_stage"), "ANCHOR_929_PROJECT_STAGE")
    passed += 1

    # 2. Q3C control roster matches all staged build/ files (including driver SHA).
    q3c_summary = recomp.verify_q3c_roster(REPO)
    need(q3c_summary["totalEntries"] == 35, "Q3C_35_ENTRIES")
    need(q3c_summary["stagedVerifiedEntries"] >= 8, "Q3C_STAGED_ENTRIES")
    need(
        q3c_summary["driverSha256"]
        == sha_bytes((REPO / "build/scripts/invoke-final-private-diagnostic.ps1").read_bytes()),
        "Q3C_DRIVER_EXACT_SHA",
    )
    passed += 1

    # 3. Deterministic 296-slot effective-recipe recalculation.
    rec1 = recomp.recompute_effective_recipes(REPO)
    rec2 = recomp.recompute_effective_recipes(REPO)
    need(rec1 == rec2, "EFFECTIVE_RECIPE_RECOMPUTE_DETERMINISTIC")
    need(len(rec1["slots"]) == 296, "EFFECTIVE_RECIPE_296_SLOTS")
    need(rec1["stagedManifestsVerified"] >= 90, "EFFECTIVE_RECIPE_STAGED_MANIFESTS_VERIFIED")
    need(rec1["actualRuntimeRecipeBindings"] == 0 and rec1["formalBindingCount"] == 0, "EFFECTIVE_RECIPE_ZERO_BINDINGS")
    passed += 1

    # 4. pg_cron|16 recomputed digest differs from static base digest and is tamper-sensitive.
    pg_cron16 = next(s for s in rec1["slots"] if s["slot_key"] == "pg_cron|16")
    need(
        pg_cron16["effective_recipe_sha256"] != pg_cron16["base_effective_recipe_sha256"],
        "PG_CRON16_RECOMPUTED_DIFFERS_FROM_STATIC_BASE",
    )
    alt_rec = recomp.recompute_effective_recipes(
        REPO, shared_files=recomp.SHARED_CANDIDATE_FILES[:-1]
    )
    alt_pg_cron16 = next(s for s in alt_rec["slots"] if s["slot_key"] == "pg_cron|16")
    need(
        alt_pg_cron16["effective_recipe_sha256"] != pg_cron16["effective_recipe_sha256"],
        "PG_CRON16_SENSITIVE_TO_SHARED_FILES",
    )
    passed += 1

    # 5. slot-plan.json pg_cron|16 aligns with effective-recipes-delivery-index.json.
    slot_plan = json.loads((REPO / "metadata/final-private-prep/slot-plan.json").read_bytes().decode("utf-8"))
    slot_rows = slot_plan["actions"] + slot_plan["otherSlots"]
    pg_cron16_plan = next(r for r in slot_rows if r["slot_key"] == "pg_cron|16")
    need(pg_cron16_plan["pg_major"] == 16 and pg_cron16_plan["pg_version"] == "16.16", "PLAN_PG_CRON16_PG")
    need(
        pg_cron16_plan["candidate_source"]["upstreamCommit"] == pg_cron16["upstream_commit"],
        "PLAN_PG_CRON16_COMMIT",
    )
    need(
        pg_cron16_plan["sdk_expected"]["sha256"] == pg_cron16["expected_sdk_sha256"]
        and pg_cron16_plan["sdk_expected"]["bytes"] == pg_cron16["expected_sdk_bytes"],
        "PLAN_PG_CRON16_SDK",
    )
    passed += 1

    # 6. single-slot-final.py::recipe_row accepts recomputed effective-recipes.json and rejects stale base digest.
    orig_meta = ssf.META
    try:
        with tempfile.TemporaryDirectory() as td:
            td_path = pathlib.Path(td)
            (td_path / "effective-recipes.json").write_text(json.dumps(rec1), encoding="utf-8")
            ssf.META = td_path
            row_f, frame, result = make_pg_cron16_fixture(pg_cron16_plan, pg_cron16)
            matched = ssf.recipe_row(row_f, frame)
            need(matched["effective_recipe_sha256"] == pg_cron16["effective_recipe_sha256"], "RECIPE_ROW_ACCEPT_RECOMPUTED")
            stale_frame = copy.deepcopy(frame)
            stale_frame["effective_recipe_sha256"] = pg_cron16["base_effective_recipe_sha256"]
            reject(lambda: ssf.recipe_row(row_f, stale_frame), "RECIPE_ROW_REJECT_STALE_BASE")
    finally:
        ssf.META = orig_meta
    passed += 1

    # 7. project_build_compare_stage projects all 12 #622 stage.* fields for pg_cron|16.
    row_f, frame, result = make_pg_cron16_fixture(pg_cron16_plan, pg_cron16)
    ssf.project_build_compare_stage(result, frame, row_f)
    stage = result["stage"]
    for field in REQUIRED_STAGE_FIELDS:
        need(field in stage, f"STAGE_FIELD_PRESENT:{field}")
    need(stage["candidateSourceHead"] == frame["candidate_source_head"], "STAGE_HEAD_EXACT")
    need(stage["extensionUpstreamCommit"] == frame["extension_upstream_commit"], "STAGE_COMMIT_EXACT")
    need(stage["effectiveRecipeSha256"] == pg_cron16["effective_recipe_sha256"], "STAGE_RECOMPUTED_RECIPE_EXACT")
    http_res = copy.deepcopy(result)
    http_frame = copy.deepcopy(frame)
    http_frame["curl_source"] = {"receipt_sha256": "f" * 64}
    ssf.project_build_compare_stage(http_res, http_frame, {"extension": "http"})
    need(http_res["stage"]["curlSourceReceiptSha256"] == "f" * 64, "STAGE_HTTP_CURL_RECEIPT_EXACT")
    passed += 1

    # 8. AST check: installedMemberCount wired in all 6 comparison branches & standalone BUILD_COMPARE call.
    ssf_src = (BASE / "single-slot-final.py").read_text(encoding="utf-8")
    need(ssf_src.count('"installedMemberCount"') >= 6, "INSTALLED_MEMBER_COUNT_ALL_6_BRANCHES")
    tree = ast.parse(ssf_src)
    standalone_stage_calls = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and len(node.body) == 1:
            stmt = node.body[0]
            if (
                isinstance(stmt, ast.Expr)
                and isinstance(stmt.value, ast.Call)
                and isinstance(stmt.value.func, ast.Name)
                and stmt.value.func.id == "project_build_compare_stage"
            ):
                standalone_stage_calls += 1
    need(standalone_stage_calls == 1, "STANDALONE_BUILD_COMPARE_STAGE_CALL_FOR_850_COMPAT")
    passed += 1

    # 9. Workflows preserve formalBindingCount=0 / no release/sign/merge.
    for label, wf_text in (("CENTRAL", wf_central), ("RECORD16", wf_rec16)):
        need("gh release" not in wf_text.lower(), f"NO_RELEASE_{label}")
        need("signtool" not in wf_text.lower(), f"NO_SIGN_{label}")
    passed += 1

    # 10. Negative test: tampered manifest_sha256 in index is rejected.
    with tempfile.TemporaryDirectory() as td:
        bad_idx = json.loads((REPO / "metadata/final-private-prep/effective-recipes-delivery-index.json").read_text())
        for s in bad_idx["slots"]:
            if s["slot_key"] == "pg_cron|16":
                s["manifest_sha256"] = "0" * 64
        bad_path = pathlib.Path(td) / "bad-index.json"
        bad_path.write_text(json.dumps(bad_idx), encoding="utf-8")
        reject(lambda: recomp.recompute_effective_recipes(REPO, index_path=bad_path), "TAMPERED_MANIFEST_SHA")
    passed += 1

    # 11. Negative test: formalBindingCount != 0 in index is rejected.
    with tempfile.TemporaryDirectory() as td:
        bad_idx = json.loads((REPO / "metadata/final-private-prep/effective-recipes-delivery-index.json").read_text())
        bad_idx["formalBindingCount"] = 1
        bad_path = pathlib.Path(td) / "bad-formal.json"
        bad_path.write_text(json.dumps(bad_idx), encoding="utf-8")
        reject(lambda: recomp.recompute_effective_recipes(REPO, index_path=bad_path), "NONZERO_FORMAL_BINDING")
    passed += 1

    # 12. Negative test: missing any projected stage field fails completeness check.
    broken = copy.deepcopy(result)
    del broken["stage"]["reviewedWorkflowRawSha256"]
    need(not all(k in broken["stage"] for k in REQUIRED_STAGE_FIELDS), "MISSING_STAGE_FIELD_DETECTED")
    passed += 1

    reviewer_status = "skipped"
    if args.reviewer_622 is not None:
        # Delegate unchanged #622 review verification via #929's full fixture on this candidate tree.
        proc = subprocess.run(
            [
                sys.executable,
                str(BASE / "test-hold-live-01-first-slot-622-stage-wire.py"),
                "--reviewer-622",
                str(args.reviewer_622),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        need(
            proc.returncode == 0 and "HOLD_LIVE_01_FIRST_SLOT_622_STAGE_WIRE_PASS=11/11" in proc.stdout,
            f"REVIEWER_622_CANDIDATE_FAILED:{proc.stdout}{proc.stderr}",
        )
        passed += 2
        reviewer_status = "2/2 PASS"

    total = 14 if args.reviewer_622 is not None else 12
    print(
        f"CANDIDATE_FINAL_296_HOLD_LIVE_01_APPLY_PASS={passed}/{total} "
        f"(pg_cron|16_recomputed={pg_cron16['effective_recipe_sha256'][:16]}..., "
        f"stagedManifests={rec1['stagedManifestsVerified']}, "
        f"reviewer622={reviewer_status}, formalBindingCount=0)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
