"""Local Muse controller. Only 'send' can make one workflow dispatch request."""
import argparse
import base64
import io
import os
from pathlib import Path
import re
import subprocess
import time
from types import SimpleNamespace
import zipfile

import catalog
import install
import slot_wave as w

GH = str(Path.home() / ".local/bin/gh")
STAGING = "pgextwin/pgextwin-build-staging"
PRIVATE = "repos/" + w.REPO
WORKFLOW = Path(w.WORKFLOW).name
need = w.need


def api(path, payload=None, binary=False):
    cmd = [GH, "api", "--hostname", "github.com", "-H", "X-GitHub-Api-Version: 2026-03-10", path]
    if payload is not None:
        need(path == f"{PRIVATE}/actions/workflows/{WORKFLOW}/dispatches", "wrong endpoint")
        cmd += ["-X", "POST", "--input", "-"]
    # No approval in argv, logs or retry loop.
    result = subprocess.run(cmd, input=payload, capture_output=True, timeout=90,
                            env={k: v for k, v in os.environ.items() if k != "GH_DEBUG"})
    need(result.returncode == 0, "GitHub API failed, check access and run list before proceeding")
    return result.stdout if binary else w.parse(result.stdout)


def write(path, data):
    with path.open("xb") as f:
        f.write(w.dump(data) + b"\n")


def review(pr):
    data = api(f"repos/{STAGING}/pulls/{pr}")
    return dict(number=pr, state=data["state"], head=data["head"]["sha"], body=data["body"] or "")


def policy(info, digest):
    body = info["body"]
    need(info["state"] == "open" and body.strip() and w.sha(w.dump(info)) == digest, "PR changed")
    # An extra backstop after Muse reads the complete body. Never infer authority from prose.
    need(not re.search(r"hold|no[ _-]?go|(?:no\b|never|prohibit|forbid|mustn.t|not\b|don.t|disable|block|without|未|禁止|不可|不要|保留)[^\n]{0,120}(?:dispatch|起動|実行)|(?:dispatch|起動|実行)[^\n]{0,120}(?:prohibit|forbid|disabled|not allowed|禁止|不可|不要|未実施|保留)", body, re.I),
         "dispatch prohibition or HOLD in PR body")


def current_pack(pr, info):
    paths = api(f"repos/{STAGING}/pulls/{pr}/files?per_page=100")
    need(len(paths) < 100, "ambiguous pack PR")
    name, = [p["filename"] for p in paths if p["filename"].startswith("docs/")
             and p["filename"].endswith("dispatch-inputs.json")]
    obj = api(f"repos/{STAGING}/contents/{name}?ref={info['head']}")
    return w.parse(base64.b64decode(obj["content"]))


def admission(pack, pr, candidate, head, slots):
    w.roster(slots)
    index, recipes = catalog.metadata(candidate)
    plan = w.parse((candidate / "metadata/final-private-prep/slot-plan.json").read_bytes())
    index.update({r["slot_key"]: r["sequence"] for r in plan["actions"][:37]
                  if r["kind"] == "BUILD_COMPARE" and not r["depends_on_provider_slots"]})
    rows = {r["slot"]: r for r in pack["slots"]}
    need(len(rows) == len(pack["slots"]), "duplicate pack slot")
    need(not re.search("hold|no.go", str(pack.get("governance", "")), re.I), "governance hold")
    for key in ("status", "verdict"):
        need(not re.search("hold|no.go", str(pack.get(key, "")), re.I), "pack on HOLD")
    for slot in slots:
        row = rows[slot]
        norm = catalog.normalize(pr, pack, row, index, recipes)
        if "workflowDispatchDirectInputs" in row:
            need(row["readyForManualDispatch"] is True and row["dispatchVerdict"] in ("READY", "GO")
                 and not row["providerDependencies"] and row["kind"] == "BUILD_COMPARE", "priority HOLD")
            row = dict(row, ready=True)
        fields = norm["inputs"]
        need(row["ready"] is True and row.get("verdict", "READY") in ("READY", "GO")
             and not row.get("blockerIds") and not row.get("activeBlockerIds")
             and norm["pinsMatch"] and norm["recipeMatches"] and fields["expected_commit"] == head,
             "HOLD or stale pack")
        need(fields["mode"] in (None, "build_compare") and
             (fields["allow_pinned_get"] is None or fields["allow_pinned_get"] is True)
             and fields["sdk_preflight"] is fields["private_input_envelope"] is None,
             "conflicting or preissued inputs")
        need(all(value is None for value in norm["receiptFields"].values()), "existing output")


def notice61_admission(candidate, head, slots):
    w.roster(slots)
    index, recipes = catalog.metadata(candidate)
    plan = w.parse((candidate / "metadata/final-private-prep/slot-plan.json").read_bytes())
    others = {r["slot_key"]: r for r in plan["otherSlots"]}
    mpath = candidate / "metadata/final-private-prep/notice-61-slot-manifest.json"
    manifest = w.parse(mpath.read_bytes())
    need(manifest.get("schema") == "pgextwin.notice-61-single-slot-manifest/v1"
         and manifest.get("formalBindingCount") == 0
         and len(manifest.get("slots", [])) == 61, "invalid NOTICE-61 manifest")
    by_slot = {r["slot_key"]: r for r in manifest["slots"]}
    tiers = set()
    for slot in slots:
        need(slot in by_slot and slot in index, "slot outside NOTICE-61 manifest")
        entry, recipe, other = by_slot[slot], recipes[slot], others[slot]
        em = manifest["extensions"][entry["extension"]]
        need(other.get("knownAdditionalHOLD") is None
             and entry["source_commit"] == recipe["upstream_commit"]
             and entry["sdk_sha256"] == recipe["expected_sdk_sha256"]
             and entry["sdk_bytes"] == recipe["expected_sdk_bytes"]
             and em["manifest"]["sha256"] == recipe["manifest_sha256"]
             and w.sha((candidate / "build" / recipe["recipe_path"]).read_bytes()) == recipe["manifest_sha256"],
             "NOTICE-61 pin drift")
        tiers.add(entry.get("adapter_external_fetch_kind"))
    need(len(tiers) == 1, "do not mix clean and external-fetch-gated tiers in one wave")


def ledger_dispatched(state):
    path = state.get("ledger")
    if not path:
        return set()
    p = Path(path)
    if not p.exists():
        return set()
    data = w.parse(p.read_bytes())
    need(isinstance(data, dict), "invalid ledger")
    entries = data.get(state["head"], [])
    need(isinstance(entries, list), "invalid ledger entries")
    return set(entries)


def record_ledger(state):
    path = state.get("ledger")
    if not path:
        return
    p = Path(path)
    data = w.parse(p.read_bytes()) if p.exists() else {}
    seen = list(data.get(state["head"], []))
    for slot in state["slots"]:
        if slot not in seen:
            seen.append(slot)
    data[state["head"]] = seen
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_bytes(w.dump(data) + b"\n")
    tmp.replace(p)


def checkout(candidate, head):
    def git(*args):
        return subprocess.check_output(["git", "-C", candidate, *args]).decode().strip()
    need(git("rev-parse", "HEAD") == head and not git("status", "--porcelain"), "clean reviewed checkout")
    for path, data in install.outputs(candidate).items():
        need(path.read_bytes() == data and git("ls-files", "--", str(path)), "review installed wave files")
    return w.load(candidate / install.SCRIPTS / "prepare-wave.py")


def live(state):
    head, base, slots = state["head"], state["base"], state["slots"]
    w.roster(slots)
    need(all(re.fullmatch("[0-9a-f]{40}", v) for v in (head, base)), "SHA")
    root = Path(state["candidate"])
    if state.get("admission_mode") == "notice61_manifest":
        notice61_admission(root, head, slots)
    else:
        info = review(state["pr"])
        policy(info, state["digest"])
        pack = current_pack(state["pr"], info)
        admission(pack, state["pr"], root, head, slots)
    prior_slots = ledger_dispatched(state)
    need(not (prior_slots & set(slots)), "slot already dispatched at this head")
    repo = api(PRIVATE)
    need(repo["private"] is True and repo["id"] == w.ID and repo["full_name"] == w.REPO, "private repo")
    delta = api(f"{PRIVATE}/compare/{base}...{head}")
    need(delta["behind_by"] == 0 and 0 <= delta["ahead_by"] <= 5, "reviewed commit cap")
    for name in ("actions/secrets", "actions/variables", "environments"):
        need(api(f"{PRIVATE}/{name}")["total_count"] == 0, "private environment drift")
    wf = api(f"{PRIVATE}/actions/workflows/{WORKFLOW}")
    need(wf["state"] == "active" and wf["path"] == w.WORKFLOW, "workflow registration")
    branch = w.BRANCH.replace("/", "%2F")
    runs = api(f"{PRIVATE}/actions/runs?branch={branch}&per_page=100")
    # Branch totals can exceed one page. Count terminal runs independently so no
    # active or queued run overlaps this wave (disjoint slots may share a HEAD).
    done = api(f"{PRIVATE}/actions/runs?branch={branch}&status=completed&per_page=1")
    need(done["total_count"] == runs["total_count"] and
         all(r["status"] == "completed" for r in runs["workflow_runs"]), "candidate still busy")
    need(api(f"{PRIVATE}/git/ref/heads/{w.BRANCH}")["object"]["sha"] == head, "candidate advanced")
    return runs["total_count"]


def directory(root, slot):
    return root / slot.replace("|", "-")


def frames(args):
    notice61 = getattr(args, "notice61_manifest", False)
    if notice61:
        need(args.pr is None and args.reviewed_body is None, "use either --notice61-manifest or --pr")
        state = dict(head=args.head, base=args.base, candidate=str(args.candidate.resolve()),
                     admission_mode="notice61_manifest", slots=args.slots)
    else:
        need(args.pr is not None and args.reviewed_body is not None, "pack PR and reviewed body digest required")
        state = dict(head=args.head, base=args.base, candidate=str(args.candidate.resolve()),
                     admission_mode="staging_pack_pr", pr=args.pr, digest=args.reviewed_body, slots=args.slots)
    if getattr(args, "ledger", None) is not None:
        state["ledger"] = str(args.ledger.resolve())
    prior = live(state)
    helper = checkout(Path(state["candidate"]), args.head)
    args.work.mkdir(mode=0o700)
    for slot in args.slots:
        w.eligible(helper.w.fixed_plan(), helper.q, slot)
        source = directory(args.receipts, slot)
        path = source / "live.json"
        pre = w.parse(path.read_bytes())["live_preflight_record"]
        need(pre["branch_prior_runs"] == prior, "refresh Muse preflight")
        helper.make_frame(SimpleNamespace(
            expected_commit=args.head, slot=slot, slots=args.slots, live_preflight=path,
            source_reference=source / "source.json", sdk_receipt=source / "sdk.json",
            isolation_receipt=source / "isolation.json", out=directory(args.work, slot),
            winflex_receipt=source / "winflex.json" if (source / "winflex.json").exists() else None,
            curl_receipt=source / "curl.json" if (source / "curl.json").exists() else None,
            provider_reference=None, producer_frame=None, producer_approval=None))
    write(args.work / "state.json", state)


def prepare(work, state, helper, prior):
    rows, receipts = [], []
    head, slots = state["head"], state["slots"]
    for lane, slot in enumerate(slots):
        plan, row = helper.row_plan(slot)
        w.eligible(plan, helper.q, slot)
        folder = directory(work, slot).resolve(strict=True)
        files = {name: helper.w.local_read(folder / name) for name in helper.q.fields_for(slot)}
        packet = w.packet(files, head, slots, lane, int(time.time()))
        ctx = dict(repo=w.REPO, id=w.ID, head=head, ref=w.REF)
        opts = SimpleNamespace(allow_pinned_get="true", sdk_preflight=packet["sdk_preflight"])
        _, _, _, frame, fh, ah, _ = helper.w.frame_inputs(ctx, row, "BUILD_COMPARE", plan, opts, folder)
        helper.w.recipe_row(row, frame)
        need(fh == w.sha(files["private-frame.json"]) and ah == w.sha(files["approval.json"])
             and frame["live_preflight_record"]["branch_prior_runs"] == prior, "frame drift")
        receipts.append(dict(slot=slot, scope=frame["scope"], frame=fh, approval=ah,
                             recipe=frame["effective_recipe_sha256"], sdk=frame["sdk"]["sha256"],
                             envelope=w.sha(packet["private_input_envelope"].encode())))
        rows.append(packet)
    inputs = w.encode(rows)
    for lane in range(len(rows)):
        w.select(inputs, lane, helper.q, int(time.time()), limit=300)
    return w.dump(dict(ref=w.BRANCH, inputs=inputs)), receipts


def send(work, dispatch):
    state = w.parse((work / "state.json").read_bytes())
    prior = live(state)
    helper = checkout(Path(state["candidate"]), state["head"])
    payload, expected = prepare(work, state, helper, prior)
    if not dispatch:
        print("Checked", len(expected), "lanes,", len(payload), "bytes. No dispatch.")
        return
    write(work / "pending.json", dict(head=state["head"], lanes=expected))
    result = api(f"{PRIVATE}/actions/workflows/{WORKFLOW}/dispatches", payload)
    rid = result["workflow_run_id"]
    need(type(rid) is int and rid > 0, "unknown dispatch outcome")
    write(work / "run.json", rid)
    record_ledger(state)
    print(f"https://github.com/{w.REPO}/actions/runs/{rid}")


def readback(raw, artifact, rid, head, expected):
    need(artifact["expired"] is False and artifact["workflow_run"]["id"] == rid and
         len(raw) == artifact["size_in_bytes"] and "sha256:" + w.sha(raw) == artifact["digest"],
         "artifact identity")
    inner_bytes = None
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        unique = set(names)
        need(len(names) == len(unique) and unique in ({"readback.json"}, {"readback.json", "unsigned-inner.zip"}),
             "readback or diagnostic pair only")
        need(z.getinfo("readback.json").file_size <= 4 * 1024 * 1024, "readback size")
        data = z.read("readback.json")
        if "unsigned-inner.zip" in unique:
            need(z.getinfo("unsigned-inner.zip").file_size <= 64 * 1024 * 1024, "inner zip size")
            inner_bytes = z.read("unsigned-inner.zip")
    rb = w.parse(data)
    w.check_attempt(rb["attempt"])
    need(rb["repo"] == w.REPO and rb["ref"] == w.REF and rb["run"] == str(rid)
         and rb["commit"] == head and rb["formalBindingCount"] == 0 and
         rb["schema"] == "pgextwin.final-private-build-readback/v1" and
         rb["slot"] == expected["slot"] and rb["scope"] == expected["scope"] and
         rb["mode"] == "BUILD_COMPARE", "readback identity")
    s, result = rb["stage"], rb["result"]
    need(all(rb[k] is True for k in ("workspaceRemoved", "driverWorkspaceRemoved", "egressRulesRemoved",
                                      "taskRemoved")) and result["cleanupSafe"] is True
         and result["normalServerStopOrNotStarted"] is True and result["buildExit"] == 0 and
         result["runtimeExecuted"] is False and result["status"] == "BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY",
         "result or cleanup")
    need(s["candidateInputManifestSha256"] == expected["frame"] and
         s["preflight"]["approvalRecordSha256"] == expected["approval"] and
         s["effectiveRecipeSha256"] == expected["recipe"] and s["sdkSha256"] == expected["sdk"]
         and rb["sameRunInputs"]["privateEventInputReceipt"]["actual_envelope_sha256"] == expected["envelope"]
         and rb["sameRunInputs"]["actualSdkOriginalDeleted"] is True and
         re.fullmatch("[0-9a-f]{64}", s["packageSha256"]), "readback provenance")
    if inner_bytes is not None:
        need(w.sha(inner_bytes) == s["packageSha256"]
             and (s.get("packageBytes") is None or len(inner_bytes) == s["packageBytes"]),
             "inner package mismatch")
        status = "DIAGNOSTIC_PAIR_COLLECTED"
        inner_sha = s["packageSha256"]
    else:
        status = "READBACK_ONLY"
        inner_sha = None
    return dict(status=status, readbackSha256=w.sha(data), receiptArchiveSha256=w.sha(raw),
                actual_workflow_run_id=rid, actual_approval_sha256=expected["approval"],
                actual_candidate_recipe_sha256=expected["recipe"], actual_sdk_bound_sha256=expected["sdk"],
                reportedPackageSha256=s["packageSha256"], actual_install_roster_sha256=s.get("installedMemberRosterSha256"),
                actual_final_package_zip_sha256=None, actual_final_package_outer_sha256=None,
                actual_final_package_inner_sha256=inner_sha)


def collect(work):
    pending = w.parse((work / "pending.json").read_bytes())
    rid = w.parse((work / "run.json").read_bytes())
    need(type(rid) is int and rid > 0, "run ID")
    route = f"{PRIVATE}/actions/runs/{rid}"
    run = api(route)
    w.check_attempt(run["run_attempt"])
    need(run["head_sha"] == pending["head"] and run["head_branch"] == w.BRANCH and
         run["event"] == "workflow_dispatch" and run["path"] == w.WORKFLOW and run["id"] == rid,
         "wrong Run")
    print("Run", run["run_number"], rid, run["status"])
    if run["status"] != "completed":
        return 3
    artifacts = api(route + "/artifacts?per_page=100")["artifacts"]
    failed = False
    for lane, expected in enumerate(pending["lanes"]):
        slot = expected["slot"]
        try:
            artifact, = [a for a in artifacts if a["name"] == f"wave-{rid}-a1-{lane}"]
            need(0 < artifact["size_in_bytes"] <= 64 * 1024 * 1024, "artifact size")
            raw = api(f"{PRIVATE}/actions/artifacts/{artifact['id']}/zip", binary=True)
            report = readback(raw, artifact, rid, pending["head"], expected)
            report.update(slot=slot, runNumber=run["run_number"], artifactId=artifact["id"])
            folder = directory(work, slot)
            (folder / "receipt.zip").write_bytes(raw)
            (folder / "summary.json").write_bytes(w.dump(report) + b"\n")
            print(slot, report["status"])
        except Exception:
            print(slot, "HOLD, inspect lane", lane)
            failed = True
    return 2 if failed or run["conclusion"] != "success" else 0


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("review").add_argument("pr", type=int)
    p = sub.add_parser("frames")
    for name in ("work", "candidate", "receipts"):
        p.add_argument("--" + name, type=Path, required=True)
    for name in ("head", "base"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--reviewed-body")
    p.add_argument("--pr", type=int)
    p.add_argument("--notice61-manifest", action="store_true")
    p.add_argument("--ledger", type=Path)
    p.add_argument("slots", nargs="+")
    for command in ("check", "send", "collect"):
        sub.add_parser(command).add_argument("work", type=Path)
    args = parser.parse_args()
    if args.cmd == "review":
        info = review(args.pr)
        print(info["body"], "\nReview digest", w.sha(w.dump(info)))
    elif args.cmd == "frames":
        frames(args)
    elif args.cmd == "collect":
        return collect(args.work)
    else:
        send(args.work, args.cmd == "send")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        raise SystemExit(cli())
    except Exception as e:
        reason = str(e) if type(e) is ValueError else type(e).__name__
        print("HOLD", reason)
        raise SystemExit(2)
