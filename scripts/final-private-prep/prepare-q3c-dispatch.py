#!/usr/bin/env python3
"""Muse local Q3C (PG15-19) control-lock, frame, and dispatch-input preparation.
No network, no approval creation, no workflow dispatch, no new gates.
"""
import argparse, base64, importlib.util, json, os, pathlib, re, subprocess, time, types

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def module(n):
    s = importlib.util.spec_from_file_location(n, BASE / (n + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


q = module("q3c-same-run-intake")
w = module("single-slot-final")
h = module("host-intake-9")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def read(p):
    return p.read_bytes()


def put(path, raw):
    with path.open("xb") as f:
        f.write(raw)
    try:
        path.chmod(0o600)
    except OSError:
        pass


def current_head(expected):
    p = subprocess.run(["git", "--no-replace-objects", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, check=True)
    need(p.stdout.decode().strip() == expected and re.fullmatch("[0-9a-f]{40}", expected) is not None, "ACTUAL_NEW_PRIVATE_CANDIDATE_HEAD")
    return expected


def slot_slug(slot_key):
    return slot_key.replace("|", "-")


def resolve_row(slot_key):
    plan = w.fixed_plan()
    _, _, _, host_specs = h.contract()
    row = q.slot_row(plan, host_specs, slot_key)
    return plan, row


def make_lock(a):
    head = current_head(a.expected_commit)
    lock_obj = q.build_control_lock(ROOT, head, a.modification_date)
    raw = q.canonical(lock_obj) + b"\n"
    q.verify_control_lock(ROOT, raw, head)
    put(a.out, raw)
    print(json.dumps({
        "schema": lock_obj["schema"],
        "candidateSourceHead": head,
        "modificationDate": a.modification_date,
        "controlFileCount": len(lock_obj["buildFilesSHA256"]),
        "q3cControlLockSha256": q.sha(raw),
        "q3cControlLockBytes": len(raw),
        "genuineApprovalCreated": False,
    }, sort_keys=True))


def _make_one_frame(head, slot_key, lock_raw, live_path, sdk_path, iso_path, out_dir):
    plan, row = resolve_row(slot_key)
    q.verify_control_lock(ROOT, lock_raw, head)
    live = q.parse(read(live_path))
    need(
        live["repository"] == "pgextwin/private-prep"
        and live["repository_visibility"] == "private"
        and type(live["repository_id"]) is int
        and live["windows_x64"] is True
        and live["guards_independently_reviewed"] is True,
        "MUSE_ACTUAL_PRIVATE_LIVE_PREFLIGHT",
    )
    pre = live["live_preflight_record"]
    need(
        pre["branch_head"] == head
        and pre["branch_ref"] == "refs/heads/candidate/final-296-v1"
        and type(pre["branch_prior_runs"]) is int
        and pre["branch_prior_runs"] >= 0
        and type(pre["same_head_workflow_slot_prior_runs"]) is int
        and pre["same_head_workflow_slot_prior_runs"] == 0
        and pre["same_head_workflow_slot"] == {"head": head, "workflow": ".github/workflows/single-slot-final.yml", "slot": slot_key}
        and all(type(pre[k]) is int and pre[k] == 0 for k in ("active_or_queued_runs", "secrets", "variables", "environments"))
        and pre["candidate_not_merged_to_main"] is True
        and pre["attempt"] == 1
        and pre["guard_expected"] is True
        and type(pre["observed_epoch"]) is int
        and -60 <= int(time.time()) - pre["observed_epoch"] <= 900,
        "MUSE_CURRENT_SCOPE_PREFLIGHT_REQUIRED",
    )
    src_obj = q.make_source_reference(ROOT)
    src_raw = q.canonical(src_obj) + b"\n"
    q.source_reference(ROOT, src_obj)
    notice_obj = q.make_notice_reference(ROOT, slot_key, head)
    notice_raw = q.canonical(notice_obj) + b"\n"
    q.notice_reference(ROOT, src_obj, notice_obj, slot_key, head)
    sdk_raw = read(sdk_path)
    iso_raw = read(iso_path)
    q.prior_host_receipt(q.parse(sdk_raw), f"sdk:{row['pg_major']}")
    q.observed_isolation(q.parse(iso_raw))

    recipes = q.parse((ROOT / "metadata/final-private-prep/effective-recipes.json").read_bytes())
    r = next(x for x in recipes["slots"] if x["slot_key"] == slot_key)
    need(r["manifest_sha256"] == q.sha((ROOT / "build" / r["recipe_path"]).read_bytes()) and r["upstream_commit"] == q.COMMIT, "CURRENT_RECIPE_SOURCE_IDENTITY")

    wf_path = ROOT / ".github/workflows/single-slot-final.yml"
    wf_raw = wf_path.read_bytes()
    e = row["sdk_expected"]
    lock_sha = q.sha(lock_raw)
    frame = {
        "schema": "pgextwin.final-candidate-private-frame/v1",
        "slot_key": slot_key,
        "scope": row["planned_scope"],
        "mode": "BUILD_COMPARE",
        "source_intake_mode": q.MODE,
        "candidate_source_head": head,
        "effective_recipe_sha256": r["effective_recipe_sha256"],
        "extension_upstream_commit": q.COMMIT,
        "q3c_control_lock_sha256": lock_sha,
        "sdk": {
            "sha256": e["sha256"],
            "bytes": e["bytes"],
            "entry_count": e["entryCount"],
            "actual_intake_receipt_sha256": q.sha(sdk_raw),
            "source": "PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET",
        },
        "actual_source_archive_or_checkout_receipt_sha256": q.sha(src_raw),
        "actual_toolchain_receipt_sha256": None,
        "toolchain_observation": "MEASURE_ACTUAL_SELECTED_MSVC_IN_RUN",
        "actual_notice_input_roster_sha256": q.sha(notice_raw),
        "host": {
            "windows_x64": live["windows_x64"],
            "private_transport_receipt_sha256": None,
            "input_transport_mode": "PRIVATE_WORKFLOW_DISPATCH_EVENT",
            "approved_isolation_preflight_sha256": q.sha(iso_raw),
            "winflex_required": False,
            "q3c_corresponding_source_wired": True,
        },
        "workflow": {
            "repository_visibility": live["repository_visibility"],
            "repository_id": live["repository_id"],
            "repository": live["repository"],
            "path": ".github/workflows/single-slot-final.yml",
            "ref": pre["branch_ref"],
            "head": head,
            "reviewed_workflow_git_blob": q.blob(wf_raw),
            "reviewed_workflow_raw_sha256": q.sha(wf_raw),
            "verified_dispatch_input_names": [
                "expected_commit",
                "slot",
                "mode",
                "sdk_preflight",
                "allow_pinned_get",
                "private_input_envelope",
            ],
            "one_slot_no_matrix": True,
            "guards_independently_reviewed": live["guards_independently_reviewed"],
            "private_output_only": True,
            "no_formal_finalize_sign_release": True,
        },
        "provider_inputs": [],
        "live_preflight_record": pre,
    }
    w.recipe_row(row, frame)
    out_dir.mkdir(exist_ok=False)
    (out_dir / "receipts").mkdir()
    put(out_dir / "q3c-control-lock.json", lock_raw)
    put(out_dir / "receipts/source.json", src_raw)
    put(out_dir / "receipts/notice.json", notice_raw)
    put(out_dir / "receipts/sdk.json", sdk_raw)
    put(out_dir / "receipts/isolation.json", iso_raw)
    frame_raw = q.canonical(frame) + b"\n"
    put(out_dir / "private-frame.json", frame_raw)
    return {
        "slot": slot_key,
        "scope": row["planned_scope"],
        "privateFrameSha256": q.sha(frame_raw),
        "q3cControlLockSha256": lock_sha,
        "actualPrivateHead": head,
        "effectiveRecipeSha256": r["effective_recipe_sha256"],
        "sdkUrl": q.SDK_ORIGINS[row["pg_major"]],
        "sdkSha256": e["sha256"],
        "previousBranchRuns": pre["branch_prior_runs"],
        "sameHeadWorkflowSlotPriorRuns": 0,
        "genuineApprovalCreated": False,
    }


def make_frame(a):
    head = current_head(a.expected_commit)
    lock_raw = read(a.control_lock)
    if a.all_slots:
        need(a.live_preflight_dir and a.sdk_receipts_dir, "BATCH_PREFLIGHT_AND_SDK_DIRS_REQUIRED")
        a.out.mkdir(exist_ok=False)
        results = []
        for major in q.MAJORS:
            slot_key = f"q3c|{major}"
            slug = slot_slug(slot_key)
            results.append(_make_one_frame(
                head,
                slot_key,
                lock_raw,
                a.live_preflight_dir / f"{slug}.json",
                a.sdk_receipts_dir / f"sdk-{major}.json",
                a.isolation_receipt,
                a.out / slug,
            ))
        print(json.dumps({"actualPrivateHead": head, "slots": results, "genuineApprovalCreated": False}, sort_keys=True))
    else:
        need(a.slot in q.SLOTS and a.live_preflight and a.sdk_receipt, "SINGLE_SLOT_ARGS_REQUIRED")
        res = _make_one_frame(head, a.slot, lock_raw, a.live_preflight, a.sdk_receipt, a.isolation_receipt, a.out)
        print(json.dumps(res, sort_keys=True))


def _pack_one(head, slot_key, inputs_dir, approval_path, output_path):
    plan, row = resolve_row(slot_key)
    fr = read(inputs_dir / "private-frame.json")
    ar = read(approval_path)
    m = q.parse(fr)
    aobj = q.parse(ar)
    need(m["candidate_source_head"] == head and aobj["workflow_head"] == head, "ACTUAL_CANDIDATE_HEAD")
    v = w.validate_single_slot_frame(plan, row, "BUILD_COMPARE", m, q.sha(fr), aobj, q.sha(ar))
    capsule = v["input_values"]["sdk_preflight"]
    put(inputs_dir / "approval.json", ar)
    c = {"repo": m["workflow"]["repository"], "id": m["workflow"]["repository_id"], "ref": m["workflow"]["ref"], "head": head}
    w.frame_inputs(c, row, "BUILD_COMPARE", plan, types.SimpleNamespace(allow_pinned_get="true", sdk_preflight=capsule), inputs_dir.resolve(strict=True))
    w.recipe_row(row, m)
    files = {n: base64.b64encode(read(inputs_dir / n)).decode("ascii") for n in sorted(q.FIELDS)}
    envelope = q.canonical(files).decode("ascii")
    q.read_files(envelope)
    inputs = {
        "expected_commit": head,
        "slot": slot_key,
        "mode": "build_compare",
        "allow_pinned_get": True,
        "sdk_preflight": capsule,
        "private_input_envelope": envelope,
    }
    payload = q.canonical(inputs) + b"\n"
    need(len(payload) <= 65535, "GITHUB_WORKFLOW_INPUT_PAYLOAD_LIMIT")
    put(output_path, payload)
    return {
        "slot": slot_key,
        "mode": "build_compare",
        "scope": row["planned_scope"],
        "expected_commit": head,
        "allow_pinned_get": True,
        "sdk_preflight": capsule,
        "actualApprovalSha256": q.sha(ar),
        "privateEnvelopeCharacters": len(envelope),
        "privateDispatchInputBytes": len(payload),
        "dispatchPerformed": False,
    }


def pack(a):
    head = current_head(a.expected_commit)
    if a.all_slots:
        need(a.inputs_dir and a.approvals_dir and a.output_dir, "BATCH_PACK_DIRS_REQUIRED")
        a.output_dir.mkdir(exist_ok=False)
        results = []
        for major in q.MAJORS:
            slot_key = f"q3c|{major}"
            slug = slot_slug(slot_key)
            results.append(_pack_one(
                head,
                slot_key,
                a.inputs_dir / slug,
                a.approvals_dir / f"{slug}.approval.json",
                a.output_dir / f"{slug}.dispatch.json",
            ))
        print(json.dumps({"actualPrivateHead": head, "slots": results, "dispatchPerformed": False}, sort_keys=True))
    else:
        need(a.slot in q.SLOTS and a.inputs and a.approval and a.output, "SINGLE_PACK_ARGS_REQUIRED")
        res = _pack_one(head, a.slot, a.inputs, a.approval, a.output)
        print(json.dumps(res, sort_keys=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="op", required=True)

    s_lock = sub.add_parser("lock")
    s_lock.add_argument("--expected-commit", required=True)
    s_lock.add_argument("--modification-date", required=True)
    s_lock.add_argument("--out", type=pathlib.Path, required=True)
    s_lock.set_defaults(fn=make_lock)

    s_frame = sub.add_parser("frame")
    s_frame.add_argument("--expected-commit", required=True)
    s_frame.add_argument("--control-lock", type=pathlib.Path, required=True)
    s_frame.add_argument("--isolation-receipt", type=pathlib.Path, required=True)
    s_frame.add_argument("--out", type=pathlib.Path, required=True)
    s_frame.add_argument("--slot")
    s_frame.add_argument("--live-preflight", type=pathlib.Path)
    s_frame.add_argument("--sdk-receipt", type=pathlib.Path)
    s_frame.add_argument("--all-slots", action="store_true")
    s_frame.add_argument("--live-preflight-dir", type=pathlib.Path)
    s_frame.add_argument("--sdk-receipts-dir", type=pathlib.Path)
    s_frame.set_defaults(fn=make_frame)

    s_pack = sub.add_parser("pack")
    s_pack.add_argument("--expected-commit", required=True)
    s_pack.add_argument("--slot")
    s_pack.add_argument("--inputs", type=pathlib.Path)
    s_pack.add_argument("--approval", type=pathlib.Path)
    s_pack.add_argument("--output", type=pathlib.Path)
    s_pack.add_argument("--all-slots", action="store_true")
    s_pack.add_argument("--inputs-dir", type=pathlib.Path)
    s_pack.add_argument("--approvals-dir", type=pathlib.Path)
    s_pack.add_argument("--output-dir", type=pathlib.Path)
    s_pack.set_defaults(fn=pack)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
