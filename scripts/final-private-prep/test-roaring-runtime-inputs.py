#!/usr/bin/env python3
"""Actual retained prior ZIPs only as synthetic new-build test fixtures. No GET."""
import argparse,importlib.util,io,copy,pathlib,tempfile,types,zipfile
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def mod(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
r=mod("roaring-runtime");t=r.t;b=r.b;q=r.q;w=r.w;tf=mod("test-first-five-same-run")
def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError("Unexpected acceptance")
def synthetic(slot,inner):
    c=t.contract(ROOT,slot);run,art=c["ids"];p,row,f,a,_,rt=tf.fixture(slot)
    buildhead=t.BUILD_HEAD;srcplan=b.planned_reference(ROOT,slot);planned=t.packet(srcplan);notice=t.packet({"schema":"pgextwin.final-private.notice-input-roster/v1","slot":slot,"candidateHead":buildhead,"sourceCommit":c["sourceCommit"],"members":srcplan["noticeInputRoster"],"actualFinalZipClosure":False,"formalBindingCount":0})
    f["workflow"]["head"]=f["candidate_source_head"]=buildhead;f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=t.sha(planned);f["actual_notice_input_roster_sha256"]=t.sha(notice)
    fr=t.packet(f);a["workflow_head"]=buildhead;a["candidate_input_manifest_sha256"]=t.sha(fr);ar=t.packet(a)
    cmp,_=b.generation_comparator(ROOT);gen=b.compare_roaring(ROOT,slot,inner);installed=cmp.inspect_bytes(inner)["install_members"]
    obs={"status":"ACTUAL_SELECTED_ROARING_BUILD_OBSERVATION_NOT_RUNTIME","actualDll":{"path":"lib/roaringbitmap.dll","bytes":installed["lib/roaringbitmap.dll"][0],"sha256":installed["lib/roaringbitmap.dll"][1]},"candidateAdapter":srcplan["candidateAdapter"],"candidatePatch":srcplan["candidatePatch"],"requiredExportCount":272,"runtimeExecuted":False,"samePackageLoadedModuleWitness":False}
    src={"actualGitCheckoutVerified":True,"actualCommit":c["sourceCommit"],"plannedSourceReferenceSha256":t.sha(planned)}
    rb=t.packet({"repo":t.REPO,"ref":t.REF,"commit":buildhead,"run":str(run),"attempt":1,"slot":slot,"mode":"BUILD_COMPARE","scope":f["scope"],"schema":"pgextwin.final-private-build-readback/v1","formalBindingCount":0,"workspaceRemoved":True,"driverWorkspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,"result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0,"cleanupSafe":True,"normalServerStopOrNotStarted":True},"stage":{"candidateInputManifestSha256":t.sha(fr),"effectiveRecipeSha256":f["effective_recipe_sha256"],"sdkSha256":t.contract(ROOT,slot)["sdk"]["sha256"],"packageSha256":t.sha(inner),"packageBytes":len(inner),"installedMemberRosterSha256":gen["candidate_install_roster_sha256"],"preflight":{"approvalRecordSha256":t.sha(ar),"issuedEpoch":a["recorded_epoch"]}},"sameRunInputs":{"actualSourceCheckoutReceipt":src},"generationBuildComparison":gen,"actualRoaringBuildObservation":obs})
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:z.writestr("unsigned-inner.zip",inner);z.writestr("readback.json",rb)
    outer=buf.getvalue();loc={"repository":t.REPO,"ref":t.REF,"slot":slot,"head":buildhead,"run":run,"artifactId":art,"attempt":1,"status":"completed","conclusion":"success","outerBytes":len(outer),"outerSha256":t.sha(outer),"readbackSha256":t.sha(rb)}
    return outer,loc,fr,ar,notice
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--retained-dir",required=True,type=pathlib.Path);a=ap.parse_args();n=0;_,locked=b.generation_comparator(ROOT)
    t.fixtures(ROOT);n+=1
    for slot in t.SLOTS:
        c=t.contract(ROOT,slot);major=c["major"];p,row=r.row(slot);x=next(j for j in locked["slots"] if j["slot_key"]==slot)
        raw0=(a.retained_dir/("practical2-generation-"+str(x["artifact_id"])+".zip")).read_bytes();assert t.pair(raw0)==[x["outer_bytes"],x["outer_sha256"]]
        with zipfile.ZipFile(io.BytesIO(raw0)) as z:assert z.testzip() is None;inner=z.read(x["inner_name"])
        assert t.pair(inner)==[x["inner_bytes"],x["inner_sha256"]];n+=1
        outer,loc,fr,ar,notice=synthetic(slot,inner);d=t.output_reference(ROOT,slot,outer,loc,fr,ar,t.sha(ar));assert d["actual_inner_sha256"]==t.sha(inner) and d["actualRuntimeCertified"] is False;n+=1
        reject(lambda:t.output_reference(ROOT,slot,outer,dict(loc,artifactId=99),fr,ar,t.sha(ar)));n+=1
        reject(lambda:t.output_reference(ROOT,slot,outer,loc,fr,ar,"0"*64));n+=1
        t.verify_descriptor(ROOT,slot,d,fr,ar);n+=1
        _,_,f,approval,_,_=tf.fixture("pg_bigm|15");head="f"*40;pre=f["live_preflight_record"];pre.update(branch_head=head,same_head_workflow_slot={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":slot})
        live={"repository":t.REPO,"repository_visibility":"private","repository_id":123,"windows_x64":True,"guards_independently_reviewed":True,"live_preflight_record":pre}
        sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+str(major),"platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,"actual":{"archive":{"bytes":c["sdk"]["bytes"],"sha256":c["sdk"]["sha256"]},"entryCount":c["sdk"]["entryCount"]}}
        iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":t.REPO,"port":15432,"formalBindingCount":0,**{k:True for k in ("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe")}}
        with tempfile.TemporaryDirectory() as td:
            tmp=pathlib.Path(td);pg=tmp/"pgsql";pg.mkdir();got=t.install(ROOT,pg,slot,inner,d);assert len(got)==12 and b.current_install_map(pg,got)==got;n+=1
            lp=tmp/"live.json";lp.write_bytes(t.packet(live));paths={}
            for k,data in {"sdk":t.packet(sdk),"isolation":t.packet(iso),"producer_output":t.packet(d),"producer_frame":fr,"producer_approval":ar,"notice":notice}.items():pt=tmp/(k+".json");pt.write_bytes(data);paths[k]=pt
            frame=tmp/"frame";out=tmp/"dispatch.json"
            with patch.object(r.prep,"current_head",return_value=head):
                r.frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=lp,out=frame,**paths));n+=1
                fr0=(frame/"private-frame.json").read_bytes();m=q.parse(fr0)
                approval.update(slot_key=slot,mode=r.MODE,scope=c["scope"],workflow_head=head,candidate_input_manifest_sha256=t.sha(fr0),source_intake_mode=c["intake"],source_git_url=None,source_commit=None,allow_pinned_source_get=False,sdk_url=c["sdk"]["url"],sdk_sha256=c["sdk"]["sha256"],allow_pinned_winflex_get=False,allow_pinned_roaring_artifact_get=True,roaring_artifact_grant=t.grant(d))
                ar0=t.packet(approval);apath=tmp/"synthetic-approval.json";apath.write_bytes(ar0)
                r.pack(types.SimpleNamespace(expected_commit=head,inputs=frame,approval=apath,output=out));pay=q.parse(out.read_bytes());assert pay["slot"]==slot and pay["mode"]=="runtime_witness" and set(r.decode(pay["private_input_envelope"]))==r.FIELDS;n+=1
                ctx={"repo":t.REPO,"id":123,"ref":t.REF,"head":head};receipts={k:(frame/"receipts"/(k+".json")).read_bytes() for k in r.RECEIPTS}
                for bad in (dict(approval,allow_pinned_roaring_artifact_get=False),dict(approval,allow_pinned_source_get=True),dict(approval,roaring_artifact_grant=dict(t.grant(d),artifact_id=99))):
                    reject(lambda:r.validate(ctx,fr0,t.packet(bad),receipts,None,slot));n+=1
    reject(lambda:t.contract(ROOT,"roaringbitmap|14"));n+=1
    print(f"{n}/{n} exact fixtures, retained install, synthetic producer/local frame+pack checks, no actual GET or Windows")
if __name__=="__main__":main()
