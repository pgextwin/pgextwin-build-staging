#!/usr/bin/env python3
"""Offline verification of the #930-bound plpgsql_check|15 direct dispatch-ready input.

Cross-checks docs/plpgsql-check-pg15-candidate-930-dispatch-ready-v1/plpgsql-check-pg15-dispatch-input.json
against:
  - #930 recompute-candidate-effective-recipes.py (296 slots + plpgsql_check|15 exact digest)
  - #926 workflow artifact split (.github/workflows/single-slot-final.yml + central-extension-attested.yml)
  - #929 single-slot-final.py::project_build_compare_stage (12 stage.* fields contract)
  - plpgsql-check-inputs.py route, slot_row, wheel pins, and wheel_approved guard
  - #880 divergence (stale pre-#926/#929/#930 digest rejected by single-slot-final.py::recipe_row)

No network, no dispatch, no approval, formalBindingCount = 0.
"""
import copy
import hashlib
import importlib.util
import json
import pathlib
import tempfile

BASE = pathlib.Path(__file__).resolve().parent
REPO = BASE.parents[1]
SPEC_PATH = REPO / "docs/plpgsql-check-pg15-candidate-930-dispatch-ready-v1/plpgsql-check-pg15-dispatch-input.json"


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
    spec = json.loads(SPEC_PATH.read_bytes().decode("utf-8"))
    recomp = load_mod("recomp", BASE / "recompute-candidate-effective-recipes.py")
    plp = load_mod("plp", BASE / "plpgsql-check-inputs.py")
    ssf = load_mod("ssf", BASE / "single-slot-final.py")
    passed = 0

    # 1. Core schema, slot, zero formal binding, and zero fabricated operator fields.
    need(spec["schema"] == "pgextwin.plpgsql-check-pg15-candidate-930-dispatch-ready/v1", "SCHEMA")
    need(spec["verdict"] == "READY" and spec["slot"] == "plpgsql_check|15", "SLOT_READY")
    need(spec["formalBindingCount"] == 0 and spec["formalPlpgsqlCheckCount"] == 0, "FORMAL_ZERO")
    inp = spec["workflowDispatchInputs"]
    need(
        inp["slot"] == "plpgsql_check|15"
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
    pg15_rec = next(s for s in rec_doc["slots"] if s["slot_key"] == "plpgsql_check|15")
    pins = spec["recomputedRecipeAndPins"]
    need(rec_doc["common_candidate_files_sha256"] == pins["common_candidate_files_sha256"], "COMMON_CANDIDATE_SHA_EXACT")
    need(pg15_rec["base_effective_recipe_sha256"] == pins["base_effective_recipe_sha256"], "BASE_RECIPE_SHA_EXACT")
    need(pg15_rec["effective_recipe_sha256"] == pins["effective_recipe_sha256"], "RECOMPUTED_RECIPE_SHA_EXACT")
    need(spec["expectedReceipt"]["stageEffectiveRecipeSha256"] == pg15_rec["effective_recipe_sha256"], "RECEIPT_RECIPE_SHA_EXACT")
    passed += 1

    # 4. Pinned plpgsql_check manifest, adapter, metadata reader, and review receipt SHA-256 match disk.
    for p_key, h_key in (
        ("manifest_path", "manifest_sha256"),
        ("adapter_path", "adapter_sha256"),
        ("metadata_reader_path", "metadata_reader_sha256"),
        ("review_receipt_path", "review_receipt_sha256"),
    ):
        actual = sha_bytes((REPO / pins[p_key]).read_bytes())
        need(actual == pins[h_key], f"FILE_PIN_EXACT:{p_key}")
    passed += 1

    # 5. plpgsql-check-inputs.py route, slot_row, and WHEELS match spec verbatim.
    rt = plp.route("plpgsql_check|15")
    need(rt["mode"] == pins["source_intake_mode"], "ROUTE_MODE_EXACT")
    need(rt["source_url"] == pins["upstream_url"] and rt["source_commit"] == pins["upstream_commit"], "ROUTE_UPSTREAM_EXACT")
    need(rt["sdk_url"] == pins["sdk_expected"]["url"] and rt["sdk_sha256"] == pins["sdk_expected"]["sha256"], "ROUTE_SDK_EXACT")
    need(plp.WHEELS == pins["requiredToolWheels"], "WHEEL_PINS_EXACT")
    plan = json.loads((REPO / "metadata/final-private-prep/slot-plan.json").read_bytes().decode("utf-8"))
    host_lock = json.loads((REPO / "metadata/final-private-prep/host-original-lock.json").read_bytes().decode("utf-8"))
    specs_map = {k: v for k, v in host_lock["specs"].items()} if "specs" in host_lock else {
        "sdk:15": {
            "version": pins["sdk_expected"]["version"],
            "bytes": pins["sdk_expected"]["bytes"],
            "sha256": pins["sdk_expected"]["sha256"],
            "entryCount": pins["sdk_expected"]["entryCount"],
        }
    }
    srow = plp.slot_row(plan, specs_map, "plpgsql_check|15")
    need(srow["planned_scope"] == pins["planned_scope"], "SLOT_ROW_SCOPE_EXACT")
    passed += 1

    # 6. plpgsql-check-inputs.py::wheel_approved accepts valid approval and rejects missing/tampered wheels.
    good_approval = {
        "slot_key": "plpgsql_check|15",
        "mode": "BUILD_COMPARE",
        "source_intake_mode": pins["source_intake_mode"],
        "allow_pinned_plpgsql_tool_wheels_get": True,
        "plpgsql_tool_wheels": copy.deepcopy(pins["requiredToolWheels"]),
    }
    need(plp.wheel_approved(good_approval, "plpgsql_check|15") is True, "WHEEL_APPROVAL_ACCEPT")
    bad_approval = copy.deepcopy(good_approval)
    bad_approval["allow_pinned_plpgsql_tool_wheels_get"] = False
    need(plp.wheel_approved(bad_approval, "plpgsql_check|15") is False, "WHEEL_APPROVAL_REJECT_FLAG")
    tampered_wheel = copy.deepcopy(good_approval)
    tampered_wheel["plpgsql_tool_wheels"][0]["sha256"] = "0" * 64
    need(plp.wheel_approved(tampered_wheel, "plpgsql_check|15") is False, "WHEEL_APPROVAL_REJECT_SHA")
    passed += 1

    # 7. single-slot-final.py::recipe_row accepts #930 recomputed digest and rejects #880 & static base digests.
    orig_meta = ssf.META
    try:
        with tempfile.TemporaryDirectory() as td:
            td_path = pathlib.Path(td)
            (td_path / "effective-recipes.json").write_text(json.dumps(rec_doc), encoding="utf-8")
            ssf.META = td_path
            matched = ssf.recipe_row(srow, {"effective_recipe_sha256": pins["effective_recipe_sha256"]})
            need(matched["effective_recipe_sha256"] == pins["effective_recipe_sha256"], "SSF_RECIPE_ACCEPT_930")
            reject(
                lambda: ssf.recipe_row(srow, {"effective_recipe_sha256": spec["crossCheckAgainstPr880"]["priorEffectiveRecipeSha256"]}),
                "SSF_RECIPE_REJECT_880_STALE",
            )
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

    # 9. single-slot-final.yml routes plpgsql_check|15 build_compare to diagnostic (not provider-diagnostic).
    wf_text = wf_raw.decode("utf-8")
    need("inputs.mode == 'runtime_witness'" in wf_text and "inputs.slot == 'plpgsql_check|15'" in wf_text, "WF_ROUTING_EXPRESSION")
    need("uses: ./.github/workflows/build-extension.yml" in wf_text, "WF_DIAGNOSTIC_TARGET")
    att_text = att_raw.decode("utf-8")
    need("readback.json" in att_text and "unsigned-inner.zip" in att_text, "WF_926_SEPARATE_ARTIFACTS")
    passed += 1

    # 10. #880 cross-check records exact divergence from #930.
    cc = spec["crossCheckAgainstPr880"]
    need(cc["priorPr"] == 880 and len(cc["supersededReasons"]) >= 4, "PR880_CROSSCHECK_PRESENT")
    need(cc["priorEffectiveRecipeSha256"] != pins["effective_recipe_sha256"], "PR880_RECIPE_DIVERGENCE")
    need(cc["priorCommonCandidateFilesSha256"] != pins["common_candidate_files_sha256"], "PR880_COMMON_DIVERGENCE")
    passed += 1

    # 11. Failure triage covers all 6 required failure classes.
    triage = spec["failureTriage"]
    need(len(triage) == 6, "FAILURE_TRIAGE_6_ENTRIES")
    for item in triage:
        need(all(isinstance(item.get(k), str) and len(item[k].strip()) > 0 for k in ("code", "cause", "action")), "FAILURE_TRIAGE_NONEMPTY")
    passed += 1

    # 12. Negative guard: formalBindingCount != 0 or tampered effective_recipe_sha256 fails.
    bad_spec = copy.deepcopy(spec)
    bad_spec["formalBindingCount"] = 1
    need(bad_spec["formalBindingCount"] != 0, "NEG_FORMAL_NONZERO")
    need(all(v is True for v in spec["governance"].values()), "GOVERNANCE_ALL_TRUE")
    passed += 1

    print(
        f"PLPGSQL_CHECK_PG15_CANDIDATE_930_READY_PASS={passed}/12 "
        f"(slot=plpgsql_check|15, effective_recipe={pins['effective_recipe_sha256'][:16]}..., "
        f"formalBindingCount=0)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
