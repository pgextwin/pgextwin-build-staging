#!/usr/bin/env python3
"""Temporary synthetic evidence for unchanged #592/#622/#598/#662. Never an actual Run."""
import argparse
import ast
import copy
import importlib
import io
import queue
import subprocess
import tempfile
import threading
import time
import zipfile
import json
from pathlib import Path
from types import SimpleNamespace

h = importlib.import_module("bridge-original-handoff")
s = h.s
record = s.prep.module("record16-runtime")
sha, raw = s.w.sha, s.prep.q.canonical


def archive(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for name, content in files.items():
            z.writestr(name, content)
    return b.getvalue()


def put(path, contents):
    path.write_bytes(contents)
    return str(path)


def reject(fn):
    try:
        fn()
    except (ValueError, KeyError, TypeError):
        return
    raise AssertionError("fixture should fail")


def api_test(tmp):
    # Execute only the actual session helper, with a local stand-in for psql
    # and a fake process attestation. Never import the Windows launch body.
    path = record.BASE / "timeseries-runtime/probe.py"
    tree = ast.parse(path.read_bytes())
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef)
                 and f.name in ("need", "api_module", "observed_api")]
    token = dict(pid=212, processCreatedUtcTicks=21, modulePath=str(tmp/"lib/pg_cron.dll"),
                 moduleSha256="c"*64, sid="S-1-5-19", localServiceNonElevated=True)
    class Commands(io.StringIO):
        def close(self):
            if not self.closed:
                assert self.getvalue().splitlines() == ["SELECT pg_backend_pid();", "fixture;", "SELECT pg_backend_pid();"]
            super().close()

    class FakeSession:
        def __init__(self, *args, **kwargs):
            self.stdin = Commands()
            self.stdout = io.StringIO('212\n{"installed":"0.2.1"}\n212\n')
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def wait(self, timeout):
            return 0
        def poll(self):
            return 0
    ctx = dict(globals(), W=tmp, BIN=tmp, PG=tmp, p=SimpleNamespace(pid=123), result={},
               psql_args=lambda db: [], env={}, subprocess=SimpleNamespace(Popen=FakeSession, PIPE=subprocess.PIPE),
               PIN={"innerMembers":{"lib/pg_cron.dll":{"sha256":token["moduleSha256"]}}},
               attest=lambda pid: token.copy())
    exec(compile(tree, str(path), "exec"), ctx)
    assert ctx["observed_api"]("test", "fixture") == {"installed": "0.2.1"}
    assert ctx["result"]["moduleBefore"] == ctx["result"]["moduleAfter"] == token
    reject(lambda: ctx["api_module"](123))
    (tmp/"api.stderr").unlink()
    observations = iter([token, dict(token, processCreatedUtcTicks=22)])
    ctx["attest"] = lambda pid: next(observations)
    reject(lambda: ctx["observed_api"]("test", "fixture"))
    ctx["attest"] = lambda pid: dict(token, moduleSha256="d"*64)
    reject(lambda: ctx["api_module"](212))


def run(args, tmp):
    batch, builder, bridge, build, _ = s.local.contracts(args.reviewer_662, args.reviewed_inputs)
    plan = build[3]
    now, head = int(time.time()), "e"*40
    inputs = dict(providers={}, consumers={}, sdkReceipts={})
    schema = h.skeleton(plan)
    maps = {}
    for n in schema["sdkReceipts"]:
        inputs["sdkReceipts"][n] = str((args.receipts/f"sdk-{n}.json").absolute())
    win = (args.receipts/"winflex.json").read_bytes()
    for i, (t, (row, mode)) in enumerate(zip(s.templates(), s.operations(plan), strict=True), 1):
        key = row["slot_key"]
        major = str(row["pg_major"])
        build_only = mode == s.BUILD
        d = tmp/str(i)
        d.mkdir()
        f = t["localOnly"]["worksheet"]
        a = t["localOnly"]["approvalRequest"]
        wf = f["workflow"]
        wf.update(repository="fixture/nonexistent", repository_id=34567, head=head,
                  private_output_only=True, one_slot_no_matrix=True, guards_independently_reviewed=True,
                  no_formal_finalize_sign_release=True)
        f["live_preflight_record"].update(branch_head=head, branch_prior_runs=0, active_or_queued_runs=0,
            secrets=0, variables=0, environments=0, attempt=1, observed_epoch=now, guard_expected=True,
            draft_not_merged=True)
        f["host"]["windows_x64"] = True
        f.update(candidate_source_head=head, actual_notice_input_roster_sha256=sha(b"fixture"),
                 effective_recipe_sha256=t["pins"]["recipeOverlay"])
        receipts = {k: ("SYNTHETIC:"+k).encode() for k in s.local.FILES}
        receipts["winflex"] = win
        sdk = Path(inputs["sdkReceipts"][major]).read_bytes()
        s.local.local_context(f, plan)
        s.local.bind_receipts(f, plan, receipts, sdk)
        builder.sdk_binding(sdk, f, row, build[6])
        kind = "providers" if build_only else "consumers"
        v = copy.deepcopy(schema[kind][key])
        v["receiptFiles"] = {k: put(d/k, val) for k, val in receipts.items()}
        if mode == s.RECORD:
            package = Path(inputs["providers"][key]["package"]).read_bytes()
        elif build_only:
            spec = bridge[4][key]
            outer = (args.retained_dir/(str(spec["retained_artifact_id"])+".zip")).read_bytes()
            _, package = bridge[0].provider_old(outer, spec)
        else:
            count = 11 if key.startswith("timeseries|") else 2
            package = archive({f"share/extension/{row['extension']}--{j}.sql": b"fixture" for j in range(count)})
            v["ownProducerReadback"] = put(d/"own-rb", b"fixture readback " + key.encode())
            v["ownProducerApproval"] = put(d/"own-ap", b"fixture ticket " + key.encode())
            v["ownGenuineProducerApprovalSha256"] = sha(Path(v["ownProducerApproval"]).read_bytes())
        v["package"] = put(d/"package.zip", package)
        if not build_only:
            inputs[kind][key] = v
        if row["depends_on_provider_slots"]:
            fields = h.pointers(batch, bridge, builder, build, inputs, key, mode)
            for item in fields["provider_inputs"]:
                item["privately_preserved"] = True
            if not build_only:
                fields["actual_final_package"]["privately_preserved"] = True
            f.update(fields)
        fr = raw(f)
        a.update(approved=True, syntheticFixtureOnly=True, workflow_head=head, recorded_epoch=now,
                 repository_id=wf["repository_id"], candidate_input_manifest_sha256=sha(fr))
        ar = raw(a)
        cap = build[0].validate_future(plan, row, mode, f, sha(fr), a, sha(ar))["input_values"]["sdk_preflight"]
        stage = dict(packageSha256=sha(package), packageBytes=len(package),
                     sdkSha256=f["sdk"]["sha256"], sdkEntryCount=f["sdk"]["entry_count"],
                     candidateInputManifestSha256=sha(fr), effectiveRecipeSha256=f["effective_recipe_sha256"],
                     preflight=dict(approvalRecordSha256=sha(ar), issuedEpoch=now,
                                    guardObservedEpoch=now, sdkPreflight=cap))
        rb = dict(schema="pgextwin.final-private-"+("build" if build_only else "runtime")+"-readback/v1",
                  repo=wf["repository"], ref=wf["ref"], commit=head, run=str(i), attempt=1,
                  scope=f["scope"], slot=key, mode=mode, stage=stage, formalBindingCount=0,
                  workspaceRemoved=True, taskRemoved=True, egressRulesRemoved=True)
        result = rb["result"] = dict(normalServerStopOrNotStarted=True, cleanupSafe=True, runtimeExecuted=not build_only)
        maps[key] = {k: val for k, val in bridge[0].closed_roster(package, allow_dirs=True).items()
                     if bridge[0].INSTALL.fullmatch(k)}
        if build_only:
            result.update(status="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY", buildExit=0)
            s.w.project_build_compare_stage(rb, f, row)
            stage.update(installedMemberRosterSha256=batch.canon(maps[key]), installedMemberCount=len(maps[key]))
        else:
            combined = dict(maps[key])
            for dep in row["depends_on_provider_slots"]:
                combined.update(maps[dep])
            wire = record.member_dict(combined)
            result.update(installedBefore=wire, installedAfter=wire, backendPid=123)
            stage["installedMembers"] = record.observed_own_members({"installedMembers":wire}, result, maps[key])
            assert len(stage["installedMembers"]) in (2, 11) and len(wire) in (12, 14, 125)
            dep = "pg_cron|" + major
            mod = dict(pid=123, processCreatedUtcTicks=42, modulePath="fixture", sid="S-1-5-19",
                       localServiceNonElevated=True, moduleSha256=maps[dep]["lib/pg_cron.dll"][1])
            selected = record.member_dict({k[6:]: val for k, val in bridge[6][major]["member_specs"].items()})
            if key.startswith("timeseries|"):
                stage["derivedLibpqZipMember"] = lp = selected["bin/libpq.dll"]
                result.update(status="PASS_UPSTREAM_REGRESS_1_OF_3_POLICY_A", libpqSha256=lp["sha256"],
                              libpqSha256After=lp["sha256"], runnerResult=dict(executed=1, passed=1, exitStatus=0))
            else:
                stage["localSdkDependency"] = selected
                mod.update(pgssModulePath="fixture", pgssModuleSha256=selected["lib/pg_stat_statements.dll"]["sha256"])
                result.update(status="PASS_REPRESENTATIVE_PGFR_RECORD_SNAPSHOT_CRON_AND_SQL" if mode == s.RECORD
                              else "PASS_REPRESENTATIVE_PGFR_ANALYZE_REPORTS_AND_LOCKED_DEPENDENCIES",
                              sdkDependencyBefore=selected, sdkDependencyAfter=selected)
            result.update(moduleBefore=mod, moduleAfter=mod)
        sole = archive({h.RB: raw(rb)})
        obs = dict(schema="pgextwin.private-single-slot-run-observation/v1", repository=wf["repository"],
                   repositoryId=wf["repository_id"], repositoryVisibility="private", workflowPath=wf["path"],
                   head=head, ref=wf["ref"], event="workflow_dispatch", run=str(i), artifactId=str(100+i),
                   attempt=1, status="completed", conclusion="success", runStartedEpoch=now,
                   artifactBytes=len(sole), artifactSha256=sha(sole))
        v["genuineApprovalSha256"] = sha(ar)
        for label, value in zip(("producerFrame","producerApproval","producerRunRecord","producerReadbackZip")
                                if build_only else ("frame","approval","identity","readback"),
                                (fr, ar, raw(obs), sole)):
            v[label] = put(d/label, value)
        inputs[kind][key] = v

    def review(data):
        result = batch.final_review(bridge, data, batch.connected_reviewer(bridge, builder, build, data))
        assert result["formalBindingCount"] == result["dispatches"] == 0
        return result

    out = review(inputs)
    assert out["actualFinalReviewableEdges"] == 28, {k: v.get("reason",v["status"]) for k,v in out["consumerReceipts"].items()}
    bad = copy.deepcopy(inputs)
    bad["providers"]["pg_cron|16"]["genuineApprovalSha256"] = "0"*64
    assert review(bad)["actualFinalReviewableEdges"] == 21
    bad = copy.deepcopy(inputs)
    entry = bad["providers"]["pg_cron|16"]
    with zipfile.ZipFile(entry["producerReadbackZip"]) as z:
        combined = archive({h.RB: z.read(h.RB), h.INNER: Path(entry["package"]).read_bytes()})
    obs = batch.parse(Path(entry["producerRunRecord"]).read_bytes())
    obs.update(artifactBytes=len(combined), artifactSha256=sha(combined))
    entry["producerRunRecord"] = put(tmp/"changed-observation", raw(obs))
    entry["producerReadbackZip"] = put(tmp/"combined", combined)
    try:
        builder.receipt(combined, obs)
    except builder.Hold as exc:
        assert str(exc) == "SOLE_BOUNDED_READBACK_REQUIRED"
    else:
        raise AssertionError("combined ZIP accepted")
    assert review(bad)["actualFinalReviewableEdges"] == 21
    bad = copy.deepcopy(inputs)
    bad["consumers"]["pgfr_analyze|15"]["ownGenuineProducerApprovalSha256"] = "0"*64
    assert review(bad)["actualFinalReviewableEdges"] == 25
    for alter in ("noBackend", "combined"):
        originals = {}
        for item in inputs["consumers"].values():
            path = Path(item["readback"])
            originals[path] = path.read_bytes()
            with zipfile.ZipFile(path) as z:
                d = batch.parse(z.read(h.RB))
            if alter == "combined":
                d["stage"]["installedMembers"] = d["result"]["installedBefore"]
            else:
                if not d["slot"].startswith("timeseries|"):
                    continue
                del d["result"]["moduleBefore"], d["result"]["moduleAfter"], d["result"]["backendPid"]
            b = archive({h.RB:raw(d)})
            path.write_bytes(b)
            loc = Path(item["identity"])
            originals[loc] = loc.read_bytes()
            loc.write_bytes(raw(dict(batch.parse(loc.read_bytes()), artifactBytes=len(b), artifactSha256=sha(b))))
        assert review(inputs)["actualFinalReviewableEdges"] == (0 if alter == "combined" else 20)
        for path, b in originals.items():
            path.write_bytes(b)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("reviewer-662", "reviewed-inputs", "receipts", "retained-dir", "scratch"):
        p.add_argument("--"+name, required=True, type=Path)
    args = p.parse_args()
    assert not args.scratch.resolve().is_relative_to(s.ROOT)
    with tempfile.TemporaryDirectory(dir=args.scratch.absolute()) as td:
        api_test(Path(td))
        run(args, Path(td))
    print("Synthetic only, 12 producer and 12 consumer paths, 28 edges, no actual evidence or dispatch")
