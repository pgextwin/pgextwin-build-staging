#!/usr/bin/env python3
"""Fixed seq42–45 own SQL package + Policy A runtime on exact new provider bytes."""
import argparse,base64,json,os,pathlib,re,subprocess,sys,time
BASE=pathlib.Path(__file__).resolve().parent
def module(name):
    import importlib.util
    p=BASE/(name+".py");s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
r=module("record16-runtime");t=module("timeseries-inputs");q=r.q;b=r.b;w=r.w;prep=r.prep;ROOT=r.ROOT;META=r.META
MODE="BRIDGE_WITNESS";PASS="PASS_UPSTREAM_REGRESS_1_OF_3_POLICY_A"
RECEIPTS=("sdk","isolation","source","notice","cron","cron-frame","cron-approval","partman","partman-frame","partman-approval")
FIELDS={"private-frame.json","approval.json"}|{"receipts/"+n+".json" for n in RECEIPTS}
need=r.need;raw=r.raw;put=r.put;packet=r.packet
def contract(slot):return t.contract(ROOT,slot)
def plan_row(slot):
    c=contract(slot);p=w.fixed_plan();row=next(x for x in p["actions"] if x["slot_key"]==slot)
    need(row["sequence"]==c["sequence"] and row["kind"]==MODE and row["planned_scope"]==c["scope"] and row["depends_on_provider_slots"]==c["providers"] and row["selected_SDK_edge"] is False,"EXACT_TIMESERIES_POLICY_A_PLAN")
    return p,row
def receipt_check(rr,slot,head):
    c=contract(slot);need(set(rr)==set(RECEIPTS),"EXACT_TIMESERIES_FRAME_RECEIPTS")
    providers=[t.verify_provider_descriptor(ROOT,slot,q.parse(rr[n]),rr[n+"-frame"],rr[n+"-approval"]) for n in ("cron","partman")]
    need([d["provider_slot_key"] for d in providers]==c["providers"] and all(rr[n]==packet(d) for n,d in zip(("cron","partman"),providers)),"EXACT_PROVIDER_DESCRIPTOR_RAW_BYTES")
    source=q.parse(rr["source"]);notice=q.parse(rr["notice"]);t.source_reference(ROOT,slot,source)
    expected={"schema":"pgextwin.final-private.notice-input-roster/v1","slot":slot,"candidateHead":head,"sourceCommit":source["sourceCommit"],"members":source["noticeInputRoster"],"actualFinalZipClosure":False,"formalBindingCount":0}
    need(rr["source"]==packet(source) and notice==expected and rr["notice"]==packet(notice),"ACTUAL_TIMESERIES_PLANNED_SOURCE_NOTICE")
    sdk=q.prior_host_receipt(q.parse(rr["sdk"]),"sdk:"+str(c["major"]));actual=sdk["actual"]
    need(actual["archive"]=={"bytes":c["sdk"]["bytes"],"sha256":c["sdk"]["sha256"]} and actual["entryCount"]==c["sdk"]["entryCount"],"ACTUAL_PRIOR_TIMESERIES_WHOLE_SDK_RECEIPT")
    q.observed_isolation(q.parse(rr["isolation"]))
    return providers,sdk,source
def frame(a):
    slot=a.slot;c=contract(slot);head=prep.current_head(a.expected_commit);p,row=plan_row(slot)
    live=q.parse(raw(a.live_preflight));pre=live["live_preflight_record"]
    need(live["repository"]==t.REPO and live["repository_visibility"]=="private" and live["windows_x64"] is True and live["guards_independently_reviewed"] is True and type(live["repository_id"]) is int and pre["branch_head"]==head and pre["branch_ref"]==t.REF and
      all(type(pre[k]) is int and pre[k]==0 for k in ("active_or_queued_runs","secrets","variables","environments","same_head_workflow_slot_prior_runs")) and
      type(pre["branch_prior_runs"]) is int and pre["branch_prior_runs"]>=0 and pre["same_head_workflow_slot"]=={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":slot} and pre["attempt"]==1 and pre["candidate_not_merged_to_main"] is True and pre["guard_expected"] is True and type(pre["observed_epoch"]) is int and -60<=int(time.time())-pre["observed_epoch"]<=900,"MUSE_CURRENT_TIMESERIES_PREFLIGHT")
    rr={n:raw(getattr(a,n.replace("-","_"))) for n in RECEIPTS if n not in ("source","notice")}
    source=t.planned_reference(ROOT,slot);notice={"schema":"pgextwin.final-private.notice-input-roster/v1","slot":slot,"candidateHead":head,"sourceCommit":source["sourceCommit"],"members":source["noticeInputRoster"],"actualFinalZipClosure":False,"formalBindingCount":0}
    rr.update(source=packet(source),notice=packet(notice));providers,sdk,_=receipt_check(rr,slot,head)
    rec=next(x for x in q.parse(raw(META/"effective-recipes.json"))["slots"] if x["slot_key"]==slot)
    need(rec["manifest_sha256"]==q.sha(raw(ROOT/"build"/rec["recipe_path"])) and rec["upstream_commit"]==source["sourceCommit"],"TIMESERIES_CURRENT_RECIPE")
    wr=raw(ROOT/".github/workflows/single-slot-final.yml")
    m={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":slot,"scope":c["scope"],"mode":MODE,"source_intake_mode":c["intake"],
      "candidate_source_head":head,"effective_recipe_sha256":rec["effective_recipe_sha256"],"extension_upstream_commit":rec["upstream_commit"],
      "sdk":{"sha256":c["sdk"]["sha256"],"bytes":c["sdk"]["bytes"],"entry_count":c["sdk"]["entryCount"],"actual_intake_receipt_sha256":q.sha(rr["sdk"]),"source":"PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET"},
      "actual_source_archive_or_checkout_receipt_sha256":None,"planned_source_descriptor_sha256":q.sha(rr["source"]),"actual_toolchain_receipt_sha256":None,"toolchain_observation":"NO_COMPILER_RUNTIME_WITNESS","actual_notice_input_roster_sha256":q.sha(rr["notice"]),
      "host":{"windows_x64":True,"private_transport_receipt_sha256":None,"input_transport_mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT","approved_isolation_preflight_sha256":q.sha(rr["isolation"])},
      "workflow":{"repository_visibility":"private","repository_id":live["repository_id"],"repository":live["repository"],"path":".github/workflows/single-slot-final.yml","ref":pre["branch_ref"],"head":head,"reviewed_workflow_git_blob":q.blob(wr),"reviewed_workflow_raw_sha256":q.sha(wr),"verified_dispatch_input_names":["expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"],"one_slot_no_matrix":True,"guards_independently_reviewed":True,"private_output_only":True,"no_formal_finalize_sign_release":True},
      "provider_inputs":providers,"timeseries_provider_descriptor_sha256":[q.sha(rr[n]) for n in ("cron","partman")],"actual_final_package":None,"live_preflight_record":pre}
    w.recipe_row(row,m)
    fr=prep.write_runtime_frame(a,p,m,rr)
    print(json.dumps({"privateFrameSha256":q.sha(fr),"slot":slot,"scope":c["scope"],"head":head,"requiredProviderGrants":[t.grant(d) for d in providers],"genuineApprovalCreated":False}))
def validate(c,fr,ar,rr,capsule,slot=None):
    m=q.parse(fr);approval=q.parse(ar);slot=m["slot_key"] if slot is None else slot;rc=contract(slot)
    need(m["slot_key"]==slot,"EXACT_TIMESERIES_RUN_SLOT");p,row=plan_row(slot);providers,sdk,source=receipt_check(rr,slot,c["head"])
    w.exact_numeric_frame(m,approval,row,c)
    need(m["workflow"]["repository"]==c["repo"] and m["workflow"]["repository_id"]==c["id"] and m["workflow"]["ref"]==c["ref"] and m["workflow"]["head"]==m["candidate_source_head"]==c["head"],"TIMESERIES_CANDIDATE_CONTEXT")
    wr=raw(ROOT/".github/workflows/single-slot-final.yml")
    need(m["workflow"]["reviewed_workflow_git_blob"]==q.blob(wr) and m["workflow"]["reviewed_workflow_raw_sha256"]==q.sha(wr),"RUNTIME_ACTUAL_WORKFLOW_BYTES")
    need(m["provider_inputs"]==providers and m["timeseries_provider_descriptor_sha256"]==[q.sha(rr[n]) for n in ("cron","partman")] and m["actual_notice_input_roster_sha256"]==q.sha(rr["notice"]) and m["planned_source_descriptor_sha256"]==q.sha(rr["source"]) and m["actual_source_archive_or_checkout_receipt_sha256"] is None and m["actual_final_package"] is None and
      m["host"]["approved_isolation_preflight_sha256"]==q.sha(rr["isolation"]) and m["sdk"]["actual_intake_receipt_sha256"]==q.sha(rr["sdk"]) and t.approved(ROOT,slot,approval,providers),"TIMESERIES_ACTUAL_BOUND_RECEIPT_BYTES_AND_APPROVAL")
    v=w.validate_single_slot_frame(p,row,MODE,m,q.sha(fr),approval,q.sha(ar))
    if capsule is not None:need(v["input_values"]["sdk_preflight"]==capsule,"EXACT_TIMESERIES_APPROVAL_CAPSULE")
    w.recipe_row(row,m);return m,approval,v,sdk,providers,source,row
def envelope(files):
    need(set(files)==FIELDS,"EXACT_TIMESERIES_EVENT_FILES");e=q.canonical({n:base64.b64encode(v).decode("ascii") for n,v in sorted(files.items())}).decode("ascii")
    need(len(e)<=48000,"TIMESERIES_PRIVATE_EVENT_LIMIT");return e
def decode(e):
    need(type(e) is str and e.isascii() and 0<len(e)<=48000,"TIMESERIES_PRIVATE_EVENT_LIMIT")
    d=q.parse(e);need(set(d)==FIELDS,"EXACT_TIMESERIES_EVENT_FILES");out={}
    for n,v in d.items():
        need(type(v) is str and v.isascii(),"TIMESERIES_EVENT_ENCODING");x=base64.b64decode(v,validate=True)
        need(0<len(x)<=36000 and base64.b64encode(x).decode()==v and type(q.parse(x)) is dict,"TIMESERIES_EVENT_BYTES");out[n]=x
    return out
def pack(a):
    head=prep.current_head(a.expected_commit);fr=raw(a.inputs/"private-frame.json");ar=raw(a.approval);m=q.parse(fr);slot=m["slot_key"];rc=contract(slot)
    rr={n:raw(a.inputs/"receipts"/(n+".json")) for n in RECEIPTS}
    prep.check_winflex_sidecar(a.inputs,m)
    c={"repo":m["workflow"]["repository"],"id":m["workflow"]["repository_id"],"ref":m["workflow"]["ref"],"head":head}
    _,approval,v,*_=validate(c,fr,ar,rr,None,slot)
    payload=packet({"expected_commit":head,"slot":slot,"mode":"runtime_witness","sdk_preflight":v["input_values"]["sdk_preflight"],"allow_pinned_get":True,
      "private_input_envelope":envelope({"private-frame.json":fr,"approval.json":ar,**{"receipts/"+n+".json":x for n,x in rr.items()}})})
    need(len(payload)<=65535,"GITHUB_WORKFLOW_INPUT_PAYLOAD_LIMIT");put(a.output,payload)
    print(json.dumps({"slot":slot,"scope":rc["scope"],"head":head,"inputBytes":len(payload),"actualApprovalSha256":q.sha(ar),"dispatchPerformed":False}))
def tool_facts(pg,slot):
    c=contract(slot);l=t.inputs_lock(ROOT)
    # The shared exact six runtime executable pins are same SDK, not pgfr
    # dependency selection. Additional pg_regress and diff are the old Policy A pins.
    tools=r.tool_readback(pg,"pgfr_record|"+str(c["major"]));reg=c["sdk"]["regress"];p=pg/c["sdk"]["regressPath"]
    need(t.fact(t.local(p))=={"bytes":reg["bytes"],"sha256":reg["sha256"]},"EXACT_POLICY_A_SDK_REGRESS")
    tools[c["sdk"]["regressPath"]]=t.fact(t.local(p))
    lp=t.local(pg/"bin/libpq.dll");pe=int.from_bytes(lp[0x3c:0x40],"little")
    need(lp[:2]==b"MZ" and lp[pe:pe+6]==b"PE\0\0\x64\x86","ACTUAL_POLICY_A_SAME_SDK_LIBPQ")
    libpq=t.fact(lp);tools["bin/libpq.dll"]={**libpq,"machine":"AMD64"}
    diff=l["gitDiff"];df=t.local(pathlib.Path(diff["path"]));need(t.pair(df)==[diff["bytes"],diff["sha256"]],"EXACT_POLICY_A_DIFF")
    tools["git-diff"]=t.fact(df)
    return tools,libpq
def runtime_pin(slot,port,installed,tools,m):
    c=contract(slot);l=t.inputs_lock(ROOT)
    return {"pgMajor":c["major"],"pgVersion":c["version"],"serverVersionNum":str(c["major"]*10000+int(c["version"].split(".")[1])),"pgPort":port,
       "sdkToolFacts":tools,"sdk":{"sha256":c["sdk"]["sha256"],"derivedLibpq":{"pinOrigin":"DERIVED_FROM_EXACT_WHOLE_SDK_ARCHIVE_AND_RECHECKED"}},
       "install":sorted(installed),"innerMembers":r.member_dict(installed),"regressPath":c["sdk"]["regressPath"],"gitDiff":l["gitDiff"],"runnerLocaleFixPostimage":l["runnerBlob"],
       "upstream":{"commit":c["source_commit"]},"suite":{"order":l["order"],"runOrder":l["runOrder"],"skip":l["skip"],"declaredRegressOpts":l["declaredRegressOpts"],"members":l["suite"]},"actualEffectiveRecipeSha256":m["effective_recipe_sha256"]}
def run(a):
    out=None;work=None;c=None;started=False;cleanup=False;phase="PRIVATE_CONTEXT";worker=None;driver_failure=None
    try:
        c=module("private-context").context(a.expected_commit);slot=a.slot;rc=contract(slot);need(a.mode=="runtime_witness" and a.allow_pinned_get=="true","EXACT_TIMESERIES_RUNTIME_MODE")
        token=os.environ.pop("PGEXTWIN_PROVIDER_READ_TOKEN",None);out=c["temp"]/("pgextwin-single-slot-final-"+c["run"]);out.mkdir(exist_ok=False)
        work=c["temp"]/("pgextwin-single-slot-work-"+c["run"]);work.mkdir(exist_ok=False)
        phase="PRIVATE_INPUT_RECEIPTS";ev=q.parse(raw(pathlib.Path(os.environ["GITHUB_EVENT_PATH"])));files=decode(ev["inputs"]["private_input_envelope"])
        fr=files["private-frame.json"];ar=files["approval.json"];rr={n:files["receipts/"+n+".json"] for n in RECEIPTS}
        m,approval,v,prior_sdk,providers,source,row=validate(c,fr,ar,rr,a.sdk_preflight,slot);guard_epoch=int(time.time())
        phase="ACTUAL_FIXED_SOURCE_GET";up,src=t.acquire_source(ROOT,slot,work,source,approval,providers)
        need(src["plannedSourceReferenceSha256"]==m["planned_source_descriptor_sha256"] and src["actualGitCheckoutVerified"] is True,"ACTUAL_TIMESERIES_SOURCE_JOIN")
        phase="ACTUAL_SDK_GET_AND_STAGE";stage=module("pgport-sdk-stage").download_and_stage(work,rc["major"],True)
        need(stage["actualStaticReceipt"]["actual"]==prior_sdk["actual"] and stage["originalDeleted"] is True and stage["sdkSha256"]==rc["sdk"]["sha256"],"ACTUAL_RUNTIME_SDK_STATIC_IDENTITY")
        pg=work/"pgsql";tools,libpq=tool_facts(pg,slot)
        phase="ACTUAL_FIXED_CRON_AND_PARTMAN_OUTPUTS";dep=[];receipts=[]
        for n,d in zip(("cron","partman"),providers):
            inner,obs=t.acquire_provider(ROOT,slot,work,d,rr[n+"-frame"],rr[n+"-approval"],approval,providers,token)
            dep.append(t.install_provider(ROOT,slot,pg,inner,d));del inner;receipts.append(obs)
        del token
        all_dep={**dep[0],**dep[1]};need(len(all_dep)==114 and tool_facts(pg,slot)==(tools,libpq) and all(not (pg/n).exists() for n in src["actualInstallSourceMembers"]),"FRESH_TIMESERIES_OWN_DEPENDENCY_STAGE")
        ports=[x["testPort"] for x in q.parse(raw(ROOT/"build/metadata/postgresql.json"))["postgresql"] if x["major"]==rc["major"]]
        need(ports==[15432],"EXACT_DECLARED_RUNTIME_PORT");port=ports[0]
        phase="ACTUAL_NEW_TIMESERIES_OWN_SQL_PACKAGE"
        fp=work/"frame.json";ap=work/"approval.json";prepared=work/"prepared.json";put(fp,fr);put(ap,ar)
        put(prepared,packet({"semanticInputs":v["input_values"],"actualFrameSha256":q.sha(fr),"actualApprovalSha256":q.sha(ar),"slot":slot,"mode":MODE,"buildMode":"INTERNAL_SQL_MATERIALIZATION","sdkRoot":str(pg),"sdkArchiveSha256":stage["sdkSha256"],"actualSdkStaticReceipt":stage["actualStaticReceipt"]["actual"],"sdkOriginalDeleted":True,
          "upstreamDir":str(up),"ownedWorkRoot":str(work),"pgPort":port,"effectiveRecipeSha256":m["effective_recipe_sha256"],"q3cControlLock":None,"q3cControlLockSha256":None,"winflexArchive":None,"pgCoreArchive":None,"curlArchive":None,
          "actualTimeseriesBridgeBuildInputs":{"providers":receipts,"cronInstalledMembers":dep[0],"partmanInstalledMembers":dep[1]},"actualFormalBindingCount":0}))
        diag=work/"diagnostic-output";diag.mkdir();driver=ROOT/"build/scripts/invoke-final-private-diagnostic.ps1"
        env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ("TOKEN","SECRET","PASSWORD","SIGNING","PUBLISH"))}
        done=subprocess.run(["pwsh","-NoLogo","-NoProfile","-NonInteractive","-File",str(driver),"-SlotKey",slot,"-Mode",MODE,"-FramePath",str(fp),"-ApprovalPath",str(ap),"-PreparedInputsPath",str(prepared),"-OutputDir",str(diag)],cwd=ROOT,env=env,capture_output=True,timeout=1800)
        if done.returncode!=0:driver_failure=w.driver_failure_observation(done)
        need(done.returncode==0,"DEDICATED_DIAGNOSTIC_NOT_COMPLETE")
        _,inner=w.verify_driver_output(c,row,MODE,m,q.sha(fr),q.sha(ar),diag,internal_timeseries=True)
        own=t.compare_own(ROOT,slot,inner,src)
        capture=module("same-run-own-package-artifact");private_own_inner=inner if capture.requested(approval) else None;del inner
        own_map={n:[x["bytes"],x["sha256"]] for n,x in own["actualInstallMembers"].items()}
        need(b.current_install_map(pg,own_map)==own_map and b.current_install_map(pg,all_dep)==all_dep and tool_facts(pg,slot)==(tools,libpq),"ACTUAL_NEW_TIMESERIES_INSTALL_AND_PROVIDERS")
        (diag/"unsigned-inner.zip").unlink();need(not (diag/"unsigned-inner.zip").exists(),"OWNED_TIMESERIES_PACKAGE_DELETE")
        installed={**all_dep,**own_map};need(len(installed)==125,"ACTUAL_125_INSTALLED_MEMBERS")
        pin=runtime_pin(slot,port,installed,tools,m)
        sj={"installedMembers":r.member_dict(installed),"tools":tools,"sdkSha256":rc["sdk"]["sha256"],"derivedLibpqPinOrigin":"DERIVED_FROM_EXACT_WHOLE_SDK_ARCHIVE_AND_RECHECKED","derivedLibpqZipMember":libpq}
        pp=work/"runtime-pin.json";sp=work/"runtime-stage.json";rp=work/"runtime-worker-receipt.json";put(pp,packet(pin));put(sp,packet(sj))
        phase="OWNED_LOCALSERVICE_RUNTIME";started=True
        done=subprocess.run(["pwsh","-NoLogo","-NoProfile","-NonInteractive","-File",str(BASE/"record16-runtime/run.ps1"),"-OwnedSdkRoot",str(pg),"-PinPath",str(pp),"-StagePath",str(sp),"-ResultPath",str(rp),"-Port",str(port),"-PgMajor",str(rc["major"]),"-WitnessKind","timeseries","-FixtureRoot",str(up)],cwd=ROOT,env=env,capture_output=True,timeout=750)
        need(rp.is_file(),"BOUNDED_RUNTIME_WORKER_RECEIPT_REQUIRED");worker=q.parse(w.local_read(rp));result=worker["result"];actual=worker["stage"]
        need(worker["repo"]==c["repo"] and worker["ref"]==c["ref"] and worker["commit"]==c["head"] and worker["run"]==c["run"] and worker["attempt"]==1 and worker["scope"]==rc["scope"],"ACTUAL_TIMESERIES_WORKER_IDENTITY")
        rr0=result["runnerResult"];l=t.inputs_lock(ROOT)
        need(done.returncode==0 and result["status"]==PASS and result["normalServerStopOrNotStarted"] is True and result["cleanupSafe"] is True and all(worker[k] is True for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")) and worker["formalBindingCount"]==0 and
          result["actualSuiteRan"] is True and result["launchCount"]==1 and result["suiteExit"]==0 and result["declaredCases"]==3 and result["matchedCases"]==1 and result["upstreamFullSuiteRan"] is False and rr0["status"]=="PASS_REVIEWED_SCOPE" and rr0["executed"]==rr0["passed"]==1 and rr0["observedOutputs"]==["basic_usage"] and rr0["skipReasons"]==l["skip"] and result["installedBefore"]==result["installedAfter"]==sj["installedMembers"] and result["libpqSha256"]==result["libpqSha256After"]==libpq["sha256"] and result["sdkToolsBefore"]==result["sdkToolsAfter"]==tools and result["cronModuleBefore"]==result["cronModuleAfter"] and result["actualEffectiveRecipeSha256"]==m["effective_recipe_sha256"] and actual["runtimePortObservation"]["actualBindObserved"] is True and actual["runtimePortObservation"]["netshObserved"] is True,"ACTUAL_TIMESERIES_POLICY_A_SCOPE_AND_CLEANUP")
        observed=result["moduleBefore"]
        need(result["moduleWitnessScope"]=="DEDICATED_POLICY_A_API_BACKEND"
          and result["backendPid"]==observed["pid"]!=result["cluster"]["postmasterPid"]
          and observed==result["moduleAfter"] and observed["moduleSha256"]==installed["lib/pg_cron.dll"][1]
          and observed["sid"]=="S-1-5-19" and observed["localServiceNonElevated"] is True,
          "TIMESERIES_API_BACKEND_WITNESS")
        phase="OWNED_OUTER_CLEANUP";module("owned-workspace-cleanup").remove_owned_workspace(work,c["temp"],c["run"],{});work=None;cleanup=True
        result["runtimeExecuted"]=True
        readback={"schema":"pgextwin.final-private-runtime-readback/v1","repo":c["repo"],"ref":c["ref"],"commit":c["head"],"run":c["run"],"attempt":1,"slot":slot,"mode":MODE,"scope":rc["scope"],"formalBindingCount":0,"stage":{"candidateInputManifestSha256":q.sha(fr),"candidateSourceHead":m["candidate_source_head"],"preflight":{"approvalRecordSha256":q.sha(ar),"issuedEpoch":approval["recorded_epoch"],"guardObservedEpoch":guard_epoch,"sdkPreflight":v["input_values"]["sdk_preflight"]},
          "effectiveRecipeSha256":m["effective_recipe_sha256"],"sdkSha256":rc["sdk"]["sha256"],"sdkEntryCount":rc["sdk"]["entryCount"],"packageSha256":own["actualInnerSha256"],"packageBytes":own["actualInnerBytes"],"actualNewOwnPackage":own,"actualOwnPackageDeleted":True,"actualSourceCheckoutReceipt":src,"installedMembers":r.observed_own_members(actual,result,own_map),"providerReceipts":receipts,"providerDescriptorSha256":m["timeseries_provider_descriptor_sha256"],"tools":tools,"derivedLibpqZipMember":libpq,"runtimePortObservation":actual["runtimePortObservation"]},"result":result,"egressProbe":worker["egressProbe"],"workspaceRemoved":True,"driverWorkspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,"actualPriorOriginalsDeleted":True}
        if private_own_inner is not None:
            phase="PRIVATE_SAME_RUN_OWN_PAIR_OUTPUT";capture.emit_pair(out,private_own_inner,readback,approval)
        else:put(out/"readback.json",packet(readback))
        print("ACTUAL_TIMESERIES_POLICY_A_RUNTIME_WITNESS_ONLY");return 0
    except Exception as exc:
        if work is not None and (not started or (worker is not None and all(worker.get(k) is True for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")))):
            try:module("owned-workspace-cleanup").remove_owned_workspace(work,c["temp"],c["run"],{});cleanup=True
            except Exception:cleanup=False
        if out is not None:
            reason=str(exc) if isinstance(exc,ValueError) and re.fullmatch("[A-Z0-9_]{1,100}",str(exc)) else type(exc).__name__
            failure={"status":"HOLD_NOT_RUN_OR_RESULT_UNVERIFIED","phase":phase,"reason":reason,"repo":c["repo"],"commit":c["head"],"ref":c["ref"],"run":c["run"],"attempt":1,"workspaceRemoved":cleanup,"actualRuntimeCertified":False,"formalBindingCount":0}
            if worker is not None:
                failure["workerCleanup"]={k:worker.get(k) for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")}
                res=worker.get("result",{});failure["workerObservation"]={k:res.get(k) for k in ("status","phase","reasonCode","suiteExit","declaredCases","matchedCases","cleanupSafe") if type(res.get(k)) in (bool,int,type(None)) or type(res.get(k)) is str and re.fullmatch("[A-Z0-9_]{1,100}",res[k])}
            if driver_failure is not None:failure["driverFailureObservation"]=driver_failure
            if not (out/"readback.json").exists():put(out/"readback.json",packet(failure))
        print("HOLD_NOT_RUN_OR_RESULT_UNVERIFIED");return 2
def main():
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest="op",required=True)
    f=sub.add_parser("frame");f.add_argument("--expected-commit",required=True);f.add_argument("--slot",choices=t.SLOTS,required=True)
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
