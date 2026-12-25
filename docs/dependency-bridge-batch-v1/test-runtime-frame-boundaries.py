#!/usr/bin/env python3
"""Runtime boundary fixture tests: old #629 vs connected #592/#622 runtime review.
Actual retained inputs are read once; altered receipts/frames/approvals exist
only in memory. No test creates an actual new producer/approval/Run or socket.
"""
import argparse, copy, io, hashlib, json, pathlib, runpy, time, types, zipfile

def module(name,raw):
    m=types.ModuleType(name);exec(compile(raw,name,"exec"),m.__dict__);return m

def case_fixture(m,c,builder,bc,t,actual):
    pcmp,comp,bridge,host,providers,consumers,sdk,hist,g=c
    slot="pgfr_record|15";cron="pg_cron|15";row=next(x for x in bc[3]["actions"] if x["slot_key"]==slot)
    raw_packages={};pmap={}
    for k in (cron,slot):
        old=m["read"](actual["providers"][k],m["MAX_PACKAGE"])
        prior,inner=pcmp.provider_old(old,providers[k])
        raw_packages[k]=inner
        pmap[k]={"slot":k,"packagePath":"package-"+k,"inner":m["sha"](inner),
            "roster":providers[k]["install_roster_sha256"],"producerReadback":m["sha"](("fixture-pr-"+k).encode()),
            "producerApproval":m["sha"](("fixture-ap-"+k).encode()),"comparison":{"sameProviderInstallBytesOnly":True}}
    now=int(time.time());base=t.make_case(builder,bc,row,raw_packages[slot],now)
    frame=json.loads(base["frame_raw"]);approval=json.loads(base["approval_raw"])
    scope=row["planned_runtime_scope"];mode="BOUNDED_RUNTIME_WITNESS"
    frame["mode"]=mode;frame["scope"]=scope;frame["workflow"]["ref"]="refs/heads/rehearsal/"+scope
    frame["live_preflight_record"]["branch_ref"]=frame["workflow"]["ref"]
    frame["provider_inputs"]=[{"provider_slot_key":cron,"actual_final_inner_sha256":pmap[cron]["inner"],
         "actual_final_install_roster_sha256":pmap[cron]["roster"],"producer_readback_sha256":pmap[cron]["producerReadback"],
         "true_producer_approval_rehash":pmap[cron]["producerApproval"],"privately_preserved":True,"producer_normal_cleanup":True}]
    frame["actual_final_package"]={"actual_inner_sha256":pmap[slot]["inner"],
        "actual_install_roster_sha256":pmap[slot]["roster"],"actual_producer_readback_sha256":pmap[slot]["producerReadback"],
        "true_producer_approval_rehash":pmap[slot]["producerApproval"],"privately_preserved":True}
    sr=json.loads(base["sdk_raw"]);sr.update(executedOriginal=False,actualRuntimeBound=False)
    sdk_raw=t.raw(sr);sdsha=m["sha"](sdk_raw);frame["sdk"]["actual_intake_receipt_sha256"]=sdsha
    for x in pmap.values():x["sdkReceiptSha256"]=sdsha
    approval.update(scope=scope,mode=mode,workflow_ref=frame["workflow"]["ref"])
    d,_=comp.read_receipt(pathlib.Path(actual["consumers"][slot]),hist[slot])
    d.update(scope=scope,repo=frame["workflow"]["repository"],commit=frame["workflow"]["head"],ref=frame["workflow"]["ref"],run="1",attempt=1)
    d["stage"]["packageSha256"]=pmap[slot]["inner"]
    return {"slot":slot,"row":row,"frame":frame,"approval":approval,"d":d,
            "sdk":sdk_raw,"receipts":dict(base["receipt_raws"]),"pmap":pmap,"packages":raw_packages,"now":now}

def retie(m,t,case):
    fr=case["frame"];ap=case["approval"];d=case["d"]
    ap.update(scope=fr["scope"],mode=fr["mode"],workflow_head=fr["workflow"]["head"],
              workflow_ref=fr["workflow"]["ref"],repository_id=fr["workflow"]["repository_id"])
    frraw=t.raw(fr);ap["candidate_input_manifest_sha256"]=m["sha"](frraw)
    ar=t.raw(ap);ash=m["sha"](ar)
    d.update(scope=fr["scope"],repo=fr["workflow"]["repository"],commit=fr["workflow"]["head"],ref=fr["workflow"]["ref"])
    p=d["stage"]["preflight"];p["issuedEpoch"]=ap["recorded_epoch"];p["approvalRecordSha256"]=ash
    if not case.get("noGuard"):p["guardObservedEpoch"]=case.get("guard",case["now"])
    else:p.pop("guardObservedEpoch",None)
    p["sdkPreflight"]=case.get("capsule",f"v1:{fr['scope']}:{fr['workflow']['head']}:{ap['recorded_epoch']}:{ash}:{fr['sdk']['sha256']}")
    body=t.raw(d);outer=t.archive([("readback.json",body)])
    record={"schema":"pgextwin.private-single-slot-run-observation/v1","repository":fr["workflow"]["repository"],
        "repositoryId":fr["workflow"]["repository_id"],"repositoryVisibility":"private","workflowPath":fr["workflow"]["path"],
        "ref":fr["workflow"]["ref"],"event":"workflow_dispatch","status":"completed","conclusion":"success",
        "runStartedEpoch":case["now"],"artifactId":"1","artifactBytes":len(outer),"artifactSha256":m["sha"](outer),
        "outerBytes":len(outer),"outerSha256":m["sha"](outer),"head":d["commit"],"run":"1","attempt":1,
        "expectedReadbackSha256":m["sha"](body)}
    record.update(case.get("recordChanges",{}))
    identity=t.raw(record)
    files={"frame":frraw,"approval":ar,"identity":identity,"readback":outer,"sdk":case["sdk"]}
    for k,v in case["packages"].items():files["package-"+k]=v
    receipt_paths={}
    for k,v in case["receipts"].items():receipt_paths[k]="receipt-"+k;files["receipt-"+k]=v
    val={"readback":"readback","identity":"identity","frame":"frame","approval":"approval",
         "package":"package-"+case["slot"],"genuineApprovalSha256":ash,"receiptFiles":receipt_paths}
    inp={"providers":{k:{"fixture":True} for k in case["pmap"]},"consumers":{case["slot"]:val},"sdkReceipts":{"15":"sdk"}}
    return files,inp,val,frraw,ar,d

def run_tests(old,new,c,builder,bc,t,actual):
    base=case_fixture(new,c,builder,bc,t,actual);slot=base["slot"]
    comp=c[1]
    def review(m,case,new_mode):
        files,inp,v,frraw,ar,d=retie(m,t,case)
        if not new_mode:
            # Old actual API didn't accept the runtime bound-files map at all.
            del v["receiptFiles"]
        oldread=m["read"];oldcompread=comp.read
        m["read"]=lambda path,limit:files[str(path)]
        comp.read=lambda path,limit:files[str(path)]
        def provider(c,k,v):return case["pmap"][k]
        if new_mode:
            provider.runtime=lambda k,v,fr,ar,d,pmap,own_sha,record: m["runtime_frame_review"](builder,bc,k,v,fr,ar,d,pmap,own_sha,record)
        try:return m["final_review"](c,inp,provider)
        finally:m["read"]=oldread;comp.read=oldcompread
    # Valid-shaped example remains fixture-only; real actual evidence count 0.
    good_old=review(old,copy.deepcopy(base),False)
    good_new=review(new,copy.deepcopy(base),True)
    assert good_old["actualFinalReviewableEdges"]==2,(good_old["consumerReceipts"][slot])
    assert good_new["actualFinalReviewableEdges"]==2,(good_new["consumerReceipts"][slot])
    checks=[]
    def test(label,fn):
        x=copy.deepcopy(base);fn(x)
        prior=review(old,copy.deepcopy(x),False)
        later=review(new,copy.deepcopy(x),True)
        assert prior["actualFinalReviewableEdges"]==2,(label,prior["consumerReceipts"][slot])
        assert later["actualFinalReviewableEdges"]==0,(label,later["consumerReceipts"][slot])
        checks.append({"case":label,"oldFixtureEdges":2,"fixedFixtureEdges":0,
                       "holdReason":later["consumerReceipts"][slot].get("reason",later["consumerReceipts"][slot]["status"])})
    test("private runtime repository visibility missing",lambda x:x["frame"]["workflow"].update(repository_visibility="public"))
    test("public staging repository ID accepted as runtime",lambda x:x["frame"]["workflow"].update(repository_id=1504524330))
    test("actual source/recipe frame missing",lambda x:x["frame"].pop("effective_recipe_sha256"))
    test("actual local host frame missing",lambda x:x["frame"].pop("host"))
    test("wrong witness mode for record provider",lambda x:x["frame"].update(mode="BRIDGE_WITNESS"))
    test("expired actual preflight and approval",lambda x:(x["approval"].update(recorded_epoch=x["now"]-901),x["frame"]["live_preflight_record"].update(observed_epoch=x["now"]-901)))
    test("no observed runtime guard clock",lambda x:x.update(noGuard=True))
    test("actual SDK guard capsule mismatch",lambda x:x.update(capsule="fixture-wrong-capsule"))
    def static(x):
        raw=t.raw({"schema":"pgextwin.pgport-smoke-guard-validator-summary/v1","fixtureOnly":True})
        x["receipts"]["isolation"]=raw;x["frame"]["host"]["approved_isolation_preflight_sha256"]=new["sha"](raw)
    test("static PGPORT report used as runtime actual isolation",static)
    test("actual runtime source receipt raw changed",lambda x:x["receipts"].update(source=b"wrong-source-fixture"))
    test("live preflight boolean zero",lambda x:x["frame"]["live_preflight_record"].update(secrets=False))
    test("frame SDK count float",lambda x:x["frame"]["sdk"].update(entry_count=float(x["frame"]["sdk"]["entry_count"])))
    test("duplicate verified workflow input names",lambda x:x["frame"]["workflow"]["verified_dispatch_input_names"].append(x["frame"]["workflow"]["verified_dispatch_input_names"][0]))
    test("record own producer readback pointer not shared producer",lambda x:x["frame"]["actual_final_package"].update(actual_producer_readback_sha256="9"*64))
    test("record own producer approval pointer not shared true approval",lambda x:x["frame"]["actual_final_package"].update(true_producer_approval_rehash="8"*64))
    test("actual runtime Run marked failure",lambda x:x.update(recordChanges={"conclusion":"failure"}))
    test("runtime Run observation repository mismatch",lambda x:x.update(recordChanges={"repository":"fixture/not-the-run"}))
    test("runtime actual guard older than observed Run start",lambda x:x.update(guard=x["now"]-61))
    test("runtime actual artifact size float",lambda x:x.update(recordChanges={"artifactBytes":1.0}))
    test("runtime actual artifact SHA contradicts bounded locator",lambda x:x.update(recordChanges={"artifactSha256":"1"*64}))
    # The eight ordinary witness rows do not have a #622 build-comparison
    # producer. Check their existing raw producer pointers separately, using
    # a fixture frame only (no final ordinary producer/runtime is made).
    x=copy.deepcopy(base);analyze="pgfr_analyze|15"
    row=next(r for r in bc[3]["actions"] if r["slot_key"]==analyze)
    fr=x["frame"];fr.update(slot_key=analyze,scope=row["planned_scope"],mode="BRIDGE_WITNESS",
                             extension_upstream_commit=row["candidate_source"]["upstreamCommit"])
    fr["workflow"]["ref"]="refs/heads/rehearsal/"+fr["scope"];fr["live_preflight_record"]["branch_ref"]=fr["workflow"]["ref"]
    fr["provider_inputs"]=[{"provider_slot_key":k,"actual_final_inner_sha256":v["inner"],
       "actual_final_install_roster_sha256":v["roster"],"producer_readback_sha256":v["producerReadback"],
       "true_producer_approval_rehash":v["producerApproval"],"privately_preserved":True,"producer_normal_cleanup":True}
       for k,v in x["pmap"].items()]
    x["slot"]=analyze;x["approval"]["slot_key"]=analyze
    producer_raw=b"ORDINARY-PRODUCER-FIXTURE-READBACK";producer_approval=b"ORDINARY-PRODUCER-FIXTURE-APPROVAL"
    fr["actual_final_package"].update(actual_producer_readback_sha256=new["sha"](producer_raw),
          true_producer_approval_rehash=new["sha"](producer_approval))
    # retie uses the existing fixture own package lookup only for its path;
    # copy the fixture record package as a local *test* placeholder.
    x["packages"][analyze]=x["packages"]["pgfr_record|15"]
    files,_,v,frame_raw,approval_raw,d=retie(new,t,x)
    files.update({"own-rb":producer_raw,"own-approval":producer_approval})
    v.update(ownProducerReadback="own-rb",ownProducerApproval="own-approval",
             ownGenuineProducerApprovalSha256=new["sha"](producer_approval))
    identity=json.loads(files["identity"]);own_sha=fr["actual_final_package"]["actual_inner_sha256"]
    original=new["read"];new["read"]=lambda path,limit:files[str(path)]
    ordinary=[]
    try:
        new["runtime_frame_review"](builder,bc,analyze,v,frame_raw,approval_raw,d,x["pmap"],own_sha,identity)
        for label,key,value in (("ordinary own producer readback bytes changed","own-rb",producer_raw+b"x"),
                               ("ordinary own true producer approval bytes changed","own-approval",producer_approval+b"x")):
            before=files[key];files[key]=value
            try:new["runtime_frame_review"](builder,bc,analyze,v,frame_raw,approval_raw,d,x["pmap"],own_sha,identity)
            except new["Hold"] as e:
                assert str(e)=="RUNTIME_OWN_PRODUCER_ORIGINAL_APPROVAL_OR_READBACK_MISMATCH"
                ordinary.append(label)
            else:raise AssertionError("ordinary raw pointer accepted")
            finally:files[key]=before
        bad_v=dict(v,ownGenuineProducerApprovalSha256="9"*64)
        try:new["runtime_frame_review"](builder,bc,analyze,bad_v,frame_raw,approval_raw,d,x["pmap"],own_sha,identity)
        except new["Hold"] as e:
            assert str(e)=="RUNTIME_OWN_PRODUCER_ORIGINAL_APPROVAL_OR_READBACK_MISMATCH"
            ordinary.append("ordinary own producer independent rehash mismatch")
        else:raise AssertionError("ordinary producer rehash mismatch accepted")
    finally:new["read"]=original
    return {"oldAcceptedFixedDenied":checks,"count":len(checks),"additionalOrdinaryOwnProducerBoundaryDenials":ordinary,
            "validFixtureRoutePreserved":True,"actualFinalPositiveExecution":False,"formalBindingCount":0}

def main():
    a=argparse.ArgumentParser(description=__doc__)
    for name in ("old-script","fixed-script","reviewed-inputs","fixture-618-script","historical-files"):
        a.add_argument("--"+name,type=pathlib.Path,required=True)
    q=a.parse_args()
    old_raw=q.old_script.read_bytes()
    assert hashlib.sha1(b"blob "+str(len(old_raw)).encode()+b"\0"+old_raw).hexdigest()=="620c8486e2f4c79c92a9d38ae86f625d8fb467a3"
    old=runpy.run_path(str(q.old_script));new=runpy.run_path(str(q.fixed_script))
    c=new["contract"](q.reviewed_inputs)
    builder=new["corrected_producer_module"](new["read"](q.reviewed_inputs/new["CORRECTED_PRODUCER_NAME"],new["MAX_JSON"]))
    bc=builder.load_contract(q.reviewed_inputs)
    fixture_raw=new["read"](q.fixture_618_script,new["MAX_JSON"])
    assert hashlib.sha1(b"blob "+str(len(fixture_raw)).encode()+b"\0"+fixture_raw).hexdigest()=="3ba0a39244065d01d62e0839442b6970abb93379"
    t=new["module"]("fixture618",fixture_raw)
    actual=new["parse"](new["read"](q.historical_files,new["MAX_JSON"]))
    result=run_tests(old,new,c,builder,bc,t,actual)
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":main()
