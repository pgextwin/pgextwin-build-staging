#!/usr/bin/env python3
"""Offline same-major record BUILD_COMPARE fixtures only; no actual artifact GET."""
import argparse,base64,copy,importlib.util,io,pathlib,tempfile,zipfile,subprocess,sys
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake");b=module("bridge-first-inputs");w=module("single-slot-final");t=module("test-first-five-same-run");rfixture=module("test-record16-runtime")
def need(ok,n):
    if not ok:raise AssertionError(n)
def reject(fn,n):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(n)
def historical(path,slot):
    cmp,lock=b.bridge_comparator(ROOT)
    spec=next(x for x in lock["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==slot)
    return cmp.provider_old(path.read_bytes(),spec)[1]
def producer(slot,inner,run,artifact):
    # Actual retained bytes inside deliberately synthetic future-shaped receipts.
    p,row,f,a,d,rt=t.fixture(slot)
    f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
    fr=b.canon(f);a["candidate_input_manifest_sha256"]=b.sha(fr);ar=b.canon(a)
    comp=b.compare_cron(ROOT,inner,slot)
    readback={"repo":"pgextwin/private-prep","ref":f["workflow"]["ref"],"commit":f["workflow"]["head"],"run":str(run),"attempt":1,"slot":slot,
      "mode":"BUILD_COMPARE","schema":"pgextwin.final-private-build-readback/v1","scope":f["scope"],"formalBindingCount":0,
      "workspaceRemoved":True,"driverWorkspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,
      "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0,"normalServerStopOrNotStarted":True,"cleanupSafe":True},
      "stage":{"candidateInputManifestSha256":b.sha(fr),"effectiveRecipeSha256":f["effective_recipe_sha256"],"sdkSha256":rt["sdk_sha256"],
        "packageSha256":b.sha(inner),"packageBytes":len(inner),"installedMemberRosterSha256":comp["actualInstallRosterSha256"],"preflight":{"approvalRecordSha256":b.sha(ar),"issuedEpoch":a["recorded_epoch"]}},
      "sameRunInputs":{"actualSourceCheckoutReceipt":{"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"],"plannedSourceReferenceSha256":d}},
      "providerBuildComparison":comp}
    rb=b.canon(readback);buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:z.writestr("unsigned-inner.zip",inner);z.writestr("readback.json",rb)
    outer=buf.getvalue();loc={"repository":"pgextwin/private-prep","slot":slot,"ref":f["workflow"]["ref"],"head":f["workflow"]["head"],"run":run,"artifactId":artifact,"attempt":1,"status":"completed","conclusion":"success","outerBytes":len(outer),"outerSha256":b.sha(outer),"readbackSha256":b.sha(rb)}
    return outer,loc,fr,ar
def main():
    ap=argparse.ArgumentParser()
    for major in (15,17,18):
        for name in ("cron","record"):ap.add_argument("--"+name+str(major),type=pathlib.Path,required=True)
    args=ap.parse_args();n=0;plan=w.fixed_plan();_,lock=b.bridge_comparator(ROOT)
    need(q.RECORD_SLOTS==b.RECORD_SLOTS==("pgfr_record|16","pgfr_record|15","pgfr_record|17","pgfr_record|18"),"exact record slots");n+=1
    for seq,slot in enumerate(b.RECORD_SLOTS[1:],21):
        major,cron,sdksha,selection=b.record_contract(slot)
        row=next(x for x in plan["actions"] if x["slot_key"]==slot);rt=q.route(slot)
        spec=next(x for x in lock["retainedBridgeLock"]["sdk"] if x["pg_major"]==major)
        need(rt["sequence"]==row["sequence"]==seq and rt["sdk_sha256"]==sdksha==row["sdk_expected"]["sha256"]==spec["archive_sha256"] and [cron]==row["depends_on_provider_slots"],"fixed same-major source/SDK/provider");n+=1
        need(len(spec["member_specs"])==selection["count"]==row["sdk_expected"]["selectedPgfrMemberCount"] and spec["member_roster_sha256"]==selection["rosterSha256"]==row["sdk_expected"]["selectedPgfrMemberRosterSha256"],"actual reviewed SDK member pins; no SDK raw observation");n+=1
        ref=b.planned_reference(ROOT,slot)
        need(ref["sourceCommit"]==row["candidate_source"]["upstreamCommit"] and len(ref["noticeInputRoster"])==2 and ref["actualGitCheckoutVerified"] is False and ref["sourceArchive"] is None,"actual selected candidate source/NOTICE plan");n+=1
        cron_inner=historical(getattr(args,"cron"+str(major)),cron);record_inner=historical(getattr(args,"record"+str(major)),slot)
        comp=b.compare_provider(ROOT,slot,record_inner)
        need(comp["actualInstallMemberCount"]==2 and comp["sameProviderInstallBytesOnly"] is True,"actual historical record two-member comparison");n+=1
        outer,loc,fr,ar=producer(cron,cron_inner,12340+major,200+major)
        desc=b.provider_reference(ROOT,outer,loc,fr,ar,b.sha(ar),slot)
        need(desc["consumer_slot_key"]==slot and desc["provider_slot_key"]==cron and desc["provider_install_member_count"]==10 and desc["provider_runtime_certified"] is False and desc["actualFinalBridgeBinding"] is False,"synthetic producer descriptor with exact historical bytes");n+=1
        b.verify_provider_descriptor_inputs(desc,fr,ar,slot);n+=1
        reject(lambda:b.provider_reference(ROOT,outer,loc,fr,ar,b.sha(ar),b.RECORD),"wrong-major producer");n+=1
        reject(lambda:b.verify_provider_descriptor_inputs(desc,fr,ar,b.RECORD),"wrong-major descriptor");n+=1
        p,r,f,a,d,_=t.fixture(slot)
        r["selected_SDK_edge"]=True;r["sdk_expected"].update(selectedPgfrMemberCount=selection["count"],selectedPgfrMemberRosterSha256=selection["rosterSha256"]);r["depends_on_provider_slots"]=[cron]
        f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
        f["sdk"].update(selected_member_count=selection["count"],selected_member_roster_sha256=selection["rosterSha256"])
        grant={"allow_pinned_provider_artifact_get":True,"provider_repository":desc["provider_repository"],"provider_run":desc["provider_run"],"provider_artifact_id":desc["provider_artifact_id"],"provider_head":desc["provider_head"],"provider_outer_bytes":desc["provider_outer_bytes"],"provider_outer_sha256":desc["provider_outer_sha256"],"provider_input_sha256":b.sha(b.canon(desc)+b"\n")}
        f["provider_inputs"]=[desc];f["actual_provider_descriptor_sha256"]=grant["provider_input_sha256"];a.update(grant)
        v=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)["input_values"]
        need(v["allow_source_get"] is True and v["allow_prior_artifact"] is True and v["allow_runtime_witness"] is False and v["allow_winflex_get"] is False,"exact new build-only grant");n+=1
        need(b.provider_api_paths(desc,slot)==("/repos/pgextwin/private-prep/actions/artifacts/"+str(desc["provider_artifact_id"]),"/repos/pgextwin/private-prep/actions/artifacts/"+str(desc["provider_artifact_id"])+"/zip"),"exact fixed private artifact paths");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_provider_artifact_get=False),d),"no actual artifact grant");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,provider_artifact_id=9999),d),"wrong artifact ID");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_source_get=False),d),"no source grant");n+=1
        wrong=copy.deepcopy(f);wrong["sdk"]["selected_member_count"]+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",wrong,d,a,d),"wrong selected SDK count");n+=1
        wrong=copy.deepcopy(f);wrong["provider_inputs"][0]["provider_slot_key"]=b.CRON
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",wrong,d,a,d),"wrong provider slot");n+=1
        raw={k:base64.b64encode(b"{}").decode() for k in q.fields_for(slot)}
        need(set(q.read_files(q.canonical(raw).decode(),slot))==q.fields_for(slot) and "receipts/provider.json" in raw,"exact per-slot frame transport");n+=1
        with tempfile.TemporaryDirectory() as sd:
            pg=pathlib.Path(sd);(pg/"lib").mkdir();(pg/"share/extension").mkdir(parents=True)
            facts=b.install_cron_owned(ROOT,pg,cron_inner,desc,slot)
            need(len(facts)==10 and b.current_install_map(pg,facts)==facts,"actual historical same-major provider fixture staged");n+=1
        # Read-only next-runtime inputs. The held historical package bytes are
        # used in deliberately synthetic producer tuples, never actual custody.
        ro,rl,rf,ra=rfixture.fixture(slot,record_inner,22340+major,300+major,desc)
        own=b.record_output_reference(ROOT,ro,rl,rf,ra,b.sha(ra),desc,slot)
        need(own["slot_key"]==slot and own["status"]=="ACTUAL_RECORD_BUILD_OUTPUT_NOT_RUNTIME_CERTIFIED" and own["actualRuntimeCertified"] is False and own["formalBindingCount"]==0 and own["actual_install_roster_sha256"]==comp["actualInstallRosterSha256"],"same-major local record descriptor only");n+=1
        reject(lambda:b.record_output_reference(ROOT,ro,rl,rf,ra,b.sha(ra),desc,b.RECORD),"record16 cannot substitute next-major");n+=1
        reject(lambda:b.record_output_reference(ROOT,ro,rl,rf,ra,"0"*64,desc,slot),"wrong independent true approval rehash");n+=1
        reject(lambda:b.record_output_reference(ROOT,ro,rl,rf,ra,b.sha(ra),dict(desc,provider_slot_key=b.CRON),slot),"wrong-major cron provider descriptor");n+=1
        need(b.approved_record_get({"slot_key":slot,"mode":"BOUNDED_RUNTIME_WITNESS"},own) is False,"local output reference grants no runtime retrieval");n+=1
        with tempfile.TemporaryDirectory() as td:
            tmp=pathlib.Path(td);out=tmp/"output.json"
            inputs={"outer":ro,"locator":b.canon(rl),"frame":rf,"approval":ra,"provider-reference":b.canon(desc)}
            cli=[sys.executable,str(BASE/"bridge-first-inputs.py"),"record-output-reference","--slot",slot,"--true-approval-rehash",b.sha(ra),"--out",str(out)]
            for name,data in inputs.items():
                fpath=tmp/(name+".input");fpath.write_bytes(data);cli.extend(["--"+name,str(fpath)])
            done=subprocess.run(cli,check=True,capture_output=True)
            need(out.read_bytes()==b.canon(own)+b"\n" and b.parse(done.stdout)["formalBindingCount"]==0,"same-major local output CLI");n+=1
    reject(lambda:q.route("pgfr_record|19"),"not an existing provider edge");n+=1
    print(f"{n}/{n} next-three record build-only source/approval/historical package tests; no actual network, SDK extraction, true approval, runtime or dispatch")
if __name__=="__main__":main()
