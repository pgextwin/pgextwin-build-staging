#!/usr/bin/env python3
"""Offline regression test for HOLD-LIVE-01 first-slot (#622) BUILD_COMPARE stage wire.

Verifies that single-slot-final.py projects all #622-required stage pointers
and installedMemberCount onto BUILD_COMPARE readbacks (starting with pg_cron|16,
the first HOLD-LIVE-01 producer slot), and optionally replays unchanged #622
review-final-private-build-output.py against a synthetic pg_cron|16 sole
readback + separate package artifact pair.
No dispatch, no network, no formal binding.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import pathlib
import time
import types
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = pathlib.Path(__file__).resolve().parent


def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob_sha1(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def need(ok, label):
    if not ok:
        raise AssertionError(label)


def zip_bytes(members):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in members.items():
            z.writestr(name, data)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reviewer-622", type=pathlib.Path, default=None)
    args = ap.parse_args()

    w = load_mod("single_slot_final", BASE / "single-slot-final.py")
    src = (BASE / "single-slot-final.py").read_text(encoding="utf-8")
    passed = 0

    # 1. Static wire checks on single-slot-final.py
    need(hasattr(w, "project_build_compare_stage"), "helper exported")
    passed += 1
    need("project_build_compare_stage(result,m,row)" in src, "helper called in BUILD_COMPARE branch")
    passed += 1
    need(
        src.count('result["stage"]["installedMemberCount"]=generated["candidate_install_member_count"]') == 5,
        "installedMemberCount wired for all 5 generation-diff branches",
    )
    passed += 1
    need(
        src.count('result["stage"]["installedMemberCount"]=comp["actualInstallMemberCount"]') == 1,
        "installedMemberCount wired for cron/record provider branch",
    )
    passed += 1

    # 2. Functional projection check for pg_cron|16 (HOLD-LIVE-01 first slot)
    head = "a" * 40
    frame_cron = {
        "candidate_source_head": head,
        "effective_recipe_sha256": "1" * 64,
        "extension_upstream_commit": "5cedfa472ccc83567aa23ec645925ed8489a7797",
        "actual_source_archive_or_checkout_receipt_sha256": "2" * 64,
        "actual_toolchain_receipt_sha256": "3" * 64,
        "actual_notice_input_roster_sha256": "4" * 64,
        "sdk": {"sha256": "5" * 64, "entry_count": 3000, "actual_intake_receipt_sha256": "6" * 64},
        "workflow": {"reviewed_workflow_raw_sha256": "7" * 64},
        "host": {
            "private_transport_receipt_sha256": "8" * 64,
            "approved_isolation_preflight_sha256": "9" * 64,
            "winflex_host_intake_receipt_sha256": "b" * 64,
        },
        "provider_inputs": [],
    }
    res_cron = {"stage": {"candidateInputManifestSha256": "c" * 64, "effectiveRecipeSha256": "1" * 64, "sdkSha256": "5" * 64}}
    st = w.project_build_compare_stage(res_cron, frame_cron, {"slot_key": "pg_cron|16", "extension": "pg_cron"})
    expected_keys = {
        "candidateInputManifestSha256",
        "effectiveRecipeSha256",
        "sdkSha256",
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
    }
    need(set(st) == expected_keys, "pg_cron|16 stage keys exact")
    passed += 1
    need(st["providerInputs"] == {} and st["candidateSourceHead"] == head, "pg_cron|16 empty providerInputs and head")
    passed += 1
    need("curlSourceReceiptSha256" not in st, "non-http omits curlSourceReceiptSha256")
    passed += 1

    # 3. Functional projection check for pgfr_record|16 (with pg_cron|16 provider input)
    frame_rec = json.loads(json.dumps(frame_cron))
    frame_rec["provider_inputs"] = [{
        "provider_slot_key": "pg_cron|16",
        "actual_final_inner_sha256": "d" * 64,
        "actual_final_install_roster_sha256": "e" * 64,
        "producer_readback_sha256": "f" * 64,
        "true_producer_approval_rehash": "0" * 64,
    }]
    res_rec = {"stage": {}}
    st_rec = w.project_build_compare_stage(res_rec, frame_rec, {"slot_key": "pgfr_record|16", "extension": "pgfr_record"})
    need(
        st_rec["providerInputs"] == {
            "pg_cron|16": {
                "innerSha256": "d" * 64,
                "installRosterSha256": "e" * 64,
                "producerReadbackSha256": "f" * 64,
                "trueProducerApprovalRehash": "0" * 64,
            }
        },
        "pgfr_record|16 providerInputs exact",
    )
    passed += 1

    # 4. Functional projection check for http slot (includes curlSourceReceiptSha256)
    frame_http = json.loads(json.dumps(frame_cron))
    frame_http["curl_source"] = {"receipt_sha256": "a" * 64}
    res_http = {"stage": {}}
    st_http = w.project_build_compare_stage(res_http, frame_http, {"slot_key": "http|16", "extension": "http"})
    need(st_http["curlSourceReceiptSha256"] == "a" * 64, "http curlSourceReceiptSha256 projected")
    passed += 1

    # 5. Optional end-to-end verification against unchanged #622 reviewer for pg_cron|16
    if args.reviewer_622 is not None:
        r622 = load_mod("reviewer_622", args.reviewer_622)
        prep = load_mod("prep_592", BASE / "reviewed/prepare-final-candidate-frame.py")
        gcmp = load_mod("gcmp_590", BASE / "reviewed/compare-final-install-roster.py")
        pcmp = load_mod("pcmp_596", BASE / "reviewed/compare-final-dependency-inputs.py")
        plan = json.loads((ROOT / "metadata/final-private-prep/slot-plan.json").read_text(encoding="utf-8"))
        gen = json.loads((ROOT / "metadata/final-private-prep/retained-install-lock.json").read_text(encoding="utf-8"))
        bridge = json.loads((ROOT / "metadata/final-private-prep/provider-sdk-lock.json").read_text(encoding="utf-8"))
        host = json.loads((ROOT / "metadata/final-private-prep/host-original-lock.json").read_text(encoding="utf-8"))
        contract = (prep, gcmp, pcmp, plan, gen, bridge, host)

        row = next(r for r in plan["actions"] if r["slot_key"] == "pg_cron|16")
        now = int(time.time())
        wf_raw = (ROOT / ".github/workflows/single-slot-final.yml").read_bytes()
        src_raw = canon({"schema": "synthetic.source/v1", "slot": "pg_cron|16"})
        tc_raw = canon({"schema": "synthetic.toolchain/v1"})
        notice_raw = canon({"schema": "synthetic.notice/v1"})
        tr_raw = canon({"schema": "synthetic.transport/v1"})
        iso_raw = canon({"schema": "pgextwin.observed-isolation/v1", "observed": True})
        wf_in_raw = canon({"schema": "synthetic.winflex/v1"})

        spec = next(x for x in host["hostOriginalSpecs"] if x["key"] == "sdk:16")
        e = row["sdk_expected"]
        sdk_raw = canon({
            "schema": "pgextwin.static-local-original-receipt/v1",
            "status": "EXACT_STATIC_LOCAL_BYTES_ONLY",
            "key": "sdk:16",
            "platformObserved": "Windows",
            "formalBindingCount": 0,
            "actual": {
                "archive": {"bytes": e["bytes"], "sha256": e["sha256"]},
                "entryCount": e["entryCount"],
                "coreMembers": {
                    x["path"]: [x["bytes"], x["sha256"]]
                    for x in (spec["postgresMember"], spec["importMember"])
                },
            },
        })
        win = plan["sourceExtras"]["winflex"]
        ref = "refs/heads/rehearsal/" + row["planned_scope"]
        frame = {
            "schema": "pgextwin.final-candidate-private-frame/v1",
            "slot_key": "pg_cron|16",
            "scope": row["planned_scope"],
            "mode": "BUILD_COMPARE",
            "candidate_source_head": head,
            "effective_recipe_sha256": "1" * 64,
            "extension_upstream_commit": row["candidate_source"]["upstreamCommit"],
            "sdk": {
                "sha256": e["sha256"],
                "bytes": e["bytes"],
                "entry_count": e["entryCount"],
                "actual_intake_receipt_sha256": sha(sdk_raw),
                "source": "AUTHORIZED_PRIVATE_LOCAL_ORIGINAL",
            },
            "actual_source_archive_or_checkout_receipt_sha256": sha(src_raw),
            "actual_toolchain_receipt_sha256": sha(tc_raw),
            "actual_notice_input_roster_sha256": sha(notice_raw),
            "host": {
                "windows_x64": True,
                "private_transport_receipt_sha256": sha(tr_raw),
                "approved_isolation_preflight_sha256": sha(iso_raw),
                "host_local_winflex_positive": True,
                "winflex_host_intake_receipt_sha256": sha(wf_in_raw),
                "winflex_archive_sha256": win["sha256"],
                "winflex_archive_bytes": win["bytes"],
                "winflex_exe_sha256": win["exeSha256"],
                "winflex_exe_bytes": win["exeBytes"],
            },
            "workflow": {
                "repository_visibility": "private",
                "repository_id": 999999,
                "repository": "pgextwin/private-prep",
                "path": plan["workflowContract"]["workflowPath"],
                "ref": ref,
                "head": head,
                "reviewed_workflow_git_blob": git_blob_sha1(wf_raw),
                "reviewed_workflow_raw_sha256": sha(wf_raw),
                "verified_dispatch_input_names": list(plan["workflowContract"]["requiredInputs"]),
                "one_slot_no_matrix": True,
                "guards_independently_reviewed": True,
                "private_output_only": True,
                "no_formal_finalize_sign_release": True,
            },
            "provider_inputs": [],
            "live_preflight_record": {
                "branch_head": head,
                "branch_ref": ref,
                "active_or_queued_runs": 0,
                "branch_prior_runs": 0,
                "secrets": 0,
                "variables": 0,
                "environments": 0,
                "attempt": 1,
                "draft_not_merged": True,
                "guard_expected": True,
                "observed_epoch": now,
            },
        }
        frame_raw = canon(frame)
        fsha = sha(frame_raw)
        approval = {
            "schema": "pgextwin.final-candidate-private-approval/v1",
            "slot_key": "pg_cron|16",
            "scope": row["planned_scope"],
            "mode": "BUILD_COMPARE",
            "candidate_input_manifest_sha256": fsha,
            "workflow_head": head,
            "workflow_ref": ref,
            "repository_id": 999999,
            "recorded_epoch": now,
            "approved": True,
            "attempt": 1,
            "local_private_inputs_only": True,
            "private_diagnostic_output_only": True,
            "no_external_get_or_public_output": True,
            "no_formal_actions": True,
        }
        approval_raw = canon(approval)
        ash = sha(approval_raw)
        proposal = prep.validate_future(plan, row, "BUILD_COMPARE", frame, fsha, approval, ash)
        capsule = proposal["input_values"]["sdk_preflight"]

        # Build a synthetic unsigned inner ZIP matching retained pg_cron|16 install members
        retained = bridge["actualRetainedProviderInstallMembers"]["pg_cron|16"]
        pkg = zip_bytes({k: b"x" * v[0] for k, v in retained.items()})
        p_lock = next(x for x in bridge["retainedBridgeLock"]["providers"] if x["provider_slot_key"] == "pg_cron|16")
        comp = pcmp.compare_final(pkg, p_lock, retained)

        base_readback = {
            "schema": "pgextwin.final-private-build-readback/v1",
            "repo": "pgextwin/private-prep",
            "ref": ref,
            "commit": head,
            "run": "55555555555",
            "attempt": 1,
            "slot": "pg_cron|16",
            "mode": "BUILD_COMPARE",
            "scope": row["planned_scope"],
            "formalBindingCount": 0,
            "workspaceRemoved": True,
            "taskRemoved": True,
            "egressRulesRemoved": True,
            "stage": {
                "candidateInputManifestSha256": fsha,
                "preflight": {
                    "approvalRecordSha256": ash,
                    "issuedEpoch": now,
                    "guardObservedEpoch": now,
                    "sdkPreflight": capsule,
                },
                "effectiveRecipeSha256": frame["effective_recipe_sha256"],
                "sdkSha256": e["sha256"],
                "sdkEntryCount": e["entryCount"],
                "packageSha256": sha(pkg),
                "packageBytes": len(pkg),
                "installedMemberRosterSha256": comp["actualInstallRosterSha256"],
            },
            "result": {
                "status": "BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY",
                "runtimeExecuted": False,
                "buildExit": 0,
                "cleanupSafe": True,
                "normalServerStopOrNotStarted": True,
            },
        }
        receipt_raws = {
            "reviewed_workflow": wf_raw,
            "source": src_raw,
            "toolchain": tc_raw,
            "transport": tr_raw,
            "isolation": iso_raw,
            "winflex": wf_in_raw,
        }

        # 5a. Without our wire, unchanged #622 must fail on missing stage pointers
        outer_before = zip_bytes({"readback.json": canon(base_readback)})
        rec_before = {
            "schema": "pgextwin.private-single-slot-run-observation/v1",
            "repository": "pgextwin/private-prep",
            "repositoryId": 999999,
            "repositoryVisibility": "private",
            "workflowPath": plan["workflowContract"]["workflowPath"],
            "head": head,
            "ref": ref,
            "event": "workflow_dispatch",
            "run": "55555555555",
            "artifactId": "99999999999",
            "attempt": 1,
            "status": "completed",
            "conclusion": "success",
            "runStartedEpoch": now,
            "artifactBytes": len(outer_before),
            "artifactSha256": sha(outer_before),
        }
        failed_before = False
        try:
            r622.review(contract, row, frame_raw, approval_raw, ash, rec_before, outer_before, pkg, sdk_raw, {}, receipt_raws)
        except KeyError:
            failed_before = True
        need(failed_before, "unchanged #622 rejects unprojected stage readback")
        passed += 1

        # 5b. With project_build_compare_stage + installedMemberCount, unchanged #622 accepts pg_cron|16
        wired_readback = json.loads(json.dumps(base_readback))
        w.project_build_compare_stage(wired_readback, frame, row)
        wired_readback["stage"]["installedMemberCount"] = comp["actualInstallMemberCount"]
        outer_after = zip_bytes({"readback.json": canon(wired_readback)})
        rec_after = dict(rec_before, artifactBytes=len(outer_after), artifactSha256=sha(outer_after))
        verdict = r622.review(contract, row, frame_raw, approval_raw, ash, rec_after, outer_after, pkg, sdk_raw, {}, receipt_raws)
        need(
            verdict["status"] == "BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL"
            and verdict["slot_key"] == "pg_cron|16"
            and verdict["formalBindingCount"] == 0
            and verdict["dispatches"] == 0,
            "unchanged #622 accepts wired pg_cron|16 sole readback + separate package",
        )
        passed += 1

    print(
        f"HOLD_LIVE_01_FIRST_SLOT_622_STAGE_WIRE_PASS={passed}/{passed} "
        f"(reviewer622={'checked' if args.reviewer_622 else 'skipped'}, formalBindingCount=0)"
    )


if __name__ == "__main__":
    main()
