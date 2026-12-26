#!/usr/bin/env python3
"""Fixed seq24–28 same-new-package runtime, exact prior 3/3 and #668 hook."""
import argparse,base64,json,os,pathlib,re,subprocess,sys,time
BASE=pathlib.Path(__file__).resolve().parent
def mod(n):
    import importlib.util
    p=BASE/(n+".py");s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
r=mod("record16-runtime");t=mod("roaring-runtime-inputs");q=r.q;b=r.b;w=r.w;prep=r.prep;ROOT=r.ROOT;META=r.META
MODE="BOUNDED_RUNTIME_WITNESS";PASS="PASS_UPSTREAM_REGRESS_3_OF_3_AND_OWNED_LOADED_MODULE_WITNESS"
RECEIPTS=("sdk","isolation","source","notice","producer-output","producer-frame","producer-approval")
FIELDS={"private-frame.json","approval.json"}|{"receipts/"+n+".json" for n in RECEIPTS}
need=r.need;raw=r.raw;put=r.put;packet=r.packet
def contract(slot):return t.contract(ROOT,slot)
def row(slot):
    c=contract(slot);p=w.fixed_plan();rr=next(x for x in p["actions"] if x["slot_key"]==slot)
    need(rr["sequence"]==24+list(t.SLOTS).index(slot) and rr["planned_runtime_scope"]==c["scope"] and rr["depends_on_provider_slots"]==[] and rr["selected_SDK_edge"] is False,"EXACT_ROARING_RUNTIME_PLAN")
    return p,rr
def receipt_check(rr,slot):
    c=contract(slot);need(set(rr)==set(RECEIPTS),"EXACT_ROARING_RUNTIME_RECEIPTS");d=q.parse(rr["producer-output"])
    t.verify_descriptor(ROOT,slot,d,rr["producer-frame"],rr["producer-approval"])
    need(rr["producer-output"]==packet(d) and rr["source"]==packet(d["prior_source_checkout_receipt"]) and q.sha(rr["source"])==d["prior_source_checkout_receipt_sha256"] and q.sha(rr["notice"])==d["notice_input_roster_sha256"],"ACTUAL_ROARING_BUILD_SOURCE_NOTICE_RECEIPTS")
    sdk=q.prior_host_receipt(q.parse(rr["sdk"]),"sdk:"+str(c["major"]));o=sdk["actual"]
    need(o["archive"]=={"bytes":c["sdk"]["bytes"],"sha256":c["sdk"]["sha256"]} and o["entryCount"]==c["sdk"]["entryCount"],"ACTUAL_PRIOR_ROARING_WHOLE_SDK_RECEIPT")
    q.observed_isolation(q.parse(rr["isolation"]));t.fixtures(ROOT);return d,sdk
def frame(a):
    slot=a.slot;c=contract(slot);head=prep.current_head(a.expected_commit);p,rr=row(slot);live=q.parse(raw(a.live_preflight));pre=live["live_preflight_record"]
    need(live["repository"]==t.REPO and live["repository_visibility"]=="private" and live["windows_x64"] is True and live["guards_independently_reviewed"] is True and type(live["repository_id"]) is int and pre["branch_head"]==head and pre["branch_ref"]==t.REF and all(type(pre[k]) is int and pre[k]==0 for k in ("active_or_queued_runs","secrets","variables","environments","same_head_workflow_slot_prior_runs")) and type(pre["branch_prior_runs"]) is int and pre["branch_prior_runs"]>=0 and pre["same_head_workflow_slot"]=={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":slot} and pre["attempt"]==1 and pre["candidate_not_merged_to_main"] is True and pre["guard_expected"] is True and type(pre["observed_epoch"]) is int and -60<=int(time.time())-pre["observed_epoch"]<=900,"MUSE_CURRENT_ROARING_PREFLIGHT")
    recs={n:raw(getattr(a,n.replace("-","_"))) for n in RECEIPTS if n!="source"};d=q.parse(recs["producer-output"]);recs["source"]=packet(d["prior_source_checkout_receipt"])
    d,sdk=receipt_check(recs,slot)
    rec=next(x for x in q.parse(raw(META/"effective-recipes.json"))["slots"] if x["slot_key"]==slot);need(rec["manifest_sha256"]==q.sha(raw(ROOT/"build"/rec["recipe_path"])) and rec["upstream_commit"]==c["sourceCommit"],"ROARING_CURRENT_RUNTIME_RECIPE")
    wr=raw(ROOT/".github/workflows/single-slot-final.yml")
    m={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":slot,"scope":c["scope"],"mode":MODE,"source_intake_mode":c["intake"],"candidate_source_head":head,"effective_recipe_sha256":rec["effective_recipe_sha256"],"extension_upstream_commit":rec["upstream_commit"],
       "sdk":{"sha256":c["sdk"]["sha256"],"bytes":c["sdk"]["bytes"],"entry_count":c["sdk"]["entryCount"],"actual_intake_receipt_sha256":q.sha(recs["sdk"]),"source":"PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET"},
       "actual_source_archive_or_checkout_receipt_sha256":q.sha(recs["source"]),"actual_toolchain_receipt_sha256":None,"toolchain_observation":"NO_COMPILER_RUNTIME_WITNESS","actual_notice_input_roster_sha256":q.sha(recs["notice"]),
       "host":{"windows_x64":True,"private_transport_receipt_sha256":None,"input_transport_mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT","approved_isolation_preflight_sha256":q.sha(recs["isolation"])},
       "workflow":{"repository_visibility":"private","repository_id":live["repository_id"],"repository":live["repository"],"path":".github/workflows/single-slot-final.yml","ref":pre["branch_ref"],"head":head,"reviewed_workflow_git_blob":q.blob(wr),"reviewed_workflow_raw_sha256":q.sha(wr),"verified_dispatch_input_names":["expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"],"one_slot_no_matrix":True,"guards_independently_reviewed":True,"private_output_only":True,"no_formal_finalize_sign_release":True},
       "provider_inputs":[],"actual_final_package":d,"actual_roaring_output_descriptor_sha256":q.sha(recs["producer-output"]),"live_preflight_record":pre}
    w.recipe_row(rr,m);a.out.mkdir(exist_ok=False);(a.out/"receipts").mkdir()
    for n,v in recs.items():put(a.out/"receipts"/(n+".json"),v)
    fr=packet(m);put(a.out/"private-frame.json",fr)
    print(json.dumps({"privateFrameSha256":q.sha(fr),"slot":slot,"scope":c["scope"],"head":head,"requiredArtifactGrant":t.grant(d),"genuineApprovalCreated":False}))
def validate(c,fr,ar,rr,capsule,slot=None):
    m=q.parse(fr);a=q.parse(ar);slot=m["slot_key"] if slot is None else slot;rc=contract(slot);p,rr0=row(slot)
    need(m["slot_key"]==slot,"EXACT_ROARING_RUNTIME_RUN_SLOT");d,sdk=receipt_check(rr,slot)
    w.exact_numeric_frame(m,a,rr0,c)
    need(m["workflow"]["repository"]==c["repo"] and m["workflow"]["repository_id"]==c["id"] and m["workflow"]["ref"]==c["ref"] and m["workflow"]["head"]==m["candidate_source_head"]==c["head"],"ROARING_RUNTIME_CANDIDATE_CONTEXT")
    wr=raw(ROOT/".github/workflows/single-slot-final.yml")
    need(m["workflow"]["reviewed_workflow_git_blob"]==q.blob(wr) and m["workflow"]["reviewed_workflow_raw_sha256"]==q.sha(wr),"RUNTIME_ACTUAL_WORKFLOW_BYTES")
    need(m["provider_inputs"]==[] and m["actual_final_package"]==d and m["actual_roaring_output_descriptor_sha256"]==q.sha(rr["producer-output"]) and m["actual_notice_input_roster_sha256"]==q.sha(rr["notice"]) and m["actual_source_archive_or_checkout_receipt_sha256"]==q.sha(rr["source"]) and m["host"]["approved_isolation_preflight_sha256"]==q.sha(rr["isolation"]) and m["sdk"]["actual_intake_receipt_sha256"]==q.sha(rr["sdk"]) and t.approved(ROOT,slot,a,d),"ROARING_ACTUAL_BOUND_RECEIPT_BYTES_AND_APPROVAL")
    v=w.validate_single_slot_frame(p,rr0,MODE,m,q.sha(fr),a,q.sha(ar))
    if capsule is not None:need(v["input_values"]["sdk_preflight"]==capsule,"EXACT_ROARING_RUNTIME_APPROVAL_CAPSULE")
    w.recipe_row(rr0,m);return m,a,v,sdk,d
def envelope(files):
    need(set(files)==FIELDS,"EXACT_ROARING_RUNTIME_FILES");e=q.canonical({n:base64.b64encode(v).decode("ascii") for n,v in sorted(files.items())}).decode("ascii")
    need(len(e)<=48000,"ROARING_RUNTIME_EVENT_LIMIT");return e
def decode(e):
    need(type(e) is str and e.isascii() and 0<len(e)<=48000,"ROARING_RUNTIME_EVENT_LIMIT")
    d=q.parse(e);need(set(d)==FIELDS,"EXACT_ROARING_RUNTIME_FILES");out={}
    for n,v in d.items():
        need(type(v) is str and v.isascii(),"ROARING_RUNTIME_EVENT_ENCODING");x=base64.b64decode(v,validate=True)
        need(0<len(x)<=36000 and base64.b64encode(x).decode()==v and type(q.parse(x)) is dict,"ROARING_RUNTIME_EVENT_BYTES");out[n]=x
    return out
def pack(a):
    head=prep.current_head(a.expected_commit);fr=raw(a.inputs/"private-frame.json");ar=raw(a.approval);m=q.parse(fr);slot=m["slot_key"];rr={n:raw(a.inputs/"receipts"/(n+".json")) for n in RECEIPTS};c={"repo":m["workflow"]["repository"],"id":m["workflow"]["repository_id"],"ref":m["workflow"]["ref"],"head":head}
    _,_,v,*_=validate(c,fr,ar,rr,None,slot)
    payload=packet({"expected_commit":head,"slot":slot,"mode":"runtime_witness","sdk_preflight":v["input_values"]["sdk_preflight"],"allow_pinned_get":True,"private_input_envelope":envelope({"private-frame.json":fr,"approval.json":ar,**{"receipts/"+n+".json":x for n,x in rr.items()}})})
    need(len(payload)<=65535,"GITHUB_WORKFLOW_INPUT_PAYLOAD_LIMIT");put(a.output,payload);print(json.dumps({"slot":slot,"head":head,"scope":contract(slot)["scope"],"actualApprovalSha256":q.sha(ar),"dispatchPerformed":False}))
def tool_facts(pg,slot):
    c=contract(slot);l=t.lock(ROOT);got={}
    for n,x in c["sdk"]["tools"].items():
        v=t.local(pg/n);need(t.fact(v)=={"bytes":x["bytes"],"sha256":x["sha256"]} and v[:2]==b"MZ","EXACT_ROARING_SDK_TOOL_BYTES")
        pe=int.from_bytes(v[0x3c:0x40],"little");need(v[pe:pe+6]==b"PE\0\0\x64\x86","EXACT_ROARING_SDK_AMD64_TOOL")
        got[n]={**t.fact(v),"machine":"AMD64"}
    lp=t.local(pg/"bin/libpq.dll");pe=int.from_bytes(lp[0x3c:0x40],"little")
    need(lp[:2]==b"MZ" and lp[pe:pe+6]==b"PE\0\0\x64\x86","ACTUAL_ROARING_SAME_SDK_LIBPQ")
    libpq=t.fact(lp);got["bin/libpq.dll"]={**libpq,"machine":"AMD64"};df=t.local(pathlib.Path(l["gitDiff"]["path"]))
    need(t.fact(df)=={"bytes":l["gitDiff"]["bytes"],"sha256":l["gitDiff"]["sha256"]},"EXACT_ROARING_DIFF");got["git-diff"]=t.fact(df);return got,libpq
def pin(slot,port,installed,tools,m,d):
    c=contract(slot);l=t.lock(ROOT)
    return {"pgMajor":c["major"],"pgVersion":c["pgVersion"],"serverVersionNum":c["serverVersionNum"],"pgPort":port,"sdkToolFacts":tools,"sdk":{"sha256":c["sdk"]["sha256"],"derivedLibpq":c["sdk"]["derivedLibpq"]},"install":sorted(installed),"innerMembers":r.member_dict(installed),"regressPath":c["regressPath"],"gitDiff":l["gitDiff"],"runnerLocaleFixPostimage":l["runnerLocaleFixPostimage"],"upstream":{"commit":c["sourceCommit"]},"suite":l["suite"],"actualEffectiveRecipeSha256":m["effective_recipe_sha256"],"producerEffectiveRecipeSha256":d["producer_effective_recipe_sha256"]}
def run(a):
    out=None;work=None;c=None;started=False;cleanup=False;phase="PRIVATE_CONTEXT";worker=None
    try:
        c=mod("private-context").context(a.expected_commit);slot=a.slot;rc=contract(slot);need(a.mode=="runtime_witness" and a.allow_pinned_get=="true","EXACT_ROARING_RUNTIME_MODE")
        token=os.environ.pop("PGEXTWIN_PROVIDER_READ_TOKEN",None);out=c["temp"]/("pgextwin-single-slot-final-"+c["run"]);out.mkdir(exist_ok=False);work=c["temp"]/("pgextwin-single-slot-work-"+c["run"]);work.mkdir(exist_ok=False)
        phase="PRIVATE_INPUT_RECEIPTS";ev=q.parse(raw(pathlib.Path(os.environ["GITHUB_EVENT_PATH"])));files=decode(ev["inputs"]["private_input_envelope"]);fr=files["private-frame.json"];ar=files["approval.json"];rr={n:files["receipts/"+n+".json"] for n in RECEIPTS}
        m,approval,v,prior_sdk,d=validate(c,fr,ar,rr,a.sdk_preflight,slot);guard_epoch=int(time.time())
        phase="ACTUAL_SDK_GET_AND_STAGE";stage=mod("pgport-sdk-stage").download_and_stage(work,rc["major"],True);need(stage["actualStaticReceipt"]["actual"]==prior_sdk["actual"] and stage["originalDeleted"] is True and stage["sdkSha256"]==rc["sdk"]["sha256"],"ACTUAL_RUNTIME_SDK_STATIC_IDENTITY")
        pg=work/"pgsql";tools,libpq=tool_facts(pg,slot)
        phase="ACTUAL_FIXED_ROARING_NEW_BUILD_OUTPUT";inner,obs=t.acquire(ROOT,slot,work,d,rr["producer-frame"],rr["producer-approval"],approval,token);del token
        installed=t.install(ROOT,pg,slot,inner,d);del inner;need(len(installed)==12 and tool_facts(pg,slot)==(tools,libpq),"ACTUAL_ROARING_INSTALLED_SDK_UNCHANGED")
        ports=[x["testPort"] for x in q.parse(raw(ROOT/"build/metadata/postgresql.json"))["postgresql"] if x["major"]==rc["major"]];need(ports==[15432],"EXACT_DECLARED_RUNTIME_PORT");port=ports[0]
        sj={"installedMembers":r.member_dict(installed),"tools":tools,"sdkSha256":rc["sdk"]["sha256"],"derivedLibpqPinOrigin":"DERIVED_FROM_EXACT_WHOLE_SDK_ARCHIVE_AND_RECHECKED","derivedLibpqZipMember":libpq}
        pp=work/"runtime-pin.json";sp=work/"runtime-stage.json";rp=work/"runtime-worker-receipt.json";put(pp,packet(pin(slot,port,installed,tools,m,d)));put(sp,packet(sj));env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ("TOKEN","SECRET","PASSWORD","SIGNING","PUBLISH"))}
        phase="OWNED_LOCALSERVICE_RUNTIME";started=True
        done=subprocess.run(["pwsh","-NoLogo","-NoProfile","-NonInteractive","-File",str(BASE/"record16-runtime/run.ps1"),"-OwnedSdkRoot",str(pg),"-PinPath",str(pp),"-StagePath",str(sp),"-ResultPath",str(rp),"-Port",str(port),"-PgMajor",str(rc["major"]),"-WitnessKind","roaring"],cwd=ROOT,env=env,capture_output=True,timeout=750)
        need(rp.is_file(),"BOUNDED_RUNTIME_WORKER_RECEIPT_REQUIRED");worker=q.parse(w.local_read(rp));result=worker["result"];actual=worker["stage"]
        need(worker["repo"]==c["repo"] and worker["ref"]==c["ref"] and worker["commit"]==c["head"] and worker["run"]==c["run"] and worker["attempt"]==1 and worker["scope"]==rc["scope"],"ACTUAL_ROARING_WORKER_IDENTITY")
        rr0=result["runnerResult"];hook=result["loadedModuleWitness"];dll=sj["installedMembers"]["lib/roaringbitmap.dll"];module=hook["backendModuleBefore"]
        need(done.returncode==0 and result["status"]==PASS and result["normalServerStopOrNotStarted"] is True and result["cleanupSafe"] is True and all(worker[k] is True for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")) and worker["formalBindingCount"]==0 and result["actualSuiteRan"] is True and result["launchCount"]==1 and result["suiteExit"]==0 and result["declaredCases"]==result["matchedCases"]==3 and result["upstreamFullSuiteRan"] is True and rr0["status"]=="PASS_REVIEWED_SCOPE" and rr0["executed"]==rr0["passed"]==3 and rr0["skipReasons"]=={} and rr0["observedOutputs"]==t.lock(ROOT)["suite"]["order"] and result["ownedDatabaseRemoved"] is True and hook["status"]=="PASS_BOUNDED_OWNED_LOADED_MODULE_WITNESS_ONLY" and hook["sameBackend"] is True and hook["normalSessionExit"] is True and module==hook["backendModuleAfter"] and module["moduleSha256"]==dll["sha256"] and module["moduleBytes"]==dll["bytes"] and module["moduleRelativePath"]=="lib/roaringbitmap.dll" and result["installedBefore"]==result["installedAfter"]==sj["installedMembers"] and result["libpqSha256"]==result["libpqSha256After"]==libpq["sha256"] and result["sdkToolsBefore"]==result["sdkToolsAfter"]==tools and result["actualEffectiveRecipeSha256"]==m["effective_recipe_sha256"] and result["producerEffectiveRecipeSha256"]==d["producer_effective_recipe_sha256"] and actual["runtimePortObservation"]["actualBindObserved"] is True and actual["runtimePortObservation"]["netshObserved"] is True,"ACTUAL_ROARING_SAME_NEW_PACKAGE_WITNESS_AND_CLEANUP")
        phase="OWNED_OUTER_CLEANUP";mod("owned-workspace-cleanup").remove_owned_workspace(work,c["temp"],c["run"],{});work=None;cleanup=True
        result["runtimeExecuted"]=True
        report={"schema":"pgextwin.final-private-runtime-readback/v1","repo":c["repo"],"ref":c["ref"],"commit":c["head"],"run":c["run"],"attempt":1,"slot":slot,"mode":MODE,"scope":rc["scope"],"formalBindingCount":0,"stage":{"candidateInputManifestSha256":q.sha(fr),"candidateSourceHead":m["candidate_source_head"],"preflight":{"approvalRecordSha256":q.sha(ar),"issuedEpoch":approval["recorded_epoch"],"guardObservedEpoch":guard_epoch,"sdkPreflight":v["input_values"]["sdk_preflight"]},"effectiveRecipeSha256":m["effective_recipe_sha256"],"producerEffectiveRecipeSha256":d["producer_effective_recipe_sha256"],"sdkSha256":rc["sdk"]["sha256"],"sdkEntryCount":rc["sdk"]["entryCount"],"packageSha256":d["actual_inner_sha256"],"packageBytes":d["actual_inner_bytes"],"actualNewOwnPackage":d,"actualOwnPackageDeleted":True,"actualPackageReceipt":obs,"actualSourceCheckoutReceipt":d["prior_source_checkout_receipt"],"installedMembers":actual["installedMembers"],"tools":tools,"runtimePortObservation":actual["runtimePortObservation"]},"result":result,"egressProbe":worker["egressProbe"],"workspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,"actualPriorOriginalsDeleted":True}
        put(out/"readback.json",packet(report));print("ACTUAL_ROARING_SAME_NEW_PACKAGE_RUNTIME_WITNESS_ONLY");return 0
    except Exception as exc:
        if work is not None and (not started or (worker is not None and all(worker.get(k) is True for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")))):
            try:mod("owned-workspace-cleanup").remove_owned_workspace(work,c["temp"],c["run"],{});cleanup=True
            except Exception:cleanup=False
        if out is not None:
            reason=str(exc) if isinstance(exc,ValueError) and re.fullmatch("[A-Z0-9_]{1,100}",str(exc)) else type(exc).__name__
            failure={"status":"HOLD_NOT_RUN_OR_RESULT_UNVERIFIED","phase":phase,"reason":reason,"repo":c["repo"],"commit":c["head"],"ref":c["ref"],"run":c["run"],"attempt":1,"workspaceRemoved":cleanup,"actualRuntimeCertified":False,"formalBindingCount":0}
            if worker is not None:
                failure["workerCleanup"]={k:worker.get(k) for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")};res=worker.get("result",{})
                failure["workerObservation"]={k:res.get(k) for k in ("status","phase","reasonCode","suiteExit","declaredCases","matchedCases","cleanupSafe") if type(res.get(k)) in (bool,int,type(None)) or type(res.get(k)) is str and re.fullmatch("[A-Z0-9_]{1,100}",res[k])}
            if not (out/"readback.json").exists():put(out/"readback.json",packet(failure))
        print("HOLD_NOT_RUN_OR_RESULT_UNVERIFIED");return 2
def main():
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest="op",required=True)
    f=sub.add_parser("frame");f.add_argument("--expected-commit",required=True);f.add_argument("--slot",choices=t.SLOTS,required=True)
    for n in ("live-preflight","out")+tuple(n for n in RECEIPTS if n!="source"):f.add_argument("--"+n,type=pathlib.Path,required=True)
    f.set_defaults(fn=frame)
    p=sub.add_parser("pack");p.add_argument("--expected-commit",required=True)
    for n in ("inputs","approval","output"):p.add_argument("--"+n,type=pathlib.Path,required=True)
    p.set_defaults(fn=pack)
    rr=sub.add_parser("run")
    for n in ("expected-commit","allow-pinned-get","slot","mode","sdk-preflight"):rr.add_argument("--"+n,required=True)
    rr.set_defaults(fn=run);p=a.parse_args();return p.fn(p)
if __name__=="__main__":sys.exit(main())
