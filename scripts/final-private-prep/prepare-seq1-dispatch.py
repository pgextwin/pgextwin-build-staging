#!/usr/bin/env python3
"""Muse local first-ten fixed slot frame/dispatch input preparation; no network, approval creation or dispatch."""
import argparse, base64, importlib.util, json, pathlib, re, subprocess, types, time, os
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake")
w=module("single-slot-final")
def need(ok,why):
    if not ok:raise ValueError(why)
def read(p):return p.read_bytes()
def put(path,raw):
    with path.open("xb") as f:f.write(raw)
    try:path.chmod(0o600)
    except OSError:pass
def current_head(expected):
    p=subprocess.run(["git","--no-replace-objects","-C",str(ROOT),"rev-parse","HEAD"],capture_output=True,check=True)
    need(p.stdout.decode().strip()==expected and re.fullmatch("[0-9a-f]{40}",expected) is not None,"ACTUAL_NEW_PRIVATE_CANDIDATE_HEAD")
    return expected
def row_plan(slot):
    plan=w.fixed_plan();route=q.route(slot)
    if slot in q.STATVIZ_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.statviz_helper().slot_row(plan,specs,slot)
    if slot in q.DBMS_METADATA_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.dbms_metadata_helper().slot_row(plan,specs,slot)
    if slot in q.PERMISSIONS_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.permissions_helper().slot_row(plan,specs,slot)
    if slot in q.TRACK_SETTINGS_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.track_settings_helper().slot_row(plan,specs,slot)
    if slot in q.FACETING_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.faceting_helper().slot_row(plan,specs,slot)
    if slot in q.INDEX_ADVISOR_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.index_advisor_helper().slot_row(plan,specs,slot)
    if slot in q.JOBMON_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.jobmon_helper().slot_row(plan,specs,slot)
    if slot in q.PLAN_FILTER_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.plan_filter_helper().slot_row(plan,specs,slot)
    if slot in q.FAILOVER_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.failover_slots_helper().slot_row(plan,specs,slot)
    if slot in q.BIGM_ORDINARY_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.bigm_ordinary_helper().slot_row(plan,specs,slot)
    if slot in q.VARIABLES_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.variables_helper().slot_row(plan,specs,slot)
    if slot in q.TEXTSEARCH_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.textsearch_helper().slot_row(plan,specs,slot)
    if slot in q.STORE_PLANS_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.store_plans_helper().slot_row(plan,specs,slot)
    if slot in q.SAFEUPDATE_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.safeupdate_helper().slot_row(plan,specs,slot)
    if slot in q.WAL2JSON_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.wal2json_helper().slot_row(plan,specs,slot)
    if slot in q.TDIGEST_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.tdigest_helper().slot_row(plan,specs,slot)
    if slot in q.PG_BACKGROUND_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pg_background_helper().slot_row(plan,specs,slot)
    if slot in q.PGTT_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pgtt_helper().slot_row(plan,specs,slot)
    if slot in q.PG_WAIT_SAMPLING_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pg_wait_sampling_helper().slot_row(plan,specs,slot)
    if slot in q.VECTOR_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.vector_helper().slot_row(plan,specs,slot)
    if slot in q.PG_QUALSTATS_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pg_qualstats_helper().slot_row(plan,specs,slot)
    if slot in q.IP4R_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.ip4r_helper().slot_row(plan,specs,slot)
    if slot in q.PG_INCREMENTAL_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pg_incremental_helper().slot_row(plan,specs,slot)
    if slot in q.CREDCHECK_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.credcheck_helper().slot_row(plan,specs,slot)
    if slot in q.SYSTEM_STATS_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.system_stats_helper().slot_row(plan,specs,slot)
    if slot in q.PGSENTINEL_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pgsentinel_helper().slot_row(plan,specs,slot)
    if slot in q.PLLUA_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pllua_helper().slot_row(plan,specs,slot)
    if slot in q.HINT_EARLY_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.hint_early_helper().slot_row(plan,specs,slot)
    if slot in q.PGSENTINEL_PG15_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pgsentinel15_helper().slot_row(plan,specs,slot)
    if slot in q.PGUINT_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pguint_helper().slot_row(plan,specs,slot)
    if slot in q.PGBOUNCER_FDW_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pgbouncer_fdw_helper().slot_row(plan,specs,slot)
    if slot in q.PGTAP_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pgtap_helper().slot_row(plan,specs,slot)
    if slot in q.PGAUDIT_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.pgaudit_helper().slot_row(plan,specs,slot)
    if slot in q.PLPGSQL_CHECK_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.plpgsql_helper().slot_row(plan,specs,slot)
    if slot in q.NOTICE_61_SLOTS:
        _,_,_,specs=module("host-intake-9").contract()
        return plan,q.notice61_helper().slot_row(plan,specs,slot)
    row=next(r for r in plan["actions"] if r["slot_key"]==slot)
    need(row["sequence"]==route["sequence"] and row["kind"]=="BUILD_COMPARE","FIXED_FIRST_TEN_SLOT")
    need(row["candidate_source"]["upstreamCommit"]==route["source_commit"] and row["sdk_expected"]["sha256"]==route["sdk_sha256"],"ACTUAL_FIXED_SLOT_PLAN_PINS")
    return plan,row
def make_frame(a):
    head=current_head(a.expected_commit)
    plan,row=row_plan(a.slot);route=q.route(a.slot)
    live=q.parse(read(a.live_preflight))
    need(live["repository"]=="pgextwin/private-prep" and live["repository_visibility"]=="private" and type(live["repository_id"]) is int
         and live["windows_x64"] is True,"MUSE_ACTUAL_PRIVATE_LIVE_PREFLIGHT")
    pre=live["live_preflight_record"]
    need(pre["branch_head"]==head and pre["branch_ref"]=="refs/heads/candidate/final-296-v1"
         and type(pre["branch_prior_runs"]) is int and pre["branch_prior_runs"]>=0
         and type(pre["same_head_workflow_slot_prior_runs"]) is int and pre["same_head_workflow_slot_prior_runs"]==0
         and pre["same_head_workflow_slot"]=={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":a.slot}
         and all(type(pre[k]) is int and pre[k]==0 for k in ("active_or_queued_runs","secrets","variables","environments"))
         and pre["candidate_not_merged_to_main"] is True and pre["attempt"]==1 and pre["guard_expected"] is True
         and type(pre["observed_epoch"]) is int and -60<=int(time.time())-pre["observed_epoch"]<=900,"MUSE_CURRENT_SCOPE_PREFLIGHT_REQUIRED")
    receipts={"source":read(a.source_reference),"sdk":read(a.sdk_receipt),"isolation":read(a.isolation_receipt)}
    provider=None
    if a.slot in q.RECORD_SLOTS:
        need(all(x is not None for x in (a.provider_reference,a.producer_frame,a.producer_approval)),"ACTUAL_CRON_PRODUCER_INPUTS_REQUIRED")
        receipts.update(provider=read(a.provider_reference),**{"producer-frame":read(a.producer_frame),"producer-approval":read(a.producer_approval)})
        provider=q.bridge_helper().verify_provider_descriptor_inputs(q.parse(receipts["provider"]),receipts["producer-frame"],receipts["producer-approval"],a.slot)
        need(receipts["provider"]==q.canonical(provider)+b"\n","EXACT_PROVIDER_DESCRIPTOR_RAW_ENCODING")
    else:need(all(x is None for x in (a.provider_reference,a.producer_frame,a.producer_approval)),"PROVIDER_NOT_DECLARED_FOR_SLOT")
    if route["needsWinflex"]:
        need(a.winflex_receipt is not None,"REQUIRED_FIXED_SLOT_WINFLEX_RECEIPT")
        receipts["winflex"]=read(a.winflex_receipt);q.prior_host_receipt(q.parse(receipts["winflex"]),"winflex")
    else:need(a.winflex_receipt is None,"WINFLEX_RECEIPT_NOT_DECLARED_FOR_SLOT")
    if a.slot in q.HTTP_SLOTS:
        need(a.curl_receipt is not None,"HTTP_CURL_HOST_RECEIPT_REQUIRED")
        receipts["curl"]=read(a.curl_receipt);q.curl_receipt(q.parse(receipts["curl"]))
    else:need(a.curl_receipt is None,"CURL_NOT_DECLARED_FOR_SLOT")
    if a.slot in q.HINT_EARLY_SLOTS:
        need(getattr(a,"pg_core_receipt",None) is not None,"HINT_EARLY_CORE_HOST_RECEIPT_REQUIRED")
        receipts["pg-core"]=read(a.pg_core_receipt);q.hint_early_helper().prior_core_receipt(q.parse(receipts["pg-core"]),a.slot)
    else:need(getattr(a,"pg_core_receipt",None) is None,"PG_CORE_NOT_DECLARED_FOR_SLOT")
    source=q.parse(receipts["source"]);q.source_reference(ROOT,source,a.slot)
    notice={"schema":"pgextwin.seq1.notice-input-roster/v1" if a.slot=="pg_tle|17" else "pgextwin.final-private.notice-input-roster/v1","slot":a.slot,"candidateHead":head,"sourceCommit":route["source_commit"],
            "members":source["noticeInputRoster"],"actualFinalZipClosure":False,"formalBindingCount":0}
    q.notice_reference(ROOT,source,notice,a.slot);receipts["notice"]=q.canonical(notice)+b"\n"
    q.prior_host_receipt(q.parse(receipts["sdk"]),"sdk:"+str(route["major"]))
    q.observed_isolation(q.parse(receipts["isolation"]))
    recipes=q.parse((ROOT/"metadata/final-private-prep/effective-recipes.json").read_bytes())
    r=next(x for x in recipes["slots"] if x["slot_key"]==a.slot)
    need(r["manifest_sha256"]==q.sha((ROOT/"build"/r["recipe_path"]).read_bytes()) and r["upstream_commit"]==route["source_commit"],"CURRENT_RECIPE_SOURCE_IDENTITY")
    path=ROOT/".github/workflows/single-slot-final.yml";raw=path.read_bytes();e=row["sdk_expected"];win=plan["sourceExtras"]["winflex"]
    frame={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":a.slot,"scope":row["planned_scope"],"mode":"BUILD_COMPARE",
           "source_intake_mode":route["mode"],"candidate_source_head":head,"effective_recipe_sha256":r["effective_recipe_sha256"],"extension_upstream_commit":route["source_commit"],
           "sdk":{"sha256":e["sha256"],"bytes":e["bytes"],"entry_count":e["entryCount"],"actual_intake_receipt_sha256":q.sha(receipts["sdk"]),
                  "source":"PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET"},
           "actual_source_archive_or_checkout_receipt_sha256":q.sha(receipts["source"]),
           "actual_toolchain_receipt_sha256":None,"toolchain_observation":"MEASURE_ACTUAL_SELECTED_MSVC_IN_RUN",
           "actual_notice_input_roster_sha256":q.sha(receipts["notice"]),
           "host":{"windows_x64":live["windows_x64"],"private_transport_receipt_sha256":None,"input_transport_mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT",
                   "approved_isolation_preflight_sha256":q.sha(receipts["isolation"])},
           "workflow":{"repository_visibility":live["repository_visibility"],"repository_id":live["repository_id"],"repository":live["repository"],
                       "path":".github/workflows/single-slot-final.yml","ref":pre["branch_ref"],"head":head,
                       "reviewed_workflow_git_blob":q.blob(raw),"reviewed_workflow_raw_sha256":q.sha(raw),
                       "verified_dispatch_input_names":["expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"],
                       "one_slot_no_matrix":True,"guards_independently_reviewed":live["guards_independently_reviewed"],
                       "private_output_only":True,"no_formal_finalize_sign_release":True},
           "provider_inputs":[],"live_preflight_record":pre}
    if a.slot in q.BRIDGE_SOURCE_SLOTS:
        # No retained source archive or prior actual checkout exists. Bind the
        # planned exact Git descriptor now, and measure real source in the Run.
        frame["planned_source_descriptor_sha256"]=q.sha(receipts["source"])
        frame["actual_source_archive_or_checkout_receipt_sha256"]=None
    if a.slot in q.PLLUA_SLOTS:frame["planned_lua_archive"]=q.pllua_helper().LUA
    if a.slot in q.HINT_EARLY_SLOTS:
        frame["pg_core_source"]=dict(q.hint_early_helper().core_pin(a.slot),trusted_local_intake_wired=True,receipt_sha256=q.sha(receipts["pg-core"]))
    if a.slot in q.HTTP_SLOTS:
        b=q.bridge_helper()
        frame["curl_source"]={"sha256":b.CURL_SHA,"bytes":b.CURL_BYTES,"copying_sha256":b.CURL_COPYING_SHA,
                              "trusted_local_intake_wired":True,"receipt_sha256":q.sha(receipts["curl"])}
    if a.slot in q.RECORD_SLOTS:
        actual_sdk=q.parse(receipts["sdk"])["actual"]
        need(actual_sdk["selectedMemberCount"]==e["selectedPgfrMemberCount"] and actual_sdk["selectedMemberRosterSha256"]==e["selectedPgfrMemberRosterSha256"],"ACTUAL_PRIOR_SELECTED_SDK_RECEIPT")
        frame["sdk"].update(selected_member_count=e["selectedPgfrMemberCount"],selected_member_roster_sha256=e["selectedPgfrMemberRosterSha256"])
        frame["provider_inputs"]=[provider]
        frame["actual_provider_descriptor_sha256"]=q.sha(receipts["provider"])
    if route["needsWinflex"]:
        frame["host"].update({"host_local_winflex_positive":True,"winflex_host_intake_receipt_sha256":q.sha(receipts["winflex"]),
          "winflex_archive_sha256":win["sha256"],"winflex_archive_bytes":win["bytes"],"winflex_exe_sha256":win["exeSha256"],"winflex_exe_bytes":win["exeBytes"]})
        if a.slot in q.HINT_SLOTS:
            frame["host"].update(hint_separate_local_intake_wired=True,hint_flex_version_expected="2.6.4")
        else:frame["host"]["pg_tle_local_intake_wired"]=True
    need(live["guards_independently_reviewed"] is True,"MUSE_REVIEWED_ACTUAL_WORKFLOW_GUARDS")
    w.recipe_row(row,frame)
    a.out.mkdir(exist_ok=False);(a.out/"receipts").mkdir()
    for n,b in receipts.items():put(a.out/"receipts"/(n+".json"),b)
    raw=q.canonical(frame)+b"\n";put(a.out/"private-frame.json",raw)
    print(json.dumps({"privateFrameSha256":q.sha(raw),"actualPrivateHead":head,"slot":a.slot,"effectiveRecipeSha256":r["effective_recipe_sha256"],**({"seq1EffectiveRecipeSha256":r["effective_recipe_sha256"]} if a.slot=="pg_tle|17" else {}),
                      "previousBranchRuns":pre["branch_prior_runs"],"sameHeadWorkflowSlotPriorRuns":0,"genuineApprovalCreated":False}))
def pack(a):
    head=current_head(a.expected_commit);plan,row=row_plan(a.slot)
    fr=read(a.inputs/"private-frame.json");ar=read(a.approval)
    m=q.parse(fr);aobj=q.parse(ar)
    need(m["candidate_source_head"]==head and aobj["workflow_head"]==head,"ACTUAL_CANDIDATE_HEAD")
    v=w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",m,q.sha(fr),aobj,q.sha(ar))
    capsule=v["input_values"]["sdk_preflight"]
    # Store the actual independently issued bytes exactly, never generate approval.
    put(a.inputs/"approval.json",ar)
    c={"repo":m["workflow"]["repository"],"id":m["workflow"]["repository_id"],"ref":m["workflow"]["ref"],"head":head}
    w.frame_inputs(c,row,"BUILD_COMPARE",plan,types.SimpleNamespace(allow_pinned_get="true",sdk_preflight=capsule),a.inputs.resolve(strict=True))
    w.recipe_row(row,m)
    files={n:base64.b64encode(read(a.inputs/n)).decode("ascii") for n in sorted(q.fields_for(a.slot))}
    envelope=q.canonical(files).decode("ascii")
    q.read_files(envelope,a.slot)
    inputs={"expected_commit":head,"slot":a.slot,"mode":"build_compare","allow_pinned_get":True,"sdk_preflight":capsule,"private_input_envelope":envelope}
    payload=q.canonical(inputs)+b"\n"
    need(len(payload)<=65535,"GITHUB_WORKFLOW_INPUT_PAYLOAD_LIMIT")
    put(a.output,payload)
    # The actual dispatch-input file contains private true receipt data; do not print it.
    print(json.dumps({"privateDispatchInputBytes":len(payload),"privateEnvelopeCharacters":len(envelope),
                      "actualApprovalSha256":q.sha(ar),"expected_commit":head,"scope":row["planned_scope"],
                      "slot":a.slot,"mode":"build_compare","sdk_preflight":capsule,"dispatchPerformed":False}))
def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="op",required=True)
    s=sub.add_parser("frame");s.add_argument("--expected-commit",required=True);s.add_argument("--slot",choices=q.SAME_RUN_SLOTS,default="pg_tle|17")
    for n in ("live-preflight","source-reference","sdk-receipt","isolation-receipt","out"):s.add_argument("--"+n,type=pathlib.Path,required=True)
    s.add_argument("--winflex-receipt",type=pathlib.Path)
    s.add_argument("--curl-receipt",type=pathlib.Path)
    s.add_argument("--pg-core-receipt",type=pathlib.Path)
    for flag in ("provider-reference","producer-frame","producer-approval"):s.add_argument("--"+flag,type=pathlib.Path)
    s.set_defaults(fn=make_frame)
    s=sub.add_parser("pack");s.add_argument("--expected-commit",required=True);s.add_argument("--slot",choices=q.SAME_RUN_SLOTS,default="pg_tle|17")
    for n in ("inputs","approval","output"):s.add_argument("--"+n,type=pathlib.Path,required=True)
    s.set_defaults(fn=pack)
    a=p.parse_args();a.fn(a)
if __name__=="__main__":main()
