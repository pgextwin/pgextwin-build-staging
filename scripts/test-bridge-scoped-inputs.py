#!/usr/bin/env python3
"""Offline private fixture replay. Never submit or retain synthetic tickets or envelopes."""
import argparse
import contextlib
import importlib
import importlib.util
import io
import tempfile
import time
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

s = importlib.import_module("bridge-scoped-inputs")
q = s.prep.q
sha = q.sha
HEAD = "d" * 40
REPO_ID = 123456


def load(root, name):
    spec = importlib.util.spec_from_file_location(name, root/"scripts/final-private-prep"/name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reject(call):
    try:
        call()
    except (KeyError, ValueError, TypeError):
        return
    raise AssertionError("invalid fixture accepted")


def archives(t, tmp, pack, batch, builder, rollover):
    """Combined #853 plus two #926 uploads. All carriers and IDs here are synthetic."""
    h = importlib.import_module("bridge-original-handoff")
    slot = t["pins"]["slot"]
    fr = (pack.inputs/"private-frame.json").read_bytes()
    ar = pack.approval.read_bytes()
    issued = q.parse(ar)["recorded_epoch"]
    package = io.BytesIO()
    with zipfile.ZipFile(package, "w") as z:
        z.writestr("fixture", b"synthetic")
    inner = package.getvalue()
    pre = dict(guardObservedEpoch=issued, issuedEpoch=issued, approvalRecordSha256=sha(ar),
               sdkPreflight=q.parse(pack.output.read_bytes())["sdk_preflight"])
    stage = dict(candidateInputManifestSha256=sha(fr), packageSha256=sha(inner),
                 packageBytes=len(inner), preflight=pre)
    rb = q.canonical(dict(synthetic=True, slot=slot, repo=s.REPO, commit=HEAD, ref=s.REF,
                          run="999", attempt=1, stage=stage, formalBindingCount=0))
    paths, metadata = {}, []
    run = dict(id=999, repository_id=REPO_ID, head_repository_id=REPO_ID,
               head_sha=HEAD, head_branch=s.REF.removeprefix("refs/heads/"))
    for key, files in (("combined", {h.RB:rb, h.INNER:inner}), ("readback", {h.RB:rb}),
                       ("package", {h.INNER:inner})):
        path = paths[key] = tmp/("outer.zip" if key == "combined" else key+".zip")
        with zipfile.ZipFile(path, "w") as z:
            for name, data in files.items():
                z.writestr(name, data)
        tag = "" if key == "combined" else key+"-"
        metadata.append(dict(name="single-slot-final-"+tag+"999-a1", workflow_run=run,
                             id=100+len(metadata), size_in_bytes=path.stat().st_size,
                             digest="sha256:"+sha(path.read_bytes())))
    outer = paths["combined"].read_bytes()
    (tmp/"locator.json").write_bytes(q.canonical(dict(slot=slot, repository=s.REPO, ref=s.REF,
        run=999, artifactId=100, attempt=1, status="completed", conclusion="success", head=HEAD,
        outerBytes=len(outer), outerSha256=sha(outer), readbackSha256=sha(rb))))
    (tmp/"dispatch.json").write_bytes(pack.output.read_bytes())
    (tmp/"approval.sha256").write_text(sha(ar))
    layout = h.triplet(batch, builder, metadata, paths)
    assert h.join_producer(batch, layout, tmp, rollover)["formalBindingCount"] == 0
    (tmp/"approval.sha256").write_text("0"*64)
    reject(lambda: h.join_producer(batch, layout, tmp, rollover))
    reject(lambda: h.triplet(batch, builder, metadata, dict(paths, readback=paths["combined"])))
    with zipfile.ZipFile(paths["package"], "w") as z:
        z.writestr(h.INNER, inner+b"changed")
    altered = paths["package"].read_bytes()
    metadata[2].update(size_in_bytes=len(altered), digest="sha256:"+sha(altered))
    reject(lambda: h.triplet(batch, builder, metadata, paths))


def exercise(t, private, original, win, tmp, batch, builder, rollover):
    pins = t["pins"]
    slot, mode = pins["slot"], pins["mode"]
    build = mode == s.BUILD
    request = t["diagnostic"]
    program = load(private, pins["program"])
    live = request["live"]
    live.update(repository_id=REPO_ID, windows_x64=True, guards_independently_reviewed=True)
    pre = live["live_preflight_record"]
    pre.update(branch_head=HEAD, branch_prior_runs=25, active_or_queued_runs=0, secrets=0,
               variables=0, environments=0, attempt=1, observed_epoch=int(time.time()),
               candidate_not_merged_to_main=True, guard_expected=True, same_head_workflow_slot_prior_runs=0)
    pre["same_head_workflow_slot"]["head"] = HEAD
    if mode == s.RECORD:
        pre["same_head_workflow_slot_mode"]["head"] = HEAD
        pre["same_head_workflow_slot_mode_prior_runs"] = 0
    (tmp/"live").write_bytes(q.canonical(live))
    assert sha((original/"sdk.json").read_bytes()) == pins["sdkReceipt"]
    paths = {"winflex-receipt": win, "live-preflight": tmp/"live"}
    for name in request["framePathArguments"]:
        paths.setdefault(name, original/(name.removesuffix("-reference").removesuffix("-receipt") + ".json"))
    args = SimpleNamespace(slot=slot, expected_commit=HEAD, out=tmp/"frame", curl_receipt=None,
                           **{k.replace("-", "_"): v for k, v in paths.items()})
    if not pins["dependencies"]:
        args.provider_reference = args.producer_frame = args.producer_approval = None
    pack = SimpleNamespace(slot=slot, expected_commit=HEAD, inputs=args.out,
                           approval=tmp/"fixture", output=tmp/"payload")
    # Mock only Git HEAD in this disposable private overlay. No live observations.
    with patch.object(program if build else program.prep, "current_head", return_value=HEAD), \
            contextlib.redirect_stdout(io.StringIO()):
        (program.make_frame if build else program.frame)(args)
        fr = (args.out/"private-frame.json").read_bytes()
        f = q.parse(fr)
        assert f["effective_recipe_sha256"] == pins["recipeOverlay"]
        assert f["scope"] == pins["scope"] and f["mode"] == mode
        assert f["host"]["winflex_host_intake_receipt_sha256"] == sha(win.read_bytes())
        assert f["live_preflight_record"]["branch_prior_runs"] == 25
        a = request["approvalRequest"]
        assert a["approved"] is False and a["workflow_head"] is None
        assert t["localOnly"]["approvalRequest"]["approved"] is False
        assert t["localOnly"]["worksheet"]["workflow"]["ref"] != s.REF
        reject(lambda: s.local.local_context(f, s.w.fixed_plan()))
        a.update(candidate_input_manifest_sha256=sha(fr), repository_id=REPO_ID,
                 workflow_head=HEAD, recorded_epoch=int(time.time()))
        if "timeseries_provider_grants" in a:
            a["timeseries_provider_grants"] = [program.t.grant(x) for x in f["provider_inputs"]]
        elif pins["dependencies"]:
            for key in ("run", "artifact_id", "head", "outer_bytes", "outer_sha256"):
                a["provider_" + key] = f["provider_inputs"][0]["provider_" + key]
                if not build:
                    record = f["actual_final_package"] if mode == s.RECORD else f["actual_record_output"]
                    a["record_" + key] = record["producer_" + key]
            a["provider_input_sha256"] = f["actual_provider_descriptor_sha256"]
            if not build:
                a["record_output_descriptor_sha256"] = f["actual_record_output_descriptor_sha256"]
        assert (a.get("allow_private_same_run_own_package_artifact") is True) == (mode == s.OWN)
        pack.approval.write_bytes(q.canonical(a))
        reject(lambda: program.pack(pack))
        assert not pack.output.exists()
        pack.approval.write_bytes(q.canonical(dict(a, approved=True, syntheticFixtureOnly=True)))
        program.pack(pack)
        data = pack.output.read_bytes()
        values = q.parse(data)
        assert set(values) == set(request["inputs"]) and len(data) <= 65535
        assert all(values[k] == v for k, v in request["inputs"].items() if v is not None)
        assert values["expected_commit"] == HEAD
        assert values["sdk_preflight"].split(":")[4] == sha(pack.approval.read_bytes())
        if build:
            archives(t, tmp, pack, batch, builder, rollover)
        return len(data)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("private-overlay", "dispatch-root", "index-876", "winflex-receipt", "scratch",
                 "reviewer-662", "reviewed-inputs", "rollover-853"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    batch, builder, *_ = s.local.contracts(args.reviewer_662, args.reviewed_inputs)
    index = s.pinned(args.private_overlay/"metadata/final-private-prep/effective-recipes.json", s.OVERLAY)
    refresh = importlib.import_module("refresh-bridge-private-recipes")
    for name, prior in index["sourceFilesShared"].items():
        assert refresh.facts((args.private_overlay/name).read_bytes(), prior) == prior
    assert not args.scratch.resolve().is_relative_to(s.ROOT)
    history = s.pinned(args.index_876, s.HISTORY)["runs"]
    frames = {sha(p.read_bytes()): p.parent for p in args.dispatch_root.glob("*/inputs/private-frame.json")}
    source = {(v["slot"], v["mode"]): frames[v["frameSha256"]]/"receipts" for v in history.values()}
    seen = set()
    sizes = []
    for t in s.templates():
        pins = t["pins"]
        key = (pins["slot"], pins["mode"])
        assert key not in seen
        seen.add(key)
        with tempfile.TemporaryDirectory(dir=args.scratch.absolute()) as d:
            sizes.append(exercise(t, args.private_overlay, source[key], args.winflex_receipt, Path(d),
                                  batch, builder, args.rollover_853))
    assert seen == set(source) and len(seen) == 24
    print(f"24/24 synthetic frame + pack paths, 24 unsigned refusals, 12 #853 joins + 36 refusals, maximum {max(sizes)} bytes, no dispatch")


if __name__ == "__main__":
    main()
