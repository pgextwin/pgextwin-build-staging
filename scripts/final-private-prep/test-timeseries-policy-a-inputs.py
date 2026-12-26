#!/usr/bin/env python3
"""Offline test: exact new-route descriptors use retained original bytes only as fixtures."""
import argparse,copy,importlib.util,io,pathlib,tempfile,types,zipfile,time
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
ts=module("timeseries-runtime");t=ts.t;b=ts.b;q=ts.q;tf=module("test-first-five-same-run");old=module("test-record-next-three-inputs")
def need(ok,label):
    if not ok:raise AssertionError(label)
def reject(fn,label):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(label)
def synthetic_producer(slot,inner,ids):
    # Reuse actual archival member bytes and synthetic carrier, not genuine producer evidence.
    if slot.startswith("pg_cron|"):return old.producer(slot,inner,*ids)
    _,_,f,a,d,rt=tf.fixture(slot);f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
    fr=b.canon(f);a["candidate_input_manifest_sha256"]=b.sha(fr);ar=b.canon(a)
    g,comp=b.compare_partman(ROOT,slot,inner)
    rb=b.canon({"repo":t.REPO,"ref":t.REF,"commit":f["workflow"]["head"],"run":str(ids[0]),"attempt":1,"slot":slot,"mode":"BUILD_COMPARE","schema":"pgextwin.final-private-build-readback/v1","scope":f["scope"],"formalBindingCount":0,
       "workspaceRemoved":True,"driverWorkspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,
       "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0,"normalServerStopOrNotStarted":True,"cleanupSafe":True},
       "stage":{"candidateInputManifestSha256":b.sha(fr),"effectiveRecipeSha256":f["effective_recipe_sha256"],"sdkSha256":rt["sdk_sha256"],"packageSha256":b.sha(inner),"packageBytes":len(inner),"installedMemberRosterSha256":comp["actualInstallRosterSha256"],"preflight":{"approvalRecordSha256":b.sha(ar),"issuedEpoch":a["recorded_epoch"]}},
       "sameRunInputs":{"actualSourceCheckoutReceipt":{"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"],"plannedSourceReferenceSha256":d}},"providerBuildComparison":comp,"generationBuildComparison":g})
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:z.writestr("unsigned-inner.zip",inner);z.writestr("readback.json",rb)
    outer=buf.getvalue();return outer,{"repository":t.REPO,"slot":slot,"ref":t.REF,"head":f["workflow"]["head"],"run":ids[0],"artifactId":ids[1],"attempt":1,"status":"completed","conclusion":"success","outerBytes":len(outer),"outerSha256":b.sha(outer),"readbackSha256":b.sha(rb)},fr,ar
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--retained-dir",type=pathlib.Path,required=True);ap.add_argument("--partman-dir",type=pathlib.Path,required=True);a=ap.parse_args();n=0
    _,gl=b.generation_comparator(ROOT);_,pl=b.bridge_comparator(ROOT);l=t.inputs_lock(ROOT)
    cron_files={16:"pg-cron-prior-17407928591.zip",15:"timeseries-dependency-retained-17408536155.zip",17:"timeseries-dependency-retained-17407954272.zip",18:"pg-cron-prior-17407849646.zip"}
    own_files={16:"timeseries-prior-17415883970.zip",15:"timeseries-dependency-retained-17417085070.zip",17:"timeseries-dependency-retained-17416143095.zip",18:"timeseries-prior-17417080757.zip"}
    for seq,slot in enumerate(t.SLOTS,42):
        c=ts.contract(slot);major=c["major"];_,row=ts.plan_row(slot);ref=t.planned_reference(ROOT,slot)
        need(c["sequence"]==seq==row["sequence"] and c["sdk"]["sha256"]==row["sdk_expected"]["sha256"] and ref["actualGitCheckoutVerified"] is False and len(l["suite"])==8 and len(l["oldInstall"])==11,"exact fixed scope/receipt inputs");n+=1
        reject(lambda:t.source_reference(ROOT,slot,dict(ref,sourceCommit="0"*40)),"wrong source");n+=1
        raw0=(a.retained_dir/own_files[major]).read_bytes();need(b.sha(raw0)==l["oldRuntime"][str(major)]["outerSha256"],"actual retained own outer");n+=1
        with zipfile.ZipFile(io.BytesIO(raw0)) as z:
            need(z.testzip() is None,"old own outer CRC");inner=z.read(next(x for x in z.namelist() if x.endswith(".zip")))
        need(b.sha(inner)==l["oldRuntime"][str(major)]["innerSha256"],"actual retained own inner");n+=1
        with zipfile.ZipFile(io.BytesIO(inner)) as z:doc=b.fact(z.read("UPSTREAM-README.md"))
        observed={"actualGitCheckoutVerified":True,"actualCommit":c["source_commit"],"actualInstallSourceMembers":l["oldInstall"],"upstreamReadme":doc}
        comp=t.compare_own(ROOT,slot,inner,observed);need(comp["historicalUnchanged"]==11 and comp["historicalChanged"]==[] and len(comp["actualNoticeMembers"])==3,"actual old 11 own install members and notices as test fixture");n+=1
        rr={};providers=[]
        for tag,provider,ids in zip(("cron","partman"),c["providers"],t.PAIRS[major]):
            if tag=="cron":pi=old.historical(a.retained_dir/cron_files[major],provider)
            else:
                gr=next(x for x in gl["slots"] if x["slot_key"]==provider);outer=(a.partman_dir/(str(gr["artifact_id"])+".zip")).read_bytes()
                need(b.sha(outer)==gr["outer_sha256"],"old provider bytes")
                with zipfile.ZipFile(io.BytesIO(outer)) as z:pi=z.read(gr["inner_name"])
            o,loc,fr,ar=synthetic_producer(provider,pi,ids)
            d=t.provider_reference(ROOT,slot,provider,o,loc,fr,ar,t.sha(ar));need(d["provider_run"]==ids[0] and d["provider_artifact_id"]==ids[1] and d["provider_runtime_certified"] is False,"synthetic fixed provider descriptor");n+=1
            reject(lambda:t.provider_reference(ROOT,slot,provider,o,dict(loc,artifactId=999),fr,ar,t.sha(ar)),"wrong provider artifact");n+=1
            reject(lambda:t.provider_reference(ROOT,slot,provider,o,loc,fr,ar,"0"*64),"wrong true approval digest");n+=1
            rr[tag]=t.packet(d);rr[tag+"-frame"]=fr;rr[tag+"-approval"]=ar;providers.append(d)
        _,_,f,ar,_,_=tf.fixture("pg_bigm|15");head="f"*40
        pre=f["live_preflight_record"];pre.update(branch_head=head,same_head_workflow_slot={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":slot})
        live={"repository":t.REPO,"repository_visibility":"private","repository_id":123,"windows_x64":True,"guards_independently_reviewed":True,"live_preflight_record":pre}
        sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+str(major),"platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,"actual":{"archive":{"bytes":c["sdk"]["bytes"],"sha256":c["sdk"]["sha256"]},"entryCount":c["sdk"]["entryCount"]}}
        iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":t.REPO,"port":15432,"formalBindingCount":0,**{k:True for k in ("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe")}}
        rr.update(sdk=t.packet(sdk),isolation=t.packet(iso))
        with tempfile.TemporaryDirectory() as td:
            tmp=pathlib.Path(td);lp=tmp/"live.json";lp.write_bytes(t.packet(live));paths={}
            for name,content in rr.items():
                p=tmp/(name+".json");p.write_bytes(content);paths[name.replace("-","_")]=p
            frame=tmp/"frame";out=tmp/"dispatch-fixture.json"
            with patch.object(ts.prep,"current_head",return_value=head):
                ts.frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=lp,out=frame,**paths));n+=1
                fr=(frame/"private-frame.json").read_bytes();m=q.parse(fr)
                ar.update(slot_key=slot,mode="BRIDGE_WITNESS",scope=c["scope"],workflow_head=head,candidate_input_manifest_sha256=t.sha(fr),source_intake_mode=c["intake"],source_git_url=c["source_url"],source_commit=c["source_commit"],sdk_url=c["sdk_url"],sdk_sha256=c["sdk"]["sha256"],allow_pinned_timeseries_provider_artifact_get=True,timeseries_provider_grants=[t.grant(d) for d in providers])
                apath=tmp/"synthetic-approval.json";apath.write_bytes(t.packet(ar))
                ts.pack(types.SimpleNamespace(expected_commit=head,inputs=frame,approval=apath,output=out));payload=q.parse(out.read_bytes())
                need(payload["slot"]==slot and payload["mode"]=="runtime_witness" and payload["expected_commit"]==head and set(ts.decode(payload["private_input_envelope"]))==ts.FIELDS,"actual frame/pack with synthetic approval");n+=1
                ctx={"repo":t.REPO,"id":123,"ref":t.REF,"head":head};receipts={name:(frame/"receipts"/(name+".json")).read_bytes() for name in ts.RECEIPTS}
                for bad in (dict(ar,allow_pinned_timeseries_provider_artifact_get=False),dict(ar,allow_pinned_source_get=False),dict(ar,allow_pinned_winflex_get=True),dict(ar,timeseries_provider_grants=list(reversed(ar["timeseries_provider_grants"]))),dict(ar,source_commit="0"*40)):
                    reject(lambda:ts.validate(ctx,fr,t.packet(bad),receipts,None,slot),"distinct true slot grants");n+=1
        need(comp["actualInstallRosterSha256"] and len(comp["actualInstallMembers"])==11 and c["sdk"]["regressPath"]==("bin/pg_regress.exe" if major in (15,16) else "lib/pgxs/src/test/regress/pg_regress.exe"),"exact actual own-only comparison and harness path");n+=1
    reject(lambda:t.contract(ROOT,"timeseries|19"),"no PG19 route");n+=1
    print(f"{n}/{n} Policy A direct-input and retained original comparisons; synthetic current frame/approval only, no GET/build/Windows runtime")
if __name__=="__main__":main()
