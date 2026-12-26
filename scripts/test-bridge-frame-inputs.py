#!/usr/bin/env python3
"""Offline replay using only original private inputs indexed by #876.

Does not amend a historical frame or approval. The #662 numeric probe is a
partial field lookup. Its preflight must still fail with the observed counts.
"""
import argparse
import importlib
from pathlib import Path

local = importlib.import_module("prepare-local-bridge-frame")
prep = local.prep
sha = local.w.sha
INDEX = "fb7c2c2b48c4c0e6296d3e247704a1b4fd7bbe3b45641fff60940e376fcda074"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("reviewer-662", "reviewed-inputs", "index-876", "dispatch-root", "winflex-receipt"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    batch, builder, bridge, build, providers = local.contracts(args.reviewer_662, args.reviewed_inputs)
    plan = build[3]
    data = args.index_876.read_bytes()
    assert sha(data) == INDEX
    evidence = batch.parse(data)["runs"]
    historical = {sha(p.read_bytes()): p for p in args.dispatch_root.glob("*/inputs/private-frame.json")}
    raw = args.winflex_receipt.read_bytes()
    got = prep.winflex_fields(plan, raw)
    assert got["winflex_host_intake_receipt_sha256"] == sha(raw)
    for key, actual in (("archive", "archive"), ("exe", "member")):
        for field in ("sha256", "bytes"):
            assert got[f"winflex_{key}_{field}"] == batch.parse(raw)["actual"][actual][field]
    try:
        prep.winflex_fields(plan, raw.rstrip())
    except ValueError as exc:
        assert str(exc) == "ORIGINAL_HOST_WINFLEX_RECEIPT_REQUIRED"
    else:
        raise AssertionError("changed receipt accepted")

    observed = set()
    counts = []
    edges = 0
    for item in evidence.values():
        slot, mode = item["slot"], item["mode"]
        path = historical[item["frameSha256"]]
        fr = path.read_bytes()
        ar = (path.parents[1] / "approval.json").read_bytes()
        assert (sha(fr), sha(ar)) == (item["frameSha256"], item["approvalSha256"])
        frame, approval = batch.parse(fr), batch.parse(ar)
        assert frame["mode"] == mode and frame["slot_key"] == slot
        assert approval["candidate_input_manifest_sha256"] == sha(fr)
        original_source = (path.parent / "receipts/source.json").read_bytes()
        assert sha(original_source) == item["sourceInputSha256"]
        if mode == "BOUNDED_RUNTIME_WITNESS":
            assert frame["actual_source_archive_or_checkout_receipt_sha256"] == sha(original_source)
            assert batch.parse(original_source)["actualGitCheckoutVerified"] is True
        else:
            assert frame["actual_source_archive_or_checkout_receipt_sha256"] is None
            assert frame["planned_source_descriptor_sha256"] == sha(original_source)
            assert batch.parse(original_source)["actualGitCheckoutVerified"] is False
        assert frame["actual_toolchain_receipt_sha256"] is None
        assert frame["host"]["private_transport_receipt_sha256"] is None
        try:
            local.local_context(frame, plan)
        except ValueError as exc:
            assert str(exc) == "BRANCH_PRIOR_RUNS_MUST_BE_ZERO"
        else:
            raise AssertionError("used branch accepted")
        counts.append(frame["live_preflight_record"]["branch_prior_runs"])
        row = next(r for r in plan["actions"] if r["slot_key"] == slot)
        sdk = (path.parent / "receipts/sdk.json").read_bytes()
        assert builder.sdk_binding(sdk, frame, row, build[6]) == item["sdkReceiptSha256"]
        try:
            build[0].validate_future(plan, row, mode, frame, sha(fr), approval, sha(ar))
        except ValueError as exc:
            assert str(exc) == "actual same-major whole SDK verification"
        else:
            raise AssertionError("historical same-run ticket accepted by #592")
        if mode == "BUILD_COMPARE":
            assert slot in providers and prep.row_plan(slot)[1]["central_provider"]
        else:
            assert slot in bridge[5]
            # Only these numeric inputs are read before the prior-run hold.
            numbers = {"sdk": frame["sdk"], "host": got, "live_preflight_record": frame["live_preflight_record"]}
            try:
                batch.strict_runtime_frame_numbers(numbers, row, plan)
            except batch.Hold as exc:
                assert str(exc) == "STRICT_EXISTING_RUNTIME_PREFLIGHT_COUNTS"
            else:
                raise AssertionError("historical branch passed #662")
            edges += len(row["depends_on_provider_slots"]) + int(row["selected_SDK_edge"])
        assert sha(path.read_bytes()) == item["frameSha256"]
        observed.add((slot, mode))
    assert len(observed) == len(evidence) == 24 and edges == 28
    print(f"24 original frame/approval/SDK joins, 12 runtime numeric probes stopped at "
          f"real branch counts ({min(counts)}..{max(counts)} across all operations), "
          f"{edges} edges still held, no dispatch")


if __name__ == "__main__":
    main()
