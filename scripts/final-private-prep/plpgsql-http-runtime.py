#!/usr/bin/env python3
"""Bounded isolated runtime witness CLI for plpgsql_check|15..19 (5 slots) and http|15,17,18,19 (4 slots).

Follows the exact single-slot-final.py / record16-runtime.py contract:
- frame: builds approval-bound private-frame.json from verified producer descriptor + receipts
- validate: verifies private-frame.json, approval.json, receipts, and live workflow bytes
- pack: packages single-slot-final.yml dispatch payload (no dispatch performed)
- run: executes inside GitHub Actions private-prep runner via record16-runtime/run.ps1
"""
import argparse
import base64
import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import time

BASE = pathlib.Path(__file__).resolve().parent


def mod(n):
    p = BASE / (n + ".py")
    s = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


r = mod("record16-runtime")
t = mod("plpgsql-http-runtime-inputs")
q = r.q
b = r.b
w = r.w
prep = r.prep
ROOT = r.ROOT
META = r.META

MODE = "BOUNDED_RUNTIME_WITNESS"
PASS_BY_EXT = {
    "plpgsql_check": "PASS_PLPGSQL_CHECK_LINT_AND_OWNED_DLL_WITNESS",
    "http": "PASS_HTTP_LOOPBACK_9REQ_11API_AND_OWNED_DLL_WITNESS",
}
RECEIPTS = ("sdk", "isolation", "notice", "producer-output", "producer-frame", "producer-approval")
FIELDS = {"private-frame.json", "approval.json"} | {"receipts/" + n + ".json" for n in RECEIPTS}
need = r.need
raw = r.raw
put = r.put
packet = r.packet


def contract(slot):
    return t.contract(ROOT, slot)


def row(slot):
    p = w.fixed_plan()
    host_mod = mod("host-intake-9")
    _, _, _, host_specs = host_mod.contract()
    rr = t.slot_row(p, host_specs, slot)
    c = contract(slot)
    need(rr["planned_runtime_scope"] == c["scope"], "EXACT_PLPGSQL_HTTP_RUNTIME_SCOPE")
    return p, rr


def receipt_check(rr, slot):
    c = contract(slot)
    need(set(rr) == set(RECEIPTS), "EXACT_PLPGSQL_HTTP_RUNTIME_RECEIPTS")
    d = q.parse(rr["producer-output"])
    t.verify_descriptor(ROOT, slot, d, rr["producer-frame"], rr["producer-approval"])
    need(
        rr["producer-output"] == packet(d) and q.sha(rr["notice"]) == d["notice_input_roster_sha256"],
        "ACTUAL_BUILD_NOTICE_RECEIPTS",
    )
    sdk = q.prior_host_receipt(q.parse(rr["sdk"]), "sdk:" + str(c["major"]))
    o = sdk["actual"]
    need(
        o["archive"] == {"bytes": c["sdk"]["bytes"], "sha256": c["sdk"]["sha256"]}
        and o["entryCount"] == c["sdk"]["entryCount"],
        "ACTUAL_PRIOR_WHOLE_SDK_RECEIPT",
    )
    q.observed_isolation(q.parse(rr["isolation"]))
    return d, sdk


def frame(a):
    slot = a.slot
    c = contract(slot)
    head = prep.current_head(a.expected_commit)
    p, rr = row(slot)
    live = q.parse(raw(a.live_preflight))
    pre = live["live_preflight_record"]
    need(
        live["repository"] == t.REPO
        and live["repository_visibility"] == "private"
        and live["windows_x64"] is True
        and live["guards_independently_reviewed"] is True
        and type(live["repository_id"]) is int
        and pre["branch_head"] == head
        and pre["branch_ref"] == t.REF
        and all(type(pre[k]) is int and pre[k] == 0 for k in ("active_or_queued_runs", "secrets", "variables", "environments", "same_head_workflow_slot_prior_runs"))
        and type(pre["branch_prior_runs"]) is int
        and pre["branch_prior_runs"] >= 0
        and pre["same_head_workflow_slot"] == {"head": head, "workflow": ".github/workflows/single-slot-final.yml", "slot": slot}
        and pre["attempt"] == 1
        and pre["candidate_not_merged_to_main"] is True
        and pre["guard_expected"] is True
        and type(pre["observed_epoch"]) is int
        and -60 <= int(time.time()) - pre["observed_epoch"] <= 900,
        "MUSE_CURRENT_RUNTIME_PREFLIGHT",
    )
    recs = {n: raw(getattr(a, n.replace("-", "_"))) for n in RECEIPTS}
    d, sdk = receipt_check(recs, slot)
    rec = next(x for x in q.parse(raw(META / "effective-recipes.json"))["slots"] if x["slot_key"] == slot)
    need(rec["upstream_commit"] == c["sourceCommit"], "CURRENT_RUNTIME_RECIPE_COMMIT")
    wr = raw(ROOT / ".github/workflows/single-slot-final.yml")
    m = {
        "schema": "pgextwin.final-candidate-private-frame/v1",
        "slot_key": slot,
        "scope": c["scope"],
        "mode": MODE,
        "source_intake_mode": c["intake"],
        "candidate_source_head": head,
        "effective_recipe_sha256": rec["effective_recipe_sha256"],
        "extension_upstream_commit": rec["upstream_commit"],
        "sdk": {
            "sha256": c["sdk"]["sha256"],
            "bytes": c["sdk"]["bytes"],
            "entry_count": c["sdk"]["entryCount"],
            "actual_intake_receipt_sha256": q.sha(recs["sdk"]),
            "source": "PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET",
        },
        "actual_source_archive_or_checkout_receipt_sha256": q.sha(recs["producer-output"]),
        "actual_toolchain_receipt_sha256": None,
        "toolchain_observation": "NO_COMPILER_RUNTIME_WITNESS",
        "actual_notice_input_roster_sha256": q.sha(recs["notice"]),
        "host": {
            "windows_x64": True,
            "private_transport_receipt_sha256": None,
            "input_transport_mode": "PRIVATE_WORKFLOW_DISPATCH_EVENT",
            "approved_isolation_preflight_sha256": q.sha(recs["isolation"]),
        },
        "workflow": {
            "repository_visibility": "private",
            "repository_id": live["repository_id"],
            "repository": live["repository"],
            "path": ".github/workflows/single-slot-final.yml",
            "ref": pre["branch_ref"],
            "head": head,
            "reviewed_workflow_git_blob": q.blob(wr),
            "reviewed_workflow_raw_sha256": q.sha(wr),
            "verified_dispatch_input_names": ["expected_commit", "slot", "mode", "sdk_preflight", "allow_pinned_get", "private_input_envelope"],
            "one_slot_no_matrix": True,
            "guards_independently_reviewed": True,
            "private_output_only": True,
            "no_formal_finalize_sign_release": True,
        },
        "provider_inputs": [],
        "actual_final_package": d,
        "actual_package_output_descriptor_sha256": q.sha(recs["producer-output"]),
        "live_preflight_record": pre,
    }
    w.recipe_row(rr, m)
    a.out.mkdir(exist_ok=False)
    (a.out / "receipts").mkdir()
    for n, v in recs.items():
        put(a.out / "receipts" / (n + ".json"), v)
    fr = packet(m)
    put(a.out / "private-frame.json", fr)
    print(json.dumps({"privateFrameSha256": q.sha(fr), "slot": slot, "scope": c["scope"], "head": head, "requiredArtifactGrant": t.grant(d), "genuineApprovalCreated": False}))


def validate(c, fr, ar, rr, capsule, slot=None):
    m = q.parse(fr)
    a = q.parse(ar)
    slot = m["slot_key"] if slot is None else slot
    p, rr0 = row(slot)
    need(m["slot_key"] == slot, "EXACT_PLPGSQL_HTTP_RUNTIME_SLOT")
    d, sdk = receipt_check(rr, slot)
    w.exact_numeric_frame(m, a, rr0, c)
    need(
        m["workflow"]["repository"] == c["repo"]
        and m["workflow"]["repository_id"] == c["id"]
        and m["workflow"]["ref"] == c["ref"]
        and m["workflow"]["head"] == m["candidate_source_head"] == c["head"],
        "RUNTIME_CANDIDATE_CONTEXT",
    )
    wr = raw(ROOT / ".github/workflows/single-slot-final.yml")
    need(
        m["workflow"]["reviewed_workflow_git_blob"] == q.blob(wr)
        and m["workflow"]["reviewed_workflow_raw_sha256"] == q.sha(wr),
        "RUNTIME_ACTUAL_WORKFLOW_BYTES",
    )
    need(
        m["provider_inputs"] == []
        and m["actual_final_package"] == d
        and m["actual_package_output_descriptor_sha256"] == q.sha(rr["producer-output"])
        and m["actual_notice_input_roster_sha256"] == q.sha(rr["notice"])
        and m["host"]["approved_isolation_preflight_sha256"] == q.sha(rr["isolation"])
        and m["sdk"]["actual_intake_receipt_sha256"] == q.sha(rr["sdk"])
        and t.approved(ROOT, slot, a, d),
        "PLPGSQL_HTTP_ACTUAL_BOUND_RECEIPTS_AND_APPROVAL",
    )
    v = w.validate_single_slot_frame(p, rr0, MODE, m, q.sha(fr), a, q.sha(ar))
    if capsule is not None:
        need(v["input_values"]["sdk_preflight"] == capsule, "EXACT_RUNTIME_APPROVAL_CAPSULE")
    w.recipe_row(rr0, m)
    return m, a, v, sdk, d


def envelope(files):
    need(set(files) == FIELDS, "EXACT_PLPGSQL_HTTP_RUNTIME_FILES")
    e = q.canonical({n: base64.b64encode(v).decode("ascii") for n, v in sorted(files.items())}).decode("ascii")
    need(len(e) <= 48000, "RUNTIME_EVENT_LIMIT")
    return e


def decode(e):
    need(type(e) is str and e.isascii() and 0 < len(e) <= 48000, "RUNTIME_EVENT_LIMIT")
    d = q.parse(e)
    need(set(d) == FIELDS, "EXACT_PLPGSQL_HTTP_RUNTIME_FILES")
    out = {}
    for n, v in d.items():
        need(type(v) is str and v.isascii(), "RUNTIME_EVENT_ENCODING")
        x = base64.b64decode(v, validate=True)
        need(0 < len(x) <= 36000 and base64.b64encode(x).decode() == v and type(q.parse(x)) is dict, "RUNTIME_EVENT_BYTES")
        out[n] = x
    return out


def pack(a):
    head = prep.current_head(a.expected_commit)
    fr = raw(a.inputs / "private-frame.json")
    ar = raw(a.approval)
    m = q.parse(fr)
    slot = m["slot_key"]
    rr = {n: raw(a.inputs / "receipts" / (n + ".json")) for n in RECEIPTS}
    c = {"repo": m["workflow"]["repository"], "id": m["workflow"]["repository_id"], "ref": m["workflow"]["ref"], "head": head}
    _, _, v, *_ = validate(c, fr, ar, rr, None, slot)
    payload = packet(
        {
            "expected_commit": head,
            "slot": slot,
            "mode": "runtime_witness",
            "sdk_preflight": v["input_values"]["sdk_preflight"],
            "allow_pinned_get": True,
            "private_input_envelope": envelope({"private-frame.json": fr, "approval.json": ar, **{"receipts/" + n + ".json": x for n, x in rr.items()}}),
        }
    )
    need(len(payload) <= 65535, "GITHUB_WORKFLOW_INPUT_PAYLOAD_LIMIT")
    put(a.output, payload)
    print(json.dumps({"slot": slot, "head": head, "scope": contract(slot)["scope"], "actualApprovalSha256": q.sha(ar), "dispatchPerformed": False}))


def pin(slot, port, installed, m, d):
    c = contract(slot)
    return {
        "extension": c["extension"],
        "pgMajor": c["major"],
        "pgVersion": c["pgVersion"],
        "serverVersionNum": c["serverVersionNum"],
        "pgPort": port,
        "dllName": c["dllName"],
        "expectedDllSha256": c["dllSha256"],
        "sdk": {"sha256": c["sdk"]["sha256"]},
        "install": sorted(installed),
        "innerMembers": r.member_dict(installed),
        "upstream": {"commit": c["sourceCommit"]},
        "actualEffectiveRecipeSha256": m["effective_recipe_sha256"],
        "producerEffectiveRecipeSha256": d["producer_effective_recipe_sha256"],
    }


def run(a):
    slot = a.slot
    need(a.mode == "runtime_witness" and slot in t.SLOTS, "EXACT_PLPGSQL_HTTP_RUNTIME_MODE")
    c = contract(slot)
    ctx = mod("private-context").context(a.expected_commit)
    ev = q.parse(raw(pathlib.Path(os.environ["GITHUB_EVENT_PATH"])))
    files = decode(ev["inputs"]["private_input_envelope"])
    fr = files["private-frame.json"]
    ar = files["approval.json"]
    rr = {n: files["receipts/" + n + ".json"] for n in RECEIPTS}
    m, approval, _, _, d = validate(ctx, fr, ar, rr, a.sdk_preflight, slot)
    work = ctx["temp"] / ("pgextwin-plpgsql-http-runtime-" + ctx["run"])
    work.mkdir(exist_ok=False)
    token = os.environ.pop("PGEXTWIN_PROVIDER_READ_TOKEN", "")
    inner, acq = t.acquire(ROOT, slot, work, d, rr["producer-frame"], rr["producer-approval"], approval, token)
    stage = mod("pgport-sdk-stage").download_and_stage(work, c["major"], a.allow_pinned_get == "true")
    pg_root = pathlib.Path(stage["ownedSdkRoot"])
    installed = t.install(ROOT, pg_root, slot, inner, d)
    md = q.parse((ROOT / "build/metadata/postgresql.json").read_bytes())
    port = next(x["testPort"] for x in md["postgresql"] if x["major"] == c["major"])
    pin_path = work / "pin.json"
    res_path = work / "result.json"
    put(pin_path, packet(pin(slot, port, installed, m, d)))
    cmd = [
        "pwsh",
        "-NoProfile",
        "-NonInteractive",
        "-File",
        str(BASE / "record16-runtime/run.ps1"),
        "-OwnedSdkRoot",
        str(pg_root),
        "-PinPath",
        str(pin_path),
        "-StagePath",
        str(work / "stage.json"),
        "-ResultPath",
        str(res_path),
        "-Port",
        str(port),
        "-PgMajor",
        str(c["major"]),
        "-WitnessKind",
        c["extension"],
    ]
    cp = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    need(cp.returncode == 0 and res_path.is_file(), "RUNTIME_DRIVER_FAILED")
    res = q.parse(raw(res_path))
    need(res.get("status") == PASS_BY_EXT[c["extension"]] and res.get("loadedDllMatched") is True, "RUNTIME_WITNESS_NOT_PASSED")
    print(json.dumps({"status": res["status"], "slot": slot, "acquire": acq, "formalBindingCount": 0}))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pf = sub.add_parser("frame")
    pf.add_argument("--slot", choices=t.SLOTS, required=True)
    pf.add_argument("--expected-commit", required=True)
    pf.add_argument("--live-preflight", type=pathlib.Path, required=True)
    for n in RECEIPTS:
        pf.add_argument("--" + n, type=pathlib.Path, required=True)
    pf.add_argument("--out", type=pathlib.Path, required=True)

    pp = sub.add_parser("pack")
    pp.add_argument("--expected-commit", required=True)
    pp.add_argument("--inputs", type=pathlib.Path, required=True)
    pp.add_argument("--approval", type=pathlib.Path, required=True)
    pp.add_argument("--output", type=pathlib.Path, required=True)

    pr = sub.add_parser("run")
    pr.add_argument("--expected-commit", required=True)
    pr.add_argument("--allow-pinned-get", required=True)
    pr.add_argument("--slot", choices=t.SLOTS, required=True)
    pr.add_argument("--mode", required=True)
    pr.add_argument("--sdk-preflight", required=True)

    args = ap.parse_args()
    {"frame": frame, "pack": pack, "run": run}[args.cmd](args)


if __name__ == "__main__":
    main()
