#!/usr/bin/env python3
"""Exact seq38–41 own SQL materialization + bounded dependency witness.
No old package or approval substitute, external fallback, formal step or dispatch.
"""
import argparse,json,os,pathlib,re,subprocess,sys,time
BASE=pathlib.Path(__file__).resolve().parent
def module(name):
    import importlib.util
    p=BASE/(name+".py");s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
r=module("record16-runtime");q=r.q;b=r.b;w=r.w;prep=r.prep;ROOT=r.ROOT;META=r.META
MODE="BRIDGE_WITNESS";PASS="PASS_REPRESENTATIVE_PGFR_ANALYZE_REPORTS_AND_LOCKED_DEPENDENCIES"
RECEIPTS=r.RECEIPTS;need=r.need;raw=r.raw;put=r.put;packet=r.packet
PAIRS={"pgfr_analyze|16":((51828331539,17865103136),(51833359719,17866293131)),
       **{k.replace("pgfr_record","pgfr_analyze"):v for k,v in r.NEW_BUILD_PAIRS.items()}}
SMOKE={"bytes":2037,"sha256":"61dfcaf9f4eef011f7e3a0b14137158a616e0dcb0e7688b265483e5068abf6fe","guardBlocks":1,
 "beforeCleanup":{"bytes":1921,"sha256":"a9ee057f6aeeaf2750aba9a68a242ba2bacdded47d15678f09606f60b71e259b"},
 "cleanup":{"bytes":116,"sha256":"54451ee85748538d74f2aea4dcf6edc0148132a0f9c6404e37dcda0cb2e3dbaa"}}
INSTALL=("share/extension/pgfr_analyze.control","share/extension/pgfr_analyze--2.32.1.sql")
def contract(slot):
    need(slot in b.ANALYZE_SLOTS and slot in PAIRS,"EXACT_ANALYZE_RUNTIME_SLOT")
    record=slot.replace("pgfr_analyze","pgfr_record");c=r.runtime_contract(record);rt=b.route(slot)
    return {**c,"slot":slot,"record":record,"scope":"witness-final-pgfr-analyze-pg"+c["version"].replace(".","-")+"-dependency-bridge-v1",
      "intake":rt["mode"],"pgssVersion":{15:"1.10",16:"1.10",17:"1.11",18:"1.12"}[c["major"]]}
def plan_row(slot):
    c=contract(slot);p=w.fixed_plan();row=next(x for x in p["actions"] if x["slot_key"]==slot)
    need(row["sequence"]==b.PINS[slot]["sequence"] and row["kind"]==MODE and row["planned_scope"]==c["scope"]
      and row["depends_on_provider_slots"]==[c["cron"],c["record"]] and row["selected_SDK_edge"] is True,"EXACT_ANALYZE_BRIDGE_PLAN")
    return p,row
def receipt_check(rr,slot,head):
    c=contract(slot);need(set(rr)==set(RECEIPTS),"EXACT_ANALYZE_FRAME_RECEIPTS")
    provider=q.parse(rr["provider"]);record=q.parse(rr["record-output"])
    need(rr["provider"]==packet(provider) and rr["record-output"]==packet(record),"EXACT_RUNTIME_DESCRIPTOR_RAW_BYTES")
    # Original record-consumer descriptors are producer provenance ONLY;
    # runtime acquisition later requires a new analyze-scoped approval.
    b.verify_provider_descriptor_inputs(provider,rr["producer-frame"],rr["producer-approval"],c["record"])
    b.verify_record_descriptor_inputs(record,rr["record-frame"],rr["record-approval"],provider,c["record"])
    need(((provider["provider_run"],provider["provider_artifact_id"]),(record["producer_run"],record["producer_artifact_id"]))==PAIRS[slot],"EXACT_APPROVED_NEW_ANALYZE_PROVIDER_PAIR")
    source=q.parse(rr["source"]);notice=q.parse(rr["notice"])
    need(rr["source"]==packet(source) and rr["notice"]==packet(notice) and notice["candidateHead"]==head,"EXACT_ANALYZE_PLANNED_SOURCE_NOTICE_BYTES")
    b.notice_reference(ROOT,source,notice,slot)
    sdk=q.prior_host_receipt(q.parse(rr["sdk"]),"sdk:"+str(c["major"]));actual=sdk["actual"]
    need(actual["archive"]=={"bytes":c["bytes"],"sha256":c["sdksha"]} and actual["entryCount"]==c["entry_count"]
      and actual["selectedMemberCount"]==c["selection"]["count"] and actual["selectedMemberRosterSha256"]==c["selection"]["rosterSha256"],"ACTUAL_PRIOR_SDK_SELECTED_RECEIPT")
    q.observed_isolation(q.parse(rr["isolation"]))
    return provider,record,sdk,source
def frame(a):
    slot=a.slot;c=contract(slot);head=prep.current_head(a.expected_commit);p,row=plan_row(slot)
    live=q.parse(raw(a.live_preflight));pre=live["live_preflight_record"]
    need(live["repository"]=="pgextwin/private-prep" and live["repository_visibility"]=="private" and live["windows_x64"] is True and live["guards_independently_reviewed"] is True
      and type(live["repository_id"]) is int and pre["branch_head"]==head and pre["branch_ref"]=="refs/heads/candidate/final-296-v1"
      and all(type(pre[k]) is int and pre[k]==0 for k in ("active_or_queued_runs","secrets","variables","environments","same_head_workflow_slot_prior_runs"))
      and type(pre["branch_prior_runs"]) is int and pre["branch_prior_runs"]>=0 and pre["same_head_workflow_slot"]=={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":slot}
      and pre["attempt"]==1 and pre["candidate_not_merged_to_main"] is True and pre["guard_expected"] is True and type(pre["observed_epoch"]) is int and -60<=int(time.time())-pre["observed_epoch"]<=900,"MUSE_CURRENT_ANALYZE_PREFLIGHT")
    rr={n:raw(getattr(a,n.replace("-","_"))) for n in RECEIPTS if n not in ("source","notice")}
    source=b.planned_reference(ROOT,slot);notice={"schema":"pgextwin.final-private.notice-input-roster/v1","slot":slot,"candidateHead":head,"sourceCommit":source["sourceCommit"],"members":source["noticeInputRoster"],"actualFinalZipClosure":False,"formalBindingCount":0}
    rr.update(source=packet(source),notice=packet(notice))
    provider,record,sdk,_=receipt_check(rr,slot,head)
    rec=next(x for x in q.parse(raw(META/"effective-recipes.json"))["slots"] if x["slot_key"]==slot)
    need(rec["manifest_sha256"]==q.sha(raw(ROOT/"build"/rec["recipe_path"])) and rec["upstream_commit"]==source["sourceCommit"],"ANALYZE_CURRENT_RECIPE")
    wr=raw(ROOT/".github/workflows/single-slot-final.yml")
    m={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":slot,"scope":c["scope"],"mode":MODE,"source_intake_mode":c["intake"],
      "candidate_source_head":head,"effective_recipe_sha256":rec["effective_recipe_sha256"],"extension_upstream_commit":rec["upstream_commit"],
      "sdk":{"sha256":c["sdksha"],"bytes":c["bytes"],"entry_count":c["entry_count"],"actual_intake_receipt_sha256":q.sha(rr["sdk"]),"source":"PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET","selected_member_count":c["selection"]["count"],"selected_member_roster_sha256":c["selection"]["rosterSha256"]},
      "actual_source_archive_or_checkout_receipt_sha256":None,"planned_source_descriptor_sha256":q.sha(rr["source"]),"actual_toolchain_receipt_sha256":None,"toolchain_observation":"NO_COMPILER_RUNTIME_WITNESS","actual_notice_input_roster_sha256":q.sha(rr["notice"]),
      "host":{"windows_x64":True,"private_transport_receipt_sha256":None,"input_transport_mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT","approved_isolation_preflight_sha256":q.sha(rr["isolation"])},
      "workflow":{"repository_visibility":"private","repository_id":live["repository_id"],"repository":live["repository"],"path":".github/workflows/single-slot-final.yml","ref":pre["branch_ref"],"head":head,"reviewed_workflow_git_blob":q.blob(wr),"reviewed_workflow_raw_sha256":q.sha(wr),"verified_dispatch_input_names":["expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"],"one_slot_no_matrix":True,"guards_independently_reviewed":True,"private_output_only":True,"no_formal_finalize_sign_release":True},
      "provider_inputs":[provider,b.analyze_record_provider_projection(record,slot)],"actual_provider_descriptor_sha256":q.sha(rr["provider"]),
      "actual_record_output":record,"actual_record_output_descriptor_sha256":q.sha(rr["record-output"]),"actual_final_package":None,"live_preflight_record":pre}
    w.recipe_row(row,m)
    fr=prep.write_runtime_frame(a,p,m,rr)
    print(json.dumps({"privateFrameSha256":q.sha(fr),"slot":slot,"scope":c["scope"],"head":head,"genuineApprovalCreated":False}))
def validate(c,fr,ar,rr,capsule,slot=None):
    m=q.parse(fr);approval=q.parse(ar);slot=m["slot_key"] if slot is None else slot;rc=contract(slot)
    need(m["slot_key"]==slot,"EXACT_ANALYZE_RUN_SLOT")
    p,row=plan_row(slot);provider,record,sdk,source=receipt_check(rr,slot,c["head"])
    w.exact_numeric_frame(m,approval,row,c)
    need(m["workflow"]["repository"]==c["repo"] and m["workflow"]["repository_id"]==c["id"] and m["workflow"]["ref"]==c["ref"] and m["workflow"]["head"]==m["candidate_source_head"]==c["head"],"ANALYZE_CANDIDATE_CONTEXT")
    wr=raw(ROOT/".github/workflows/single-slot-final.yml")
    need(m["workflow"]["reviewed_workflow_git_blob"]==q.blob(wr) and m["workflow"]["reviewed_workflow_raw_sha256"]==q.sha(wr),"RUNTIME_ACTUAL_WORKFLOW_BYTES")
    need(m["provider_inputs"]==[provider,b.analyze_record_provider_projection(record,slot)] and m["actual_record_output"]==record and m["actual_provider_descriptor_sha256"]==q.sha(rr["provider"]) and m["actual_record_output_descriptor_sha256"]==q.sha(rr["record-output"])
      and m["actual_notice_input_roster_sha256"]==q.sha(rr["notice"]) and m["planned_source_descriptor_sha256"]==q.sha(rr["source"]) and m["actual_source_archive_or_checkout_receipt_sha256"] is None and m["actual_final_package"] is None
      and m["host"]["approved_isolation_preflight_sha256"]==q.sha(rr["isolation"]) and m["sdk"]["actual_intake_receipt_sha256"]==q.sha(rr["sdk"]),"ANALYZE_ACTUAL_BOUND_RECEIPT_BYTES")
    need(approval["sdk_url"]==rc["sdkurl"] and approval["sdk_sha256"]==rc["sdksha"] and approval["allow_pinned_get"] is True,"EXACT_ANALYZE_SDK_GET_APPROVAL")
    v=w.validate_single_slot_frame(p,row,MODE,m,q.sha(fr),approval,q.sha(ar))
    if capsule is not None:need(v["input_values"]["sdk_preflight"]==capsule,"EXACT_ANALYZE_APPROVAL_CAPSULE")
    w.recipe_row(row,m)
    return m,approval,v,sdk,provider,record,source,row
def pack(a):
    head=prep.current_head(a.expected_commit);fr=raw(a.inputs/"private-frame.json");ar=raw(a.approval)
    m=q.parse(fr);slot=m["slot_key"];rc=contract(slot);rr={n:raw(a.inputs/"receipts"/(n+".json")) for n in RECEIPTS}
    prep.check_winflex_sidecar(a.inputs,m)
    c={"repo":m["workflow"]["repository"],"id":m["workflow"]["repository_id"],"ref":m["workflow"]["ref"],"head":head}
    m,approval,v,*_=validate(c,fr,ar,rr,None,slot)
    e=r.envelope({"private-frame.json":fr,"approval.json":ar,**{"receipts/"+n+".json":x for n,x in rr.items()}})
    payload=packet({"expected_commit":head,"slot":slot,"mode":"runtime_witness","sdk_preflight":v["input_values"]["sdk_preflight"],"allow_pinned_get":True,"private_input_envelope":e})
    need(len(payload)<=65535,"GITHUB_WORKFLOW_INPUT_PAYLOAD_LIMIT");put(a.output,payload)
    print(json.dumps({"slot":slot,"scope":rc["scope"],"head":head,"inputBytes":len(payload),"actualApprovalSha256":q.sha(ar),"dispatchPerformed":False}))
def own_package_facts(root,up,pg,inner,slot):
    """Read only the new driver-produced package, never a historical own ZIP."""
    p,_=b.bridge_comparator(root);facts=p.closed_roster(inner,allow_dirs=True)
    own={n:facts[n] for n in INSTALL}
    expected={"LICENSE":b.pair(raw(root/"build/extensions/pgfr_analyze/licenses/LICENSE")),"NOTICE":b.pair(raw(root/"build/extensions/pgfr_analyze/licenses/NOTICE")),
      "UPSTREAM-README.md":b.pair(raw(up/"README.md")),"PGEXTWIN-README.md":b.pair(raw(root/"build/extensions/pgfr_analyze/README.md"))}
    need(set(facts)==set(INSTALL)|set(expected)|{"PACKAGE-INFO.json","PACKAGE-INFO.txt"} and all(facts[k]==v for k,v in expected.items()),"ACTUAL_ANALYZE_OWN_PACKAGE_ROSTER_AND_NOTICE")
    need(b.current_install_map(pg,own)==own,"ACTUAL_NEW_ANALYZE_INSTALLED_BYTES")
    return own,{"bytes":len(inner),"sha256":b.sha(inner),"memberCount":len(facts),"installedMembers":r.member_dict(own),"noticeMembers":r.member_dict(expected),"runtimeCertified":False,"formalBindingCount":0}
def run(a):
    out=None;work=None;c=None;started=False;cleanup=False;phase="PRIVATE_CONTEXT";worker=None;workerObservation=None;driver_failure=None
    try:
        c=module("private-context").context(a.expected_commit);slot=a.slot;rc=contract(slot);need(a.mode=="runtime_witness" and a.allow_pinned_get=="true","EXACT_ANALYZE_RUNTIME_MODE")
        token=os.environ.pop("PGEXTWIN_PROVIDER_READ_TOKEN",None)
        out=c["temp"]/("pgextwin-single-slot-final-"+c["run"]);out.mkdir(exist_ok=False)
        work=c["temp"]/("pgextwin-single-slot-work-"+c["run"]);work.mkdir(exist_ok=False)
        phase="PRIVATE_INPUT_RECEIPTS"
        ev=q.parse(raw(pathlib.Path(os.environ["GITHUB_EVENT_PATH"])));files=r.decode(ev["inputs"]["private_input_envelope"])
        fr=files["private-frame.json"];ar=files["approval.json"];rr={n:files["receipts/"+n+".json"] for n in RECEIPTS}
        m,approval,v,prior_sdk,provider,record,source,row=validate(c,fr,ar,rr,a.sdk_preflight,slot);guard_epoch=int(time.time())
        phase="ACTUAL_FIXED_SOURCE_GET"
        up,src=b.acquire_source(ROOT,work,source,slot,q.git)
        need(src["plannedSourceReferenceSha256"]==m["planned_source_descriptor_sha256"] and src["actualGitCheckoutVerified"] is True,"ACTUAL_ANALYZE_SOURCE_JOIN")
        phase="ACTUAL_SDK_GET_AND_STAGE"
        stage=module("pgport-sdk-stage").download_and_stage(work,rc["major"],True)
        need(stage["actualStaticReceipt"]["actual"]==prior_sdk["actual"] and stage["originalDeleted"] is True and stage["sdkSha256"]==rc["sdksha"],"ACTUAL_RUNTIME_SDK_STATIC_IDENTITY")
        pg=work/"pgsql";sd=b.selected_sdk_map(ROOT,pg,rc["record"]);tools=r.tool_readback(pg,rc["record"])
        phase="ACTUAL_FIXED_CRON_AND_RECORD_OUTPUTS"
        cr,co=b.fetch_provider_after_consumer_admission(ROOT,work,provider,approval,rr["producer-frame"],rr["producer-approval"],token)
        cron=b.install_cron_owned(ROOT,pg,raw(cr),provider,rc["record"]);cr.unlink();need(not cr.exists(),"OWNED_PROVIDER_ORIGINAL_DELETE");co["innerOwnedOriginalDeleted"]=True
        ri,ro=b.fetch_record_after_runtime_admission(ROOT,work,record,approval,rr["record-frame"],rr["record-approval"],provider,token)
        rec=b.install_record_owned(ROOT,pg,ri,record,rc["record"]);del ri;del token
        dep={**cron,**rec};need(len(dep)==12 and b.selected_sdk_map(ROOT,pg,rc["record"])==sd and all(not (pg/n).exists() for n in INSTALL),"FRESH_ANALYZE_OWN_DEPENDENCY_STAGE")
        ports=[x["testPort"] for x in q.parse(raw(ROOT/"build/metadata/postgresql.json"))["postgresql"] if x["major"]==rc["major"]]
        need(ports==[15432],"EXACT_DECLARED_RUNTIME_PORT");port=ports[0]
        phase="ACTUAL_NEW_ANALYZE_OWN_SQL_PACKAGE"
        fp=work/"frame.json";ap=work/"approval.json";prepared=work/"prepared.json";put(fp,fr);put(ap,ar)
        put(prepared,packet({"semanticInputs":v["input_values"],"actualFrameSha256":q.sha(fr),"actualApprovalSha256":q.sha(ar),"slot":slot,"mode":MODE,"buildMode":"INTERNAL_SQL_MATERIALIZATION","sdkRoot":str(pg),"sdkArchiveSha256":stage["sdkSha256"],"actualSdkStaticReceipt":stage["actualStaticReceipt"]["actual"],"sdkOriginalDeleted":True,
          "upstreamDir":str(up),"ownedWorkRoot":str(work),"pgPort":port,"effectiveRecipeSha256":m["effective_recipe_sha256"],"q3cControlLock":None,"q3cControlLockSha256":None,"winflexArchive":None,"pgCoreArchive":None,"curlArchive":None,
          "actualAnalyzeBridgeBuildInputs":{"provider":co,"record":ro,"providerInstalledMembers":cron,"recordInstalledMembers":rec,"selectedSdkMembers":sd},"actualFormalBindingCount":0}))
        diag=work/"diagnostic-output";diag.mkdir()
        driver=ROOT/"build/scripts/invoke-final-private-diagnostic.ps1"
        done=subprocess.run(["pwsh","-NoLogo","-NoProfile","-NonInteractive","-File",str(driver),"-SlotKey",slot,"-Mode",MODE,"-FramePath",str(fp),"-ApprovalPath",str(ap),"-PreparedInputsPath",str(prepared),"-OutputDir",str(diag)],cwd=ROOT,
          env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","SIGNING","PUBLISH"))},capture_output=True,timeout=1800)
        if done.returncode!=0:driver_failure=w.driver_failure_observation(done)
        need(done.returncode==0,"DEDICATED_DIAGNOSTIC_NOT_COMPLETE")
        _,inner=w.verify_driver_output(c,row,MODE,m,q.sha(fr),q.sha(ar),diag,internal_analyze=True)
        own,ownFacts=own_package_facts(ROOT,up,pg,inner,slot)
        capture=module("same-run-own-package-artifact");private_own_inner=inner if capture.requested(approval) else None;del inner
        need(b.current_install_map(pg,dep)==dep and b.selected_sdk_map(ROOT,pg,rc["record"])==sd,"ACTUAL_ANALYZE_PROVIDER_SDK_UNCHANGED_AFTER_BUILD")
        (diag/"unsigned-inner.zip").unlink();need(not (diag/"unsigned-inner.zip").exists(),"OWNED_ANALYZE_PACKAGE_DELETE")
        installed={**dep,**own};need(len(installed)==14,"ACTUAL_ANALYZE_RUNTIME_INSTALL_MEMBER_COUNT")
        pin=r.runtime_pin(port,dep,own,sd,rc["record"]);pin.update(smoke=SMOKE,pgssVersion=rc["pgssVersion"])
        fixed=BASE/"analyze-runtime";full=raw(fixed/"functional.sql");before=raw(fixed/"functional-before-cleanup.sql");after=raw(fixed/"functional-cleanup.sql")
        need(full==before+after and b.fact(full)=={"bytes":SMOKE["bytes"],"sha256":SMOKE["sha256"]} and b.fact(before)==SMOKE["beforeCleanup"] and b.fact(after)==SMOKE["cleanup"],"EXACT_REVIEWED_ANALYZE_RUNTIME_SQL")
        sj={"installedMembers":r.member_dict(installed),"localSdkDependency":r.member_dict(sd),"tools":tools}
        pp=work/"runtime-pin.json";sp=work/"runtime-stage.json";rp=work/"runtime-worker-receipt.json";put(pp,packet(pin));put(sp,packet(sj))
        phase="OWNED_LOCALSERVICE_RUNTIME";started=True
        done=subprocess.run(["pwsh","-NoLogo","-NoProfile","-NonInteractive","-File",str(BASE/"record16-runtime/run.ps1"),"-OwnedSdkRoot",str(pg),"-PinPath",str(pp),"-StagePath",str(sp),"-ResultPath",str(rp),"-Port",str(port),"-PgMajor",str(rc["major"]),"-WitnessKind","analyze"],cwd=ROOT,
          env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","SIGNING","PUBLISH"))},capture_output=True,timeout=750)
        need(rp.is_file(),"BOUNDED_RUNTIME_WORKER_RECEIPT_REQUIRED");worker=q.parse(w.local_read(rp))
        need(worker["repo"]==c["repo"] and worker["ref"]==c["ref"] and worker["commit"]==c["head"] and worker["run"]==c["run"] and worker["attempt"]==1 and worker["scope"]==rc["scope"],"ACTUAL_RUNTIME_WORKER_IDENTITY")
        result=worker["result"];actual=worker["stage"]
        r.WORKER_PHASES.update({"STAGED_PACKAGE_AND_PGFR_ANALYZE","REPRESENTATIVE_PGFR_ANALYZE_API","PGFR_ANALYZE_FIXED_REPORT_SQL","PGFR_ANALYZE_ORIGINAL_DROP"})
        r.WORKER_REASONS.update({"PGFR_ANALYZE_ACTUAL_REPORT_COUNTS","PGFR_ANALYZE_ORIGINAL_CLEANUP"})
        workerObservation=r.bounded_worker_observation(worker,sj,done.returncode)
        need(done.returncode==0 and result["status"]==PASS and result["normalServerStopOrNotStarted"] is True and result["cleanupSafe"] is True
          and worker["workspaceRemoved"] is True and worker["taskRemoved"] is True and worker["egressRulesRemoved"] is True and worker["formalBindingCount"]==0
          and result["actualRepresentativeSmokeRan"] is True and result["launchCount"]==1 and result["smokeExit"]==0
          and result["installedBefore"]==result["installedAfter"]==sj["installedMembers"] and result["sdkDependencyBefore"]==result["sdkDependencyAfter"]==sj["localSdkDependency"]
          and actual["runtimePortObservation"]["actualBindObserved"] is True and actual["runtimePortObservation"]["netshObserved"] is True,"ACTUAL_RUNTIME_SCOPE_AND_CLEANUP")
        phase="OWNED_OUTER_CLEANUP";module("owned-workspace-cleanup").remove_owned_workspace(work,c["temp"],c["run"],{});work=None;cleanup=True
        result["runtimeExecuted"]=True
        readback={"schema":"pgextwin.final-private-runtime-readback/v1","repo":c["repo"],"ref":c["ref"],"commit":c["head"],"run":c["run"],"attempt":1,"slot":slot,"mode":MODE,"scope":rc["scope"],"formalBindingCount":0,
          "stage":{"candidateInputManifestSha256":q.sha(fr),"candidateSourceHead":m["candidate_source_head"],"preflight":{"approvalRecordSha256":q.sha(ar),"issuedEpoch":approval["recorded_epoch"],"guardObservedEpoch":guard_epoch,"sdkPreflight":v["input_values"]["sdk_preflight"]},
          "effectiveRecipeSha256":m["effective_recipe_sha256"],"sdkSha256":rc["sdksha"],"sdkEntryCount":rc["entry_count"],"packageSha256":ownFacts["sha256"],"packageBytes":ownFacts["bytes"],"actualNewOwnPackage":ownFacts,"actualOwnPackageDeleted":True,"actualSourceCheckoutReceipt":src,
          "installedMembers":r.observed_own_members(actual,result,own),"localSdkDependency":actual["localSdkDependency"],"tools":tools,"runtimePortObservation":actual["runtimePortObservation"],"providerInputDescriptorSha256":m["actual_provider_descriptor_sha256"],"recordOutputDescriptorSha256":m["actual_record_output_descriptor_sha256"],"actualProviderReceipt":co,"actualRecordReceipt":ro},
          "result":result,"egressProbe":worker["egressProbe"],"workspaceRemoved":True,"driverWorkspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,"actualPriorOriginalsDeleted":True}
        if private_own_inner is not None:
            phase="PRIVATE_SAME_RUN_OWN_PAIR_OUTPUT";capture.emit_pair(out,private_own_inner,readback,approval)
        else:put(out/"readback.json",packet(readback))
        print("ACTUAL_ANALYZE_BOUNDED_RUNTIME_WITNESS_ONLY");return 0
    except Exception as exc:
        if work is not None and (not started or (worker is not None and worker.get("workspaceRemoved") is True and worker.get("taskRemoved") is True and worker.get("egressRulesRemoved") is True)):
            try:module("owned-workspace-cleanup").remove_owned_workspace(work,c["temp"],c["run"],{});cleanup=True
            except Exception:cleanup=False
        if out is not None:
            reason=str(exc) if isinstance(exc,ValueError) and re.fullmatch("[A-Z0-9_]{1,100}",str(exc)) else type(exc).__name__
            failure={"status":"HOLD_NOT_RUN_OR_RESULT_UNVERIFIED","phase":phase,"reason":reason,"repo":c["repo"],"commit":c["head"],"ref":c["ref"],"run":c["run"],"attempt":1,"workspaceRemoved":cleanup,"actualRuntimeCertified":False,"formalBindingCount":0}
            if worker is not None:failure["workerCleanup"]={k:worker.get(k) for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")}
            if workerObservation is not None:failure["workerObservation"]=workerObservation
            if driver_failure is not None:failure["driverFailureObservation"]=driver_failure
            if not (out/"readback.json").exists():put(out/"readback.json",packet(failure))
        print("HOLD_NOT_RUN_OR_RESULT_UNVERIFIED");return 2
def main():
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest="op",required=True)
    f=sub.add_parser("frame");f.add_argument("--expected-commit",required=True);f.add_argument("--slot",choices=b.ANALYZE_SLOTS,required=True)
    for n in ("live-preflight","out")+tuple(n for n in RECEIPTS if n not in ("source","notice")):f.add_argument("--"+n,type=pathlib.Path,required=True)
    f.add_argument("--winflex-receipt",type=pathlib.Path,help="Original host receipt (or PGEXTWIN_BRIDGE_WINFLEX_RECEIPT)")
    f.set_defaults(fn=frame)
    p=sub.add_parser("pack");p.add_argument("--expected-commit",required=True)
    for n in ("inputs","approval","output"):p.add_argument("--"+n,type=pathlib.Path,required=True)
    p.set_defaults(fn=pack)
    rr=sub.add_parser("run")
    for n in ("expected-commit","allow-pinned-get","slot","mode","sdk-preflight"):rr.add_argument("--"+n,required=True)
    rr.set_defaults(fn=run);p=a.parse_args();return p.fn(p)
if __name__=="__main__":sys.exit(main())
