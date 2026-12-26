"""Shared Muse packer and private Windows worker. No approval issuer or network client."""
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import time
import zlib

REPO = "pgextwin/private-prep"
ID = 1507035767
BRANCH = "candidate/final-296-v1"
REF = "refs/heads/" + BRANCH
WORKFLOW = ".github/workflows/batch-slot-final.yml"
INPUTS = ["expected_commit", "width", "packets"]
SINGLE = {"expected_commit", "slot", "mode", "allow_pinned_get", "sdk_preflight", "private_input_envelope"}
HERE = Path(__file__).resolve().parent


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def parse(raw):
    def unique(items):
        obj = dict(items)
        need(len(items) == len(obj), "duplicate field")
        return obj
    obj = json.loads(raw, object_pairs_hook=unique)
    dump(obj)  # also reject nonfinite values
    return obj


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def roster(slots):
    need(type(slots) is list and 1 <= len(slots) <= 5 and len(set(slots)) == len(slots),
         "wave width or duplicate slot")
    for slot in slots:
        need(re.fullmatch(r"[a-z][a-z0-9_]*\|1[5-9]", slot)
             and slot.split("|")[0] not in {"timeseries", "q3c", "pgfr_record", "pgfr_analyze"},
             "excluded slot")


def check_attempt(attempt):
    need(type(attempt) is int and attempt == 1, "attempt 1 only")


def eligible(plan, intake, slot):
    allowed = {r["slot_key"] for r in plan["otherSlots"]}
    allowed.update(r["slot_key"] for r in plan["actions"][:37]
                   if r["kind"] == "BUILD_COMPARE" and not r["depends_on_provider_slots"])
    need(slot in allowed, "outside independent builds")
    need(slot in intake.SAME_RUN_SLOTS and slot not in intake.RECORD_SLOTS,
         "HOLD missing reviewed independent same-run route")
    intake.route(slot)


def validate(files, head, slots, lane, now, limit):
    """The raw approval is never serialized again, stamped or refreshed."""
    roster(slots)
    slot = slots[lane]
    fr, ar = files["private-frame.json"], files["approval.json"]
    f, a = parse(fr), parse(ar)
    w, p = f["workflow"], f["live_preflight_record"]
    check_attempt(a["attempt"])
    check_attempt(p["attempt"])
    need(re.fullmatch("[0-9a-f]{40}", head) and w["head"] == f["candidate_source_head"] ==
         p["branch_head"] == a["workflow_head"] == head, "wrong commit")
    need(w["repository"] == REPO and w["repository_id"] == a["repository_id"] == ID and
         w["ref"] == p["branch_ref"] == a["workflow_ref"] == REF and w["path"] == WORKFLOW
         and w["one_slot_no_matrix"] is False and w["wave_limit"] == 5 and
         w["wave_slots"] == slots and w["verified_dispatch_input_names"] == INPUTS, "wave binding")
    need(f["slot_key"] == a["slot_key"] == slot and f["scope"] == a["scope"] and
         f["mode"] == a["mode"] == "BUILD_COMPARE" and f["provider_inputs"] == [],
         "wrong slot or dependent mode")
    need(a["schema"] == "pgextwin.final-candidate-private-approval/v1" and
         a["candidate_input_manifest_sha256"] == sha(fr) and
         all(a[k] is True for k in ("approved", "private_diagnostic_output_only", "no_formal_actions",
                                    "private_dispatch_inputs_only", "allow_pinned_get",
                                    "no_other_external_get_or_public_output")), "approval binding")
    # No provider reads are authorized for independent builds, in any spelling.
    need(not any(k.startswith("allow_") and "artifact" in k for k in a), "artifact grant")
    sdk = f["sdk"]["sha256"]
    need(a["sdk_sha256"] == sdk and re.fullmatch("[a-f0-9]{64}", sdk), "SDK identity")
    epoch = a["recorded_epoch"]
    for stamp in (epoch, p["observed_epoch"]):
        need(type(stamp) is int and 0 <= now - stamp <= limit, "expired or future approval/preflight")
    return f"v1:{f['scope']}:{head}:{epoch}:{sha(ar)}:{sdk}"


def packet(files, head, slots, lane, now):
    capsule = validate(files, head, slots, lane, now, 300)
    encoded = {k: base64.b64encode(v).decode() for k, v in files.items()}
    envelope = dump(encoded).decode()
    need(len(envelope) <= 48000, "envelope too large")
    return dict(slot=slots[lane], expected_commit=head, mode="build_compare", allow_pinned_get=True,
                sdk_preflight=capsule, private_input_envelope=envelope)


def encode(rows):
    roster([r["slot"] for r in rows])
    packed = [[r["slot"], base64.b64encode(zlib.compress(dump(r), 9)).decode()] for r in rows]
    inputs = dict(width=str(len(rows)), expected_commit=rows[0]["expected_commit"],
                  packets=dump(packed).decode())
    need(len(dump(inputs)) <= 65535, "reduce wave size and obtain new wave-bound approvals")
    return inputs


def select(inputs, lane, intake, now, limit=900):
    need(set(inputs) == set(INPUTS) and len(dump(inputs)) <= 65535, "wave inputs")
    entries = parse(inputs["packets"])
    slots = [k for k, _ in entries]
    roster(slots)
    need(inputs["width"] == str(len(slots)) and 0 <= lane < len(slots), "lane")
    data = base64.b64decode(entries[lane][1], validate=True)
    decoder = zlib.decompressobj()
    raw = decoder.decompress(data, 65536)
    need(decoder.eof and not decoder.unused_data and len(raw) < 65536, "packet size")
    row = parse(raw)
    slot = slots[lane]
    need(set(row) == SINGLE and row["mode"] == "build_compare" and row["allow_pinned_get"] is True
         and row["slot"] == slot and row["expected_commit"] == inputs["expected_commit"], "dispatch inputs")
    files = intake.read_files(row["private_input_envelope"], slot)
    need(row["sdk_preflight"] == validate(files, row["expected_commit"], slots, lane, now, limit),
         "capsule mismatch")
    return row, files


def run(lane):
    event = parse(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    inputs = event["inputs"]
    ctx = load(HERE / "private-context.py").context(inputs["expected_commit"])
    need(ctx["id"] == ID and os.environ["GITHUB_WORKFLOW_REF"] == f"{REPO}/{WORKFLOW}@{REF}",
         "workflow identity")
    driver = load(HERE / "wave-build.py")
    intake = load(HERE / "seq1-same-run-intake.py")
    row, files = select(inputs, lane, intake, int(time.time()))
    eligible(driver.fixed_plan(), intake, row["slot"])

    def extract_lane(q, dest, key):
        need(key == row["slot"], "lane mismatch")
        dest.mkdir()
        for name, raw in files.items():  # exact private roster enforced by read_files
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as out:
                out.write(raw)
        return {"mode": "PRIVATE_WORKFLOW_DISPATCH_EVENT", "rawOriginalsInEnvelope": False,
                "actual_envelope_sha256": sha(row["private_input_envelope"].encode()),
                "actual_receipt_bytes_by_file": {n: q.fact(v) for n, v in files.items()}}

    return driver.run_lane(["--expected-commit", ctx["head"], "--slot", row["slot"],
                            "--mode", "build_compare", "--allow-pinned-get", "true",
                            "--sdk-preflight", row["sdk_preflight"]], extract_lane)


if __name__ == "__main__":
    try:
        sys.exit(run(int(sys.argv[1])))
    except Exception:
        print("HOLD before private build. Recheck current preflight, ticket, route and queue age.")
        sys.exit(2)
