#!/usr/bin/env python3
"""Cross-review regression: old acceptance vs strict stacked fix.
Uses only caller-supplied exact old originals and in-memory mutated/synthetic
future-shaped records. Never generates actual final evidence or mutates files.
"""
import argparse, copy, hashlib, io, json, pathlib, runpy, zipfile

def mutate(obj,path,value):
    target=obj
    for k in path[:-1]:target=target[k]
    target[path[-1]]=value
def run_tests(old,new,c,inputs):
    pcmp,comp,bridge,host,providers,consumers,sdk,hist,g=c
    out=[]
    def reject(label,old_call,new_call):
        old_call()
        try:new_call()
        except new["Hold"]:out.append(label)
        else:raise AssertionError("new accepted: "+label)
    def mocked(m, files, fn):
        was=m["read"];m["read"]=lambda path,limit:files[str(path)]
        try:return fn()
        finally:m["read"]=was
    # Synthetic SDK receipt metadata, exact expected member facts from the actual
    # locked source. No SDK raw archive or actual host result is fabricated.
    spec=next(x for x in host["hostOriginalSpecs"] if x["key"]=="sdk:15")
    d={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY",
       "platformObserved":"Windows","key":"sdk:15","formalBindingCount":0,"executedOriginal":False,"actualRuntimeBound":False,
       "actual":{"archive":{"bytes":spec["bytes"],"sha256":spec["sha256"]},"entryCount":spec["entryCount"],
                 "selectedMemberCount":spec["selectedMemberCount"],"selectedMemberRosterSha256":sdk["15"]["member_roster_sha256"],
                 "coreMembers":{x["path"]:[x["bytes"],x["sha256"]] for x in (spec["postgresMember"],spec["importMember"])}}}
    core=next(iter(d["actual"]["coreMembers"]))
    for label,path,value in [
        ("sdk false formal count",("formalBindingCount",),False),
        ("sdk float formal count",("formalBindingCount",),0.0),
        ("sdk float whole archive bytes",("actual","archive","bytes"),float(spec["bytes"])),
        ("sdk float entry count",("actual","entryCount"),float(spec["entryCount"])),
        ("sdk float selected member count",("actual","selectedMemberCount"),float(spec["selectedMemberCount"])),
        ("sdk float core member bytes",("actual","coreMembers",core,0),float(d["actual"]["coreMembers"][core][0])),
        ("sdk receipt claims execution",("executedOriginal",),True),
        ("sdk receipt claims runtime binding",("actualRuntimeBound",),True),
    ]:
        x=copy.deepcopy(d);mutate(x,path,value)
        raw=json.dumps(x).encode()
        reject(label,lambda:mocked(old,{"sdk":raw},lambda:old["sdk_receipt"](c,"15","sdk")),
               lambda:mocked(new,{"sdk":raw},lambda:new["sdk_receipt"](c,"15","sdk")))
    # Real retained provider inner ZIP, deliberately used only as bytes for
    # synthetic #618-shaped record mutation tests. Not an actual new provider!
    key="pg_cron|15";p=providers[key]
    outer=new["read"](inputs["providers"][key],new["MAX_PACKAGE"])
    prior,inner=pcmp.provider_old(outer,p)
    inner_sha=new["sha"](inner);roster=p["install_roster_sha256"]
    rd={"schema":"pgextwin.final-private-build-readback/v1","slot":key,"mode":"BUILD_COMPARE","scope":"test-only",
        "ref":"refs/heads/test-only","run":"1","commit":"a"*40,"attempt":1,"formalBindingCount":0,
        "stage":{"packageSha256":inner_sha,"packageBytes":len(inner),"installedMemberRosterSha256":roster,
                 "preflight":{"issuedEpoch":7}},
        "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","buildExit":0,"runtimeExecuted":False,
                  "normalServerStopOrNotStarted":True,"cleanupSafe":True},
        "workspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True}
    ap={"schema":"pgextwin.final-candidate-private-approval/v1","slot_key":key,"mode":"BUILD_COMPARE","scope":"test-only",
        "workflow_head":rd["commit"],"workflow_ref":rd["ref"],"attempt":1,"recorded_epoch":7,"approved":True,"no_formal_actions":True}
    rr={"status":"BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL","scopeOnly":"BUILD_COMPARE","slot_key":key,
        "formalBindingCount":0,"runtimeCertified":False,"run":"1","head":rd["commit"],
        "candidateArchiveSha256":inner_sha,"candidateArchiveBytes":len(inner),
        "comparison":{"candidateInstallRosterSha256":roster}}
    cases=[
        ("producer review false formal count","review",("formalBindingCount",),False),
        ("producer review float ZIP length","review",("candidateArchiveBytes",),float(len(inner))),
        ("producer raw attempt string","readback",("attempt",),"1"),
        ("producer raw attempt float","readback",("attempt",),1.0),
        ("producer raw formal count nonzero","readback",("formalBindingCount",),1),
        ("producer raw cleanup false","readback",("result","cleanupSafe"),False),
        ("producer raw runtime executed","readback",("result","runtimeExecuted"),True),
        ("producer raw buildExit false","readback",("result","buildExit"),False),
        ("producer raw package length float","readback",("stage","packageBytes"),float(len(inner))),
        ("producer raw approval attempt bool","approval",("attempt",),True),
        ("producer raw approval epoch float","approval",("recorded_epoch",),7.0),
        ("producer raw approval not approved","approval",("approved",),False),
    ]
    for label,where,path,value in cases:
        v={"review":copy.deepcopy(rr),"readback":copy.deepcopy(rd),"approval":copy.deepcopy(ap)}
        mutate(v[where],path,value)
        ar=json.dumps(v["approval"]).encode();ash=new["sha"](ar)
        v["readback"]["stage"]["preflight"]["approvalRecordSha256"]=ash
        pr=json.dumps(v["readback"]).encode()
        v["review"].update(readbackSha256=new["sha"](pr),approvalFileSha256=ash)
        rev=json.dumps(v["review"]).encode()
        files={"package":inner,"producer-readback":pr,"producer-approval":ar,"producer-review":rev}
        args={"package":"package","producerReadback":"producer-readback","producerApproval":"producer-approval",
              "producerReview":"producer-review","genuineApprovalSha256":ash}
        reject(label,lambda:mocked(old,files,lambda:old["reviewed_provider"](c,key,args)),
               lambda:mocked(new,files,lambda:new["reviewed_provider"](c,key,args)))
    # Actual historical receipt copied in memory, mutate types. The pinned
    # historical ZIP itself cannot be modified; this attacks the old shared
    # runtime comparison used by the future final path.
    def actual(slot):
        d,_=comp.read_receipt(pathlib.Path(inputs["consumers"][slot]),hist[slot])
        new["strict_runtime_receipt"](d,hist[slot],slot)
        return d
    slot="pgfr_analyze|15";d0=actual(slot);cs=consumers[slot]
    maps={p:bridge["actualRetainedProviderInstallMembers"][p] for p in cs["central_provider_keys"]}
    member=next(iter(d0["result"]["installedBefore"]))
    for label,path,value in [
        ("runtime SDK entry count float",("stage","sdkEntryCount"),float(d0["stage"]["sdkEntryCount"])),
        ("runtime installed member size float",("result","installedBefore",member,"bytes"),float(d0["result"]["installedBefore"][member]["bytes"])),
        ("runtime owned worker PID float",("result","moduleBefore","pid"),float(d0["result"]["moduleBefore"]["pid"])),
        ("runtime formal false",("formalBindingCount",),False),
    ]:
        d=copy.deepcopy(d0);mutate(d,path,value)
        def old_accept():
            r=comp.check_consumer(d,cs,maps,sdk["15"])
            assert r["providerMapsExact"]==len(maps) and r["sdkRuntimeMemberMapsExact"] and r["ownedModuleWitnessExact"] and r["cleanupObserved"]
        reject(label,old_accept,lambda:new["strict_runtime_receipt"](d,hist[slot],slot))
    slot="timeseries|15";d0=actual(slot);cs=consumers[slot]
    maps={p:bridge["actualRetainedProviderInstallMembers"][p] for p in cs["central_provider_keys"]}
    for label,field,value in [
        ("timeseries passed bool","passed",True),
        ("timeseries executed float","executed",1.0),
        ("timeseries exit false","exitStatus",False),
    ]:
        d=copy.deepcopy(d0);d["result"]["runnerResult"][field]=value
        def old_accept():
            r=comp.check_consumer(d,cs,maps,sdk["15"])
            assert r["historicOrFinalScopeObserved"]
        reject(label,old_accept,lambda:new["strict_runtime_receipt"](d,hist[slot],slot))
    # #598 read_receipt formerly coerced int(attempt). A synthetic recollected
    # ZIP with altered attempt therefore passes its old read check; strict
    # final boundary denies it. No such bytes are persisted or counted.
    slot="pgfr_record|15";d0=actual(slot)
    for label,value in [("runtime attempt fractional",1.9),("runtime attempt numeric string","1"),("runtime attempt bool",True)]:
        d=copy.deepcopy(d0);d["attempt"]=value
        body=json.dumps(d).encode()
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:z.writestr("readback.json",body)
        raw=buf.getvalue()
        identity=dict(hist[slot],outerBytes=len(raw),outerSha256=new["sha"](raw),expectedReadbackSha256=new["sha"](body))
        before=comp.read;comp.read=lambda path,limit:raw
        try:reject(label,lambda:comp.read_receipt(pathlib.Path("/fixture"),identity),
                   lambda:new["strict_runtime_receipt"](d,identity,slot))
        finally:comp.read=before
    return {"reproducedOldAcceptedAndFixedDenied":out,"count":len(out),"actualFinalEvidenceCreated":False,"formalBindingCount":0}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old-script",type=pathlib.Path,required=True)
    p.add_argument("--fixed-script",type=pathlib.Path,required=True)
    p.add_argument("--reviewed-inputs",type=pathlib.Path,required=True)
    p.add_argument("--historical-files",type=pathlib.Path,required=True)
    q=p.parse_args()
    old=runpy.run_path(str(q.old_script));new=runpy.run_path(str(q.fixed_script))
    c=new["contract"](q.reviewed_inputs)
    x=new["parse"](new["read"](q.historical_files,new["MAX_JSON"]))
    print(json.dumps(run_tests(old,new,c,x),indent=2,sort_keys=True))
if __name__=="__main__":main()
