#!/usr/bin/env python3
"""Offline, pre-approval receipt binding for the separate #592 local-only route.

Use an independently supplied private worksheet, never a signed or same-run
frame. No clock substitution, approval generation, GET or dispatch.
"""
import argparse
import importlib.util
import zipfile
import json
import os
from pathlib import Path
import sys
import time
import types

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "prep", ROOT / "scripts/final-private-prep/prepare-seq1-dispatch.py")
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)
w = prep.w
need = prep.need
REVIEWER_SHA = "deb10be215421e9081c760c9d57a8b632ef0a5647de0ab289088d74526ca3ab6"
FILES = {"source", "toolchain", "transport", "isolation", "winflex", "reviewed_workflow"}


def contracts(reviewer_path, directory):
    raw = w.local_read(reviewer_path.absolute())
    need(w.sha(raw) == REVIEWER_SHA, "UNCHANGED_662_REQUIRED")
    batch = types.ModuleType("batch")
    exec(compile(raw, "review-dependency-bridge-batch.py", "exec"), batch.__dict__)
    directory = directory.absolute()
    bridge = batch.contract(directory)
    builder = batch.corrected_producer_module(
        batch.read(directory / batch.CORRECTED_PRODUCER_NAME, batch.MAX_JSON))
    build = builder.load_contract(directory)
    producers, _ = batch.connected_inventory(bridge, builder, build)
    return batch, builder, bridge, build, producers


def operation(frame, plan, producers, consumers):
    slot, mode = frame["slot_key"], frame["mode"]
    row = next(r for r in plan["actions"] if r["slot_key"] == slot)
    if mode == "BUILD_COMPARE":
        need(slot in producers, "BRIDGE_PRODUCER_REQUIRED")
        scope = row["planned_scope"]
    else:
        need(slot in consumers, "BRIDGE_CONSUMER_REQUIRED")
        followup = row["kind"] == "BUILD_COMPARE"
        need(mode == ("BOUNDED_RUNTIME_WITNESS" if followup else "BRIDGE_WITNESS"),
             "EXACT_BRIDGE_MODE")
        scope = row["planned_runtime_scope"] if followup else row["planned_scope"]
        need(isinstance(frame["actual_final_package"], dict), "OWN_PRODUCER_REQUIRED")
    need(frame["scope"] == scope, "EXACT_BRIDGE_SCOPE")
    return row


def local_context(frame, plan):
    pre, wf = frame["live_preflight_record"], frame["workflow"]
    prior = pre["branch_prior_runs"]
    need(type(prior) is int and prior == 0, "BRANCH_PRIOR_RUNS_MUST_BE_ZERO")
    need(frame["sdk"]["source"] == "AUTHORIZED_PRIVATE_LOCAL_ORIGINAL"
         and "planned_source_descriptor_sha256" not in frame
         and frame["host"].get("input_transport_mode") != "PRIVATE_WORKFLOW_DISPATCH_EVENT",
         "LOCAL_ORIGINALS_ONLY")
    need(frame["schema"] == "pgextwin.final-candidate-private-frame/v1"
         and frame["host"]["windows_x64"] is True and w.hex40(frame["candidate_source_head"])
         and w.hex64(frame["effective_recipe_sha256"]) and w.hex64(frame["actual_notice_input_roster_sha256"]),
         "ORIGINAL_PRIVATE_WORKSHEET_REQUIRED")
    need(wf["path"] == plan["workflowContract"]["workflowPath"]
         and wf["ref"] == "refs/heads/rehearsal/" + frame["scope"]
         and pre["branch_ref"] == wf["ref"] and pre["branch_head"] == wf["head"]
         and wf["repository_visibility"] == "private" and wf["guards_independently_reviewed"] is True
         and pre["draft_not_merged"] is True and pre["guard_expected"] is True
         and pre["attempt"] == 1 and all(pre[k] == 0 for k in
             ("active_or_queued_runs", "secrets", "variables", "environments"))
         and set(wf["verified_dispatch_input_names"]) == set(plan["workflowContract"]["requiredInputs"]),
         "LOCAL_WORKFLOW_PREFLIGHT_REQUIRED")
    need(type(pre["observed_epoch"]) is int and -60 <= int(time.time()) - pre["observed_epoch"] <= 900,
         "FRESH_OBSERVATION_REQUIRED")


def bind(target, fields):
    for key, value in fields.items():
        need(key not in target or target[key] == value, "CONFLICTING_OR_NULL_RECEIPT_POINTER")
        target[key] = value


def bind_receipts(frame, plan, files, sdk):
    # Preserve opaque source/toolchain/transport formats. #622 and #662
    # compare their exact raw bytes. Never turn a planned source into an input.
    need(set(files) == FILES, "EXACT_RECEIPT_FILES")
    try:
        source = w.parse(files["source"])
    except (json.JSONDecodeError, UnicodeError):
        source = None
    if isinstance(source, dict):
        need(source.get("actualGitCheckoutVerified") is not False, "PLANNED_SOURCE_ONLY")
        if "actualCommit" in source:
            need(source["actualCommit"] == frame["extension_upstream_commit"], "SOURCE_COMMIT_MISMATCH")
    bind(frame, {"actual_source_archive_or_checkout_receipt_sha256": w.sha(files["source"]),
                 "actual_toolchain_receipt_sha256": w.sha(files["toolchain"])})
    bind(frame["host"], {"private_transport_receipt_sha256": w.sha(files["transport"]),
                         "approved_isolation_preflight_sha256": w.sha(files["isolation"]),
                         **prep.winflex_fields(plan, files["winflex"])})
    bind(frame["sdk"], {"actual_intake_receipt_sha256": w.sha(sdk)})
    workflow = files["reviewed_workflow"]
    bind(frame["workflow"], {"reviewed_workflow_raw_sha256": w.sha(workflow),
                             "reviewed_workflow_git_blob": w.blob(workflow)})


def prepare(args):
    batch, builder, bridge, build, producers = contracts(args.reviewer_662, args.reviewed_inputs)
    plan = build[3]
    need(not args.out.resolve().is_relative_to(ROOT), "PRIVATE_OUTPUT_OUTSIDE_STAGING")

    def read(path):
        return batch.read(Path(path), batch.MAX_JSON)

    frame = batch.parse(read(args.worksheet.absolute()))
    local_context(frame, plan)
    row = operation(frame, plan, producers, bridge[5])
    need(frame["extension_upstream_commit"] == row["candidate_source"]["upstreamCommit"],
         "WRONG_SOURCE_COMMIT")
    original = batch.parse(read(args.originals.absolute()))
    need(original["slot_key"] == frame["slot_key"] and original["mode"] == frame["mode"]
         and original["head"] == frame["workflow"]["head"], "WRONG_ORIGINALS_SCOPE")
    paths = original["receiptFiles"]
    need(set(paths) == FILES, "EXACT_RECEIPT_FILES")
    files = {k: read(paths[k]) for k in FILES}
    # Use the independent intake digests. Never accept an unbound substitute
    # simply because a file with a suitable name exists.
    need({k: w.sha(v) for k, v in files.items()} == original["receiptSha256"],
         "RECEIPT_ORIGINALS_MISMATCH")
    builder.reject_static_pgport_isolation(files["isolation"])
    sdk = read(original["sdkReceipt"])
    bind_receipts(frame, plan, files, sdk)
    builder.sdk_binding(sdk, frame, row, build[6])
    major = str(row["pg_major"])
    check = batch.sdk_receipt(bridge, major, original["sdkReceipt"])
    need(check["receiptSha256"] == w.sha(sdk), "SDK_RECEIPT_CHANGED")
    batch.local(Path(original["sdkArchive"]))
    build[2].verify_sdk(Path(original["sdkArchive"]), bridge[6][major])
    if frame["mode"] != "BUILD_COMPARE":
        batch.strict_runtime_frame_numbers(frame, row, plan)
    local_context(frame, plan)
    data = prep.q.canonical(frame) + b"\n"
    with os.fdopen(os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
        f.write(data)
    return {"slot": frame["slot_key"], "frameSha256": w.sha(data),
            "status": "AWAIT_INDEPENDENT_APPROVAL_AND_592", "formalBindingCount": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("reviewer-662", "reviewed-inputs", "worksheet", "originals", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args)))
    except (OSError, ValueError, TypeError, KeyError, StopIteration, AttributeError, zipfile.BadZipFile) as exc:
        # No private paths or raw data on stdout.
        code = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else "LOCAL_ORIGINALS_REQUIRED"
        print(json.dumps({"status": "HOLD", "reason": code, "formalBindingCount": 0}))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
