#!/usr/bin/env python3
"""Render unsigned input worksheets only. No network, ticket, dispatch or private payload."""
import argparse
import importlib
import json
import os
from pathlib import Path

local = importlib.import_module("prepare-local-bridge-frame")
prep, w, need = local.prep, local.w, local.need
ROOT = local.ROOT
DOC = ROOT / "docs/bridge-scoped-inputs"
FLOW = ".github/workflows/single-slot-final.yml"
REF = "refs/heads/candidate/final-296-v1"
REPO = "pgextwin/private-prep"
BUILD = "BUILD_COMPARE"
RECORD = "BOUNDED_RUNTIME_WITNESS"
OWN = "BRIDGE_WITNESS"
PINS = "c2f2d69a235116c26b9324c310ed54b05e06f6ca3463ab1731b7a88d1b6b79be"
HISTORY = "fb7c2c2b48c4c0e6296d3e247704a1b4fd7bbe3b45641fff60940e376fcda074"
PUBLIC = "b626263bdcce2f4a5c9245683eaa0ab45d6dc6441d4423bbbc3d41cc5f458f65"
BASE = "4c52ab5e8971d8aa7d3e59b92214b48380d23119509d78a3e2d60b986bca1053"
OVERLAY = "d3d9e1a9f31459300047d1234fda7869086c3251e74f61c21a2efbeb78e92420"
PROGRAMS = {"pgfr_record": "record16-runtime", "pgfr_analyze": "analyze-runtime",
            "timeseries": "timeseries-runtime"}


def pinned(path, digest):
    raw = path.read_bytes()
    need(w.sha(raw) == digest, "PIN_CHANGED")
    return w.parse(raw)


def recipes(index):
    rows = {r["slot_key"]: r for r in index["slots"]}
    need(len(rows) == len(index["slots"]) == 296 and index["formalBindingCount"] == 0,
         "EXPECTED_296")
    return rows


def operations(plan):
    for row in plan["actions"]:
        if row["central_provider"]:
            yield row, BUILD
    for row in plan["actions"]:
        if row["consumer_bridge"]:
            yield row, RECORD if row["kind"] == BUILD else OWN


def scope(row, mode):
    return row["planned_runtime_scope" if mode == RECORD else "planned_scope"]


def render(args):
    history = pinned(args.index_876, HISTORY)
    public = recipes(pinned(args.public_930, PUBLIC))
    base = recipes(pinned(args.private_956, BASE))
    overlay = recipes(pinned(args.private_overlay, OVERLAY))
    plan = w.fixed_plan()
    rows = []
    for row, mode in operations(plan):
        slot, major = row["slot_key"], row["pg_major"]
        sdk = row["sdk_expected"]
        raw = history["host"]["receipts"][str(major)]
        need(raw["archiveSha256"] == sdk["sha256"], "WRONG_HOST_RECEIPT")
        for index in (public, base, overlay):
            r = index[slot]
            need(r["upstream_commit"] == row["candidate_source"]["upstreamCommit"]
                 and r["manifest_sha256"] == row["candidate_source"]["virtualSelectedManifestSha256"]
                 and r["expected_sdk_sha256"] == sdk["sha256"]
                 and r["expected_sdk_bytes"] == sdk["bytes"], "PLAN_RECIPE_DRIFT")
        r = overlay[slot]
        program = "prepare-seq1-dispatch" if mode == BUILD else PROGRAMS[row["extension"]]
        if mode == BUILD:
            need(prep.row_plan(slot)[1] == row, "WRONG_BUILD")
        else:
            need(prep.module(program).plan_row(slot)[1] == row, "WRONG_WITNESS")
        item = dict(slot=slot, mode=mode, sequence=row["sequence"], scope=scope(row, mode),
                    program=program + ".py", dependencies=row["depends_on_provider_slots"],
                    sdkReceipt=raw["receiptSha256"], manifest=r["manifest_sha256"],
                    source=r["upstream_commit"], sdk=sdk["sha256"],
                    recipe930=public[slot]["effective_recipe_sha256"],
                    recipe956=base[slot]["effective_recipe_sha256"],
                    recipeOverlay=overlay[slot]["effective_recipe_sha256"])
        diag = diagnostic(row, mode)
        item.update(inputs=diag["inputs"], job=diag["job"],
                    sourceIntake=diag["approvalRequest"]["source_intake_mode"],
                    sdkBytes=sdk["bytes"], sdkEntries=sdk["entryCount"])
        if mode == BUILD:
            item["baselineMembers"] = row["prior_baseline"]["oldInstalledCount"]
            if slot == "pg_cron|16":
                item["existingInput"] = "#938"
        if row["selected_SDK_edge"]:
            need((raw["selectedMembers"], raw["selectedMemberRosterSha256"]) ==
                 (sdk["selectedPgfrMemberCount"], sdk["selectedPgfrMemberRosterSha256"]), "SDK_SELECTION")
            item["selectedRoster"] = raw["selectedMemberRosterSha256"]
        rows.append(item)
    paths = [FLOW, ".github/workflows/build-extension.yml",
             ".github/workflows/central-extension-attested.yml",
             ".github/workflows/record16-extension-attested.yml"]
    return {"schema": "pgextwin.bridge-scoped-inputs/v1", "approval": None, "dispatches": 0,
            "formalBindingCount": 0, "connectedEdges": 0,
            "staging930": "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
            "staging956": "c4ebcc1b2d3d1bd3a93452ec390d0826e49ef019",
            "privateBase": "1717da22717ab975c63577262c63861d34a1b4c1",
            "indexes": {"public930": PUBLIC, "private956": BASE, "privateOverlay": OVERLAY},
            "diagnostic": {"repository": REPO, "ref": REF, "workflow": FLOW,
                           "workflowBlob": w.blob((ROOT/FLOW).read_bytes()),
                           "combined": "single-slot-final-{run}-a1",
                           "readback": "single-slot-final-readback-{run}-a1",
                           "package": "single-slot-final-package-{run}-a1"},
            "workflowSha256": {p: w.sha((ROOT/p).read_bytes()) for p in paths},
            "host": {"run": history["host"]["run"], "artifact": history["host"]["artifact"],
                     "winflexReceipt": prep.WINFLEX_RECEIPT_SHA256},
            "isolationReceipt": history["isolation"]["readbackSha256"], "operations": rows}


def ticket(row, mode, ref):
    return dict(schema="pgextwin.final-candidate-private-approval/v1", scope=scope(row, mode),
                slot_key=row["slot_key"], mode=mode, workflow_ref=ref, workflow_head=None,
                repository_id=None, recorded_epoch=None, candidate_input_manifest_sha256=None,
                approved=False, attempt=1, private_diagnostic_output_only=True, no_formal_actions=True)


def observation(ref):
    return dict(branch_ref=ref, branch_head=None, branch_prior_runs=None, active_or_queued_runs=None,
                secrets=None, variables=None, environments=None, attempt=None, observed_epoch=None,
                guard_expected=None)


def diagnostic(row, mode):
    slot = row["slot_key"]
    runtime = mode != BUILD
    ts = row["extension"] == "timeseries"
    b = prep.q.bridge_helper()
    route = prep.module("timeseries-runtime").contract(slot) if ts else b.route(slot)
    intake = route["intake"] if ts else route["mode"]
    if mode == RECORD:
        intake = prep.module("record16-runtime").runtime_contract(slot)["intake"]
    pre = observation(REF)
    pre.update(candidate_not_merged_to_main=None, same_head_workflow_slot_prior_runs=None,
               same_head_workflow_slot=dict(head=None, workflow=FLOW, slot=slot))
    if mode == RECORD:
        pre.update(same_head_workflow_slot_mode_prior_runs=None,
                   same_head_workflow_slot_mode=dict(pre["same_head_workflow_slot"], mode="runtime_witness"))
    a = ticket(row, mode, REF)
    a.update(private_dispatch_inputs_only=True, no_other_external_get_or_public_output=True,
             allow_pinned_get=True, sdk_url=route["sdk_url"], sdk_sha256=row["sdk_expected"]["sha256"],
             allow_pinned_winflex_get=False, source_intake_mode=intake,
             allow_pinned_source_get=mode != RECORD,
             source_git_url=None if mode == RECORD else route["source_url"],
             source_commit=None if mode == RECORD else route["source_commit"])
    flags = ["sdk", "isolation", "winflex-receipt", "live-preflight"]
    if not runtime:
        flags = ["sdk-receipt", "isolation-receipt", "winflex-receipt", "live-preflight", "source-reference"]
    if mode == OWN:
        a["allow_private_same_run_own_package_artifact"] = True
    if ts:
        flags.extend(["cron", "cron-frame", "cron-approval", "partman", "partman-frame", "partman-approval"])
        a["allow_pinned_timeseries_provider_artifact_get"] = True
        a["timeseries_provider_grants"] = [dict(provider_slot_key=k, provider_repository=REPO,
            provider_run=None, provider_artifact_id=None, provider_head=None, provider_outer_bytes=None,
            provider_outer_sha256=None, provider_descriptor_sha256=None) for k in row["depends_on_provider_slots"]]
    elif row["depends_on_provider_slots"]:
        flags.extend(["provider" if runtime else "provider-reference", "producer-frame", "producer-approval"])
        a.update(allow_pinned_provider_artifact_get=True, provider_repository=REPO, provider_run=None,
                 provider_artifact_id=None, provider_head=None, provider_outer_bytes=None,
                 provider_outer_sha256=None, provider_input_sha256=None)
        if runtime:
            flags.extend(["record-output", "record-frame", "record-approval"])
            a.update(allow_pinned_record_artifact_get=True, record_repository=REPO, record_run=None,
                     record_artifact_id=None, record_head=None, record_outer_bytes=None,
                     record_outer_sha256=None, record_output_descriptor_sha256=None)
    if mode == RECORD:
        flags.append("notice")
    return dict(workflow=FLOW, ref=REF, job="provider-diagnostic" if runtime or row["depends_on_provider_slots"]
                else "diagnostic", framePathArguments=flags, approvalRequest=a,
                live=dict(repository=REPO, repository_visibility="private", repository_id=None,
                          windows_x64=None, guards_independently_reviewed=None, live_preflight_record=pre),
                inputs=dict(slot=slot, mode="runtime_witness" if runtime else "build_compare",
                            expected_commit=None, sdk_preflight=None, private_input_envelope=None,
                            allow_pinned_get=True))


def local_template(plan, row, mode):
    ref = "refs/heads/rehearsal/" + scope(row, mode)
    a = ticket(row, mode, ref)
    a.update(local_private_inputs_only=True, no_external_get_or_public_output=True)
    pre = dict(observation(ref), draft_not_merged=None)
    wf = dict(repository_visibility="private", repository_id=None, repository=None,
              path=plan["workflowContract"]["workflowPath"], ref=ref, head=None,
              verified_dispatch_input_names=plan["workflowContract"]["requiredInputs"],
              one_slot_no_matrix=None, guards_independently_reviewed=None,
              private_output_only=None, no_formal_finalize_sign_release=None)
    sdk = row["sdk_expected"]
    sd = dict(sha256=sdk["sha256"], bytes=sdk["bytes"], entry_count=sdk["entryCount"],
              source="AUTHORIZED_PRIVATE_LOCAL_ORIGINAL")
    if row["selected_SDK_edge"]:
        sd.update(selected_member_count=sdk["selectedPgfrMemberCount"],
                  selected_member_roster_sha256=sdk["selectedPgfrMemberRosterSha256"])
    f = dict(schema="pgextwin.final-candidate-private-frame/v1", slot_key=row["slot_key"],
             mode=mode, scope=a["scope"], workflow=wf, live_preflight_record=pre, sdk=sd,
             extension_upstream_commit=row["candidate_source"]["upstreamCommit"],
             host=dict(windows_x64=None), candidate_source_head=None, effective_recipe_sha256=None,
             actual_notice_input_roster_sha256=None, provider_inputs=[
                 dict(provider_slot_key=k, actual_final_inner_sha256=None, actual_final_install_roster_sha256=None,
                      producer_readback_sha256=None, true_producer_approval_rehash=None,
                      privately_preserved=None, producer_normal_cleanup=None) for k in row["depends_on_provider_slots"]])
    if mode != BUILD:
        f["actual_final_package"] = dict(actual_inner_sha256=None, actual_install_roster_sha256=None,
            actual_producer_readback_sha256=None, true_producer_approval_rehash=None, privately_preserved=None)
    receipts = dict.fromkeys(sorted(local.FILES))
    originals = dict(slot_key=row["slot_key"], mode=mode, head=None, sdkArchive=None, sdkReceipt=None,
                     receiptFiles=receipts, receiptSha256=receipts.copy())
    return dict(worksheet=f, originals=originals, approvalRequest=a)


def templates():
    plan = w.fixed_plan()
    index = pinned(DOC/"pins.json", PINS)
    need(index["indexes"] == dict(public930=PUBLIC, private956=BASE, privateOverlay=OVERLAY)
         and all(w.sha((ROOT/name).read_bytes()) == digest for name, digest in index["workflowSha256"].items()),
         "WORKFLOW_OR_INDEX_DRIFT")
    ops = operations(plan)
    for item, (row, mode) in zip(index["operations"], ops, strict=True):
        need((item["slot"], item["mode"], item["scope"], item["dependencies"]) ==
             (row["slot_key"], mode, scope(row, mode), row["depends_on_provider_slots"]), "OPERATION_CHANGED")
        diag = diagnostic(row, mode)
        need(item["inputs"] == diag["inputs"] and item["job"] == diag["job"]
             and item["sourceIntake"] == diag["approvalRequest"]["source_intake_mode"], "ROUTE_DRIFT")
        yield dict(pins=item, diagnostic=diag, localOnly=local_template(plan, row, mode))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="op", required=True)
    verify = sub.add_parser("verify")
    for name in ("public-930", "private-956", "private-overlay", "index-876"):
        verify.add_argument("--" + name, type=Path, required=True)
    sub.add_parser("templates").add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    if args.op == "verify":
        need(render(args) == pinned(DOC/"pins.json", PINS), "STALE_PACK")
    else:
        need(not args.out.resolve().is_relative_to(ROOT), "OUTPUT_OUTSIDE_STAGING")
        args.out.mkdir(mode=0o700, exist_ok=False)
        for t in templates():
            path = args.out / (t["pins"]["scope"] + ".json")
            with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as dst:
                json.dump(t, dst, indent=2)
    print("24 scoped inputs, 0 approvals, 0 dispatches, 0 formal bindings")


if __name__ == "__main__":
    main()
