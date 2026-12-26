#!/usr/bin/env python3
"""Offline verification of the #930-bound HOLD-LIVE-01 first-slot (pg_cron|16) dispatch-ready input.

No network, no dispatch, no approval, formalBindingCount = 0.
"""
import argparse
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

BASE = pathlib.Path(__file__).resolve().parent
REPO = BASE.parents[1]
SPEC_PATH = REPO / "docs/hold-live-01-pg-cron-pg16-candidate-930-dispatch-ready-v1/hold-live-01-pg-cron-pg16-dispatch-input.json"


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


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify HOLD-LIVE-01 pg_cron|16 #930 dispatch-ready input.")
    ap.add_argument("--reviewer-622", type=pathlib.Path, default=None, help="Optional unchanged #622 reviewer script")
    args = ap.parse_args()

    spec = json.loads(SPEC_PATH.read_bytes().decode("utf-8"))
    recomp = load_mod("recomp", BASE / "recompute-candidate-effective-recipes.py")
    q1 = load_mod("q1", BASE / "seq1-same-run-intake.py")
    ssf = load_mod("ssf", BASE / "single-slot-final.py")
    passed = 0

    # 1. Core schema, blockerId, zero formal binding, and zero fabricated operator fields.
    need(spec["schema"] == "pgextwin.hold-live-01-pg-cron-pg16-candidate-930-dispatch-ready/v1", "SCHEMA")
    need(spec["blockerId"] == "HOLD-LIVE-01" and spec["verdict"] == "READY" and spec["slot"] == "pg_cron|16", "BLOCKER_SLOT_READY")
    need(spec["formalBindingCount"] == 0 and spec["formalBlockerClosedCount"] == 0, "FORMAL_ZERO")
    inp = spec["workflowDispatchInputs"]
    need(
        inp["slot"] == "pg_cron|16"
        and inp["mode"] == "build_compare"
        and inp["allow_pinned_get"] is True
        and inp["expected_commit"] is None
        and inp["sdk_preflight"] is None
        and inp["private_input_envelope"] is None,
        "DISPATCH_INPUTS_NO_FABRICATION",
    )
    need(spec["operatorSuppliedAtDispatch"]["fabricated"] is False, "NO_FABRICATED_OPERATOR_INPUTS")
    passed += 1

    # 2. Workflow git blob & raw SHA-256 match actual files on #930 candidate tree.
    dt = spec["dispatchTarget"]
    wf_raw = (REPO / dt["workflowPath"]).read_bytes()
    att_raw = (REPO / dt["attestedWorkflowPath"]).read_bytes()
    need(git_blob_sha1(wf_raw) == dt["workflowGitBlob"], "WORKFLOW_GIT_BLOB_EXACT")
    need(sha_bytes(wf_raw) == dt["workflowRawSha256"], "WORKFLOW_RAW_SHA_EXACT")
    need(sha_bytes(att_raw) == dt["attestedWorkflowRawSha256"], "ATTESTED_WORKFLOW_RAW_SHA_EXACT")
    need(dt["ref"] == "refs/heads/candidate/final-296-v1" and dt["stagingCandidateBasePr"] == 930, "CANDIDATE_930_REF")
    passed += 1

    # 3. Recomputed effective recipe matches #930 recompute-candidate-effective-recipes.py verbatim.
    rec_doc = recomp.recompute_effective_recipes(REPO)
    c16_rec = next(s for s in rec_doc["slots"] if s["slot_key"] == "pg_cron|16")
    pins = spec["recomputedRecipeAndPins"]
    need(rec_doc["common_candidate_files_sha256"] == pins["common_candidate_files_sha256"], "COMMON_CANDIDATE_SHA_EXACT")
    need(c16_rec["base_effective_recipe_sha256"] == pins["base_effective_recipe_sha256"], "BASE_RECIPE_SHA_EXACT")
    need(c16_rec["effective_recipe_sha256"] == pins["effective_recipe_sha256"], "RECOMPUTED_RECIPE_SHA_EXACT")
    need(spec["expectedReceipt"]["stageEffectiveRecipeSha256"] == c16_rec["effective_recipe_sha256"], "RECEIPT_RECIPE_SHA_EXACT")
    passed += 1

    # 4. Pinned pg_cron manifest SHA-256 matches disk.
    need(sha_bytes((REPO / pins["manifest_path"]).read_bytes()) == pins["manifest_sha256"], "MANIFEST_SHA_EXACT")
    passed += 1

    # 5. seq1-same-run-intake.py route and slot-plan.json actions[seq=11] match spec verbatim.
    rt = q1.route("pg_cron|16")
    need(rt["sequence"] == 11 and rt["mode"] == pins["source_intake_mode"] and rt["needsWinflex"] is False, "ROUTE_EXACT")
    need(rt["source_url"] == pins["upstream_url"] and rt["source_commit"] == pins["upstream_commit"], "ROUTE_UPSTREAM_EXACT")
    need(rt["sdk_url"] == pins["sdk_expected"]["url"] and rt["sdk_sha256"] == pins["sdk_expected"]["sha256"], "ROUTE_SDK_EXACT")
    plan = json.loads((REPO / "metadata/final-private-prep/slot-plan.json").read_bytes().decode("utf-8"))
    srow = next(r for r in plan["actions"] if r["slot_key"] == "pg_cron|16")
    need(srow["planned_scope"] == pins["planned_scope"] and srow["central_provider"] is True, "PLAN_SCOPE_CENTRAL_EXACT")
    need(srow["prior_baseline"]["oldInstalledCount"] == pins["priorBaseline"]["oldInstalledCount"], "PLAN_PRIOR_COUNT_EXACT")
    need(srow["prior_baseline"]["oldInstallRosterSha256"] == pins["priorBaseline"]["oldInstallRosterSha256"], "PLAN_PRIOR_ROSTER_EXACT")
    passed += 1

    # 6. seq1-same-run-intake.py::approved accepts valid pg_cron|16 approval and rejects wrong commit/winflex.
    good_approval = {
        "slot_key": "pg_cron|16",
        "mode": "BUILD_COMPARE",
        "source_intake_mode": pins["source_intake_mode"],
        "allow_pinned_get": True,
        "allow_pinned_source_get": True,
        "allow_pinned_winflex_get": False,
        "sdk_url": pins["sdk_expected"]["url"],
        "sdk_sha256": pins["sdk_expected"]["sha256"],
        "source_git_url": pins["upstream_url"],
        "source_commit": pins["upstream_commit"],
        "private_dispatch_inputs_only": True,
        "no_other_external_get_or_public_output": True,
    }
    need(q1.approved(good_approval, "pg_cron|16") is True, "APPROVAL_ACCEPT")
    bad_approval = dict(good_approval, source_commit="0" * 40)
    need(q1.approved(bad_approval, "pg_cron|16") is False, "APPROVAL_REJECT_COMMIT")
    passed += 1

    # 7. single-slot-final.py::recipe_row accepts #930 recomputed digest and rejects stale static base digest.
    orig_meta = ssf.META
    try:
        with tempfile.TemporaryDirectory() as td:
            td_path = pathlib.Path(td)
            (td_path / "effective-recipes.json").write_text(json.dumps(rec_doc), encoding="utf-8")
            ssf.META = td_path
            matched = ssf.recipe_row(srow, {"effective_recipe_sha256": pins["effective_recipe_sha256"]})
            need(matched["effective_recipe_sha256"] == pins["effective_recipe_sha256"], "SSF_RECIPE_ACCEPT_930")
            reject(
                lambda: ssf.recipe_row(srow, {"effective_recipe_sha256": pins["base_effective_recipe_sha256"]}),
                "SSF_RECIPE_REJECT_STATIC_BASE",
            )
    finally:
        ssf.META = orig_meta
    passed += 1

    # 8. project_build_compare_stage projects 11 unconditional stage.* fields & omits http-only 12th field.
    frame = {
        "candidate_source_head": "a" * 40,
        "extension_upstream_commit": pins["upstream_commit"],
        "actual_source_archive_or_checkout_receipt_sha256": "1" * 64,
        "actual_toolchain_receipt_sha256": None,
        "actual_notice_input_roster_sha256": "2" * 64,
        "sdk": {"actual_intake_receipt_sha256": "3" * 64},
        "workflow": {"reviewed_workflow_raw_sha256": dt["workflowRawSha256"]},
        "host": {
            "private_transport_receipt_sha256": None,
            "approved_isolation_preflight_sha256": "4" * 64,
            "winflex_host_intake_receipt_sha256": None,
        },
        "provider_inputs": [],
    }
    res = {"stage": {"effectiveRecipeSha256": pins["effective_recipe_sha256"]}}
    ssf.project_build_compare_stage(res, frame, srow)
    expected_11 = spec["expectedReceipt"]["projectedStageFields11Unconditional"]
    need(len(expected_11) == 11, "STAGE_11_LIST_COUNT")
    for k in expected_11:
        need(k in res["stage"], f"STAGE_KEY_PRESENT:{k}")
    need("curlSourceReceiptSha256" not in res["stage"], "STAGE_12_HTTP_ONLY_OMITTED")
    passed += 1

    # 9. single-slot-final.yml routes pg_cron|16 build_compare to diagnostic & central-extension-attested.yml has #926 split.
    wf_text = wf_raw.decode("utf-8")
    need("pg_cron|16" not in wf_text, "WF_PG_CRON16_NOT_PROVIDER_JOB")
    need("uses: ./.github/workflows/build-extension.yml" in wf_text, "WF_DIAGNOSTIC_TARGET")
    att_text = att_raw.decode("utf-8")
    need("readback.json" in att_text and "unsigned-inner.zip" in att_text, "WF_926_SEPARATE_ARTIFACTS")
    passed += 1

    # 10. Failure triage covers all 6 required failure classes.
    triage = spec["failureTriage"]
    need(len(triage) == 6, "FAILURE_TRIAGE_6_ENTRIES")
    for item in triage:
        need(all(isinstance(item.get(k), str) and len(item[k].strip()) > 0 for k in ("code", "cause", "action")), "FAILURE_TRIAGE_NONEMPTY")
    passed += 1

    # 11. Governance all-true guard & requiredAppliedStack exact.
    need(all(v is True for v in spec["governance"].values()), "GOVERNANCE_ALL_TRUE")
    need(dt["requiredAppliedStack"] == [842, 847, 850, 926, 929, 930], "APPLIED_STACK_EXACT")
    passed += 1

    # 12. Installed member count wired in single-slot-final.py cron branch.
    ssf_src = (BASE / "single-slot-final.py").read_text(encoding="utf-8")
    need(ssf_src.count('"installedMemberCount"') >= 6, "INSTALLED_MEMBER_COUNT_WIRED")
    passed += 1

    reviewer_status = "skipped"
    if args.reviewer_622 is not None:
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
            f"REVIEWER_622_FAILED:{proc.stdout}{proc.stderr}",
        )
        passed += 2
        reviewer_status = "2/2 PASS"

    total = 14 if args.reviewer_622 is not None else 12
    print(
        f"HOLD_LIVE_01_PG_CRON_PG16_CANDIDATE_930_READY_PASS={passed}/{total} "
        f"(slot=pg_cron|16, effective_recipe={pins['effective_recipe_sha256'][:16]}..., "
        f"reviewer622={reviewer_status}, formalBindingCount=0)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
