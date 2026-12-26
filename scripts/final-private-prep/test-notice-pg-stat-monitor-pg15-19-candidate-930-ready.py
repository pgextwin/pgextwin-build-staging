#!/usr/bin/env python3
"""Offline verification for #930-bound NOTICE minimal batch (pg_stat_monitor PG15-19) dispatch-ready input."""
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
SPEC_PATH = REPO / "docs/notice-pg-stat-monitor-pg15-19-candidate-930-dispatch-ready-v1/notice-pg-stat-monitor-pg15-19-dispatch-input.json"


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


def load_mod(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def need(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def reject(fn, msg: str) -> None:
    try:
        fn()
    except Exception:
        return
    raise AssertionError(msg)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reviewer-622", type=pathlib.Path, default=None)
    args = ap.parse_args()

    spec = json.loads(SPEC_PATH.read_bytes().decode("utf-8"))
    q1 = load_mod("q1_intake", BASE / "seq1-same-run-intake.py")
    n61 = load_mod("n61_inputs", BASE / "notice-61-inputs.py")
    rc = load_mod("rc_recompute", BASE / "recompute-candidate-effective-recipes.py")
    ssf = load_mod("ssf_main", BASE / "single-slot-final.py")

    passed = 0
    dt = spec["dispatchTarget"]
    sp = spec["sharedPins"]
    slots = spec["slotInputs"]

    # 1. Schema, target, numerator increment, governance, and requiredAppliedStack exact.
    need(spec["schema"] == "pgextwin.notice-pg-stat-monitor-pg15-19-candidate-930-dispatch-ready/v1", "SCHEMA_EXACT")
    need(spec["target"]["slotCount"] == 5 and len(slots) == 5, "SLOT_COUNT_5")
    need(spec["target"]["slots"] == [f"pg_stat_monitor|{m}" for m in (15, 16, 17, 18, 19)], "SLOT_LIST_EXACT")
    need(spec["target"]["waveTier"] == "wave2-meson-ninja-gated" and spec["target"]["adapterExternalFetchKind"] == "meson-ninja-pypi-wheels", "WAVE2_MESON_NINJA")
    nc = spec["target"]["numeratorChange"]
    need(nc["before"] == "50/83" and nc["after"] == "55/83" and nc["delta"] == 5 and nc["formalBindingCount"] == 0, "NUMERATOR_EXACT")
    need(all(v is True for v in spec["governance"].values()), "GOVERNANCE_ALL_TRUE")
    need(dt["requiredAppliedStack"] == [842, 847, 850, 926, 929, 930], "APPLIED_STACK_EXACT")
    passed += 1

    # 2. Workflow pins match disk verbatim.
    wf_raw = (REPO / dt["workflow"]).read_bytes()
    att_raw = (REPO / dt["attestedWorkflow"]).read_bytes()
    need(sha_bytes(wf_raw) == dt["workflowRawSha256"], "WF_RAW_SHA_EXACT")
    need(git_blob_sha1(wf_raw) == dt["workflowGitBlobSha1"], "WF_BLOB_SHA_EXACT")
    need(sha_bytes(att_raw) == dt["attestedWorkflowRawSha256"], "ATT_RAW_SHA_EXACT")
    passed += 1

    # 3. notice-61-slot-manifest.json bytes, SHA-256, and mesonNinjaPins match disk verbatim.
    n61_raw = (REPO / sp["notice61ManifestPath"]).read_bytes()
    need(len(n61_raw) == sp["notice61ManifestBytes"] and sha_bytes(n61_raw) == sp["notice61ManifestSha256"], "NOTICE61_MANIFEST_EXACT")
    n61_obj = json.loads(n61_raw.decode("utf-8"))
    need(sp["mesonNinjaPins"] == n61_obj["mesonNinjaPins"], "MESON_NINJA_PINS_EXACT")
    passed += 1

    # 4. pg_stat_monitor extension.json, adapter.ps1, and both notice files on disk match pinned hashes.
    man_raw = (REPO / sp["manifestPath"]).read_bytes()
    need(len(man_raw) == sp["manifestBytes"] and sha_bytes(man_raw) == sp["manifestSha256"], "PG_STAT_MONITOR_MANIFEST_EXACT")
    adp_raw = (REPO / sp["adapterPath"]).read_bytes()
    need(len(adp_raw) == sp["adapterBytes"] and sha_bytes(adp_raw) == sp["adapterSha256"], "PG_STAT_MONITOR_ADAPTER_EXACT")
    for rel, info in sp["noticeFiles"].items():
        b = (REPO / info["repoPath"]).read_bytes()
        need(len(b) == info["bytes"] and sha_bytes(b) == info["sha256"], f"NOTICE_FILE_EXACT:{rel}")
    need(len(sp["noticeZipDestinations"]) == spec["expectedReceipt"]["expectedNoticeDestinationCount"] == 2, "NOTICE_DEST_COUNT_2")
    passed += 1

    # 5. #930 recomputed effective-recipes.json matches common digest and all 5 pg_stat_monitor slots.
    rec_doc = rc.recompute_effective_recipes(REPO)
    need(rec_doc["common_candidate_files_sha256"] == sp["common_candidate_files_sha256"], "COMMON_CANDIDATE_SHA_EXACT")
    by_rec = {r["slot_key"]: r for r in rec_doc["slots"]}
    for s in slots:
        rr = by_rec[s["slot_key"]]
        need(rr["base_effective_recipe_sha256"] == s["base_effective_recipe_sha256"], f"BASE_RECIPE_EXACT:{s['slot_key']}")
        need(rr["effective_recipe_sha256"] == s["effective_recipe_sha256"], f"RECOMPUTED_RECIPE_EXACT:{s['slot_key']}")
        need(rr["effective_recipe_sha256"] != rr["base_effective_recipe_sha256"], f"RECIPE_RECOMPUTED_CHANGED:{s['slot_key']}")
    passed += 1

    # 6. seq1-same-run-intake.py::route matches all 5 pg_stat_monitor slots verbatim.
    for s in slots:
        rt = q1.route(s["slot_key"])
        need(rt["mode"] == s["source_intake_mode"] and rt["needsWinflex"] is False and rt["adapter_external_fetch_kind"] == "meson-ninja-pypi-wheels", f"ROUTE_MODE:{s['slot_key']}")
        need(rt["source_url"] == sp["upstreamUrl"] and rt["source_commit"] == sp["upstreamCommit"], f"ROUTE_SRC:{s['slot_key']}")
        need(rt["sdk_url"] == s["sdk_expected"]["url"] and rt["sdk_sha256"] == s["sdk_expected"]["sha256"], f"ROUTE_SDK:{s['slot_key']}")
    passed += 1

    # 7. seq1-same-run-intake.py::approved accepts valid meson-ninja-gated pg_stat_monitor|15..19 approvals and rejects tampering.
    for s in slots:
        good = {
            "slot_key": s["slot_key"],
            "mode": "BUILD_COMPARE",
            "source_intake_mode": s["source_intake_mode"],
            "allow_pinned_get": True,
            "allow_pinned_source_get": True,
            "allow_pinned_winflex_get": False,
            "allow_pinned_meson_ninja_get": True,
            "meson_ninja_pins": sp["mesonNinjaPins"],
            "sdk_url": s["sdk_expected"]["url"],
            "sdk_sha256": s["sdk_expected"]["sha256"],
            "source_git_url": sp["upstreamUrl"],
            "source_commit": sp["upstreamCommit"],
            "private_dispatch_inputs_only": True,
            "no_other_external_get_or_public_output": True,
        }
        need(q1.approved(good, s["slot_key"]) is True, f"APPROVAL_ACCEPT:{s['slot_key']}")
        need(q1.approved(dict(good, source_commit="0" * 40), s["slot_key"]) is False, f"APPROVAL_REJECT_COMMIT:{s['slot_key']}")
        need(q1.approved(dict(good, allow_pinned_meson_ninja_get=False), s["slot_key"]) is False, f"APPROVAL_REJECT_NO_MESON:{s['slot_key']}")
        need(q1.approved(dict(good, allow_pinned_h3_core_fetch_get=True), s["slot_key"]) is False, f"APPROVAL_REJECT_H3:{s['slot_key']}")
    passed += 1

    # 8. notice-61-inputs.py::slot_row validates all 5 pg_stat_monitor slots against slot-plan.json otherSlots.
    plan = json.loads((REPO / "metadata/final-private-prep/slot-plan.json").read_bytes().decode("utf-8"))
    synth_specs = {
        f"sdk:{s['pg_major']}": {
            "version": s["pg_version"],
            "bytes": s["sdk_expected"]["bytes"],
            "sha256": s["sdk_expected"]["sha256"],
            "entryCount": s["sdk_expected"]["entryCount"],
        }
        for s in slots
    }
    rows = {}
    for s in slots:
        row = n61.slot_row(plan, synth_specs, s["slot_key"], REPO)
        need(row["planned_scope"] == s["planned_scope"] and row["kind"] == "BUILD_COMPARE" and row["depends_on_provider_slots"] == [], f"SLOT_ROW_EXACT:{s['slot_key']}")
        rows[s["slot_key"]] = row
    passed += 1

    # 9. single-slot-final.py::recipe_row accepts #930 recomputed digest and rejects stale static base digest for all 5 slots.
    orig_meta = ssf.META
    try:
        with tempfile.TemporaryDirectory() as td:
            td_path = pathlib.Path(td)
            (td_path / "effective-recipes.json").write_text(json.dumps(rec_doc), encoding="utf-8")
            ssf.META = td_path
            for s in slots:
                matched = ssf.recipe_row(rows[s["slot_key"]], {"effective_recipe_sha256": s["effective_recipe_sha256"]})
                need(matched["effective_recipe_sha256"] == s["effective_recipe_sha256"], f"SSF_RECIPE_ACCEPT_930:{s['slot_key']}")
                reject(
                    lambda s=s: ssf.recipe_row(rows[s["slot_key"]], {"effective_recipe_sha256": s["base_effective_recipe_sha256"]}),
                    f"SSF_RECIPE_REJECT_BASE:{s['slot_key']}",
                )
    finally:
        ssf.META = orig_meta
    passed += 1

    # 10. project_build_compare_stage projects 11 unconditional stage.* fields & omits http-only 12th field for all 5 slots.
    expected_11 = spec["expectedReceipt"]["projectedStageFields11Unconditional"]
    need(len(expected_11) == 11, "STAGE_11_COUNT")
    for s in slots:
        frame = {
            "candidate_source_head": "a" * 40,
            "extension_upstream_commit": sp["upstreamCommit"],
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
        res = {"stage": {"effectiveRecipeSha256": s["effective_recipe_sha256"]}}
        ssf.project_build_compare_stage(res, frame, rows[s["slot_key"]])
        for k in expected_11:
            need(k in res["stage"], f"STAGE_KEY_PRESENT:{s['slot_key']}:{k}")
        need("curlSourceReceiptSha256" not in res["stage"], f"STAGE_12_OMITTED:{s['slot_key']}")
    passed += 1

    # 11. Workflow diagnostic target & #926 separate readback/package artifacts present.
    wf_text = wf_raw.decode("utf-8")
    att_text = att_raw.decode("utf-8")
    need("uses: ./.github/workflows/build-extension.yml" in wf_text, "WF_DIAGNOSTIC_TARGET")
    need("readback.json" in att_text and "unsigned-inner.zip" in att_text, "WF_926_SEPARATE_ARTIFACTS")
    passed += 1

    # 12. Failure triage covers all 6 required failure classes.
    triage = spec["failureTriage"]
    need(len(triage) == 6, "FAILURE_TRIAGE_6_ENTRIES")
    for item in triage:
        need(all(isinstance(item.get(k), str) and len(item[k].strip()) > 0 for k in ("code", "cause", "action")), "FAILURE_TRIAGE_NONEMPTY")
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
        f"NOTICE_PG_STAT_MONITOR_PG15_19_CANDIDATE_930_READY_PASS={passed}/{total} "
        f"(slots=55/83 +5 pg_stat_monitor|15..19, reviewer622={reviewer_status}, formalBindingCount=0)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
