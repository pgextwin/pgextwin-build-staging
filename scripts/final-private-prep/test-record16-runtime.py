#!/usr/bin/env python3
"""Offline synthetic approval/producer fixtures using historical inner ZIPs as test data only."""
import argparse,copy,importlib.util,io,pathlib,zipfile
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=module("bridge-first-inputs");r=module("record16-runtime");t=module("test-first-five-same-run");w=module("single-slot-final")
def need(ok,n):
    if not ok:raise AssertionError(n)
def reject(fn,n):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(n)
def provider_grant(provider):
    return {"allow_pinned_provider_artifact_get":True,"provider_repository":provider["provider_repository"],"provider_run":provider["provider_run"],"provider_artifact_id":provider["provider_artifact_id"],"provider_head":provider["provider_head"],"provider_outer_bytes":provider["provider_outer_bytes"],"provider_outer_sha256":provider["provider_outer_sha256"],"provider_input_sha256":b.sha(b.canon(provider)+b"\n")}
def fixture(slot,inner,run,artifact,provider=None,notice=None):
    p,row,f,a,x,rt=t.fixture(slot)
    f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=x
    if notice is not None:f["actual_notice_input_roster_sha256"]=b.sha(notice)
    if provider:
        f["provider_inputs"]=[provider];f["actual_provider_descriptor_sha256"]=provider_grant(provider)["provider_input_sha256"];a.update(provider_grant(provider))
    fr=b.canon(f);a["candidate_input_manifest_sha256"]=b.sha(fr);ar=b.canon(a);comp=b.compare_provider(ROOT,slot,inner)
    src={"actualGitCheckoutVerified":True,"actualCommit":b.PINS[slot]["source_commit"],"plannedSourceReferenceSha256":x}
    d={"repo":"pgextwin/private-prep","ref":f["workflow"]["ref"],"commit":f["workflow"]["head"],"run":str(run),"attempt":1,"slot":slot,"mode":"BUILD_COMPARE","scope":f["scope"],"schema":"pgextwin.final-private-build-readback/v1","formalBindingCount":0,"workspaceRemoved":True,"driverWorkspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,
       "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0,"cleanupSafe":True,"normalServerStopOrNotStarted":True},
       "stage":{"candidateInputManifestSha256":b.sha(fr),"effectiveRecipeSha256":f["effective_recipe_sha256"],"sdkSha256":rt["sdk_sha256"],"packageSha256":b.sha(inner),"packageBytes":len(inner),"installedMemberRosterSha256":comp["actualInstallRosterSha256"],"preflight":{"approvalRecordSha256":b.sha(ar),"issuedEpoch":a["recorded_epoch"]}},
       "providerBuildComparison":comp,"sameRunInputs":{"actualSourceCheckoutReceipt":src}}
    if provider:
        major,cron,_,_=b.record_contract(slot);pc,lock=b.bridge_comparator(ROOT);pm=lock["actualRetainedProviderInstallMembers"][cron];rm=lock["actualRetainedProviderInstallMembers"][slot];sd={k.removeprefix("pgsql/"):v for k,v in next(s for s in lock["retainedBridgeLock"]["sdk"] if s["pg_major"]==major)["member_specs"].items()}
        d["actualBridgeBuildInputs"]={"status":"ACTUAL_RECORD_BUILD_AND_DEPENDENCY_MEMBER_BYTES_NOT_RUNTIME","actualRuntimeCertified":False,"providerInstalledBefore":pm,"providerInstalledAfter":pm,"sdkSelectedBefore":sd,"sdkSelectedAfter":sd,"recordInstalled":rm,"actualProviderReceipt":{"actualProviderOuterSha256":provider["provider_outer_sha256"],"actualProviderInnerSha256":provider["actual_final_inner_sha256"]}}
    rb=b.canon(d);buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:z.writestr("unsigned-inner.zip",inner);z.writestr("readback.json",rb)
    outer=buf.getvalue();loc={"repository":"pgextwin/private-prep","slot":slot,"ref":d["ref"],"attempt":1,"status":"completed","conclusion":"success","head":d["commit"],"run":run,"artifactId":artifact,"outerBytes":len(outer),"outerSha256":b.sha(outer),"readbackSha256":b.sha(rb)}
    return outer,loc,fr,ar
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--cron",type=pathlib.Path,required=True);ap.add_argument("--record",type=pathlib.Path,required=True);args=ap.parse_args();n=0
    def inner(p,name):
        with zipfile.ZipFile(p) as z:return z.read(name)
    ci=inner(args.cron,"pg_cron-v1.6.8-pg16-windows-x64.zip");ri=inner(args.record,"pgfr_record-v2.32.1-pg16-windows-x64.zip")
    co,cl,cf,ca=fixture(b.CRON,ci,12345,123);provider=b.provider_reference(ROOT,co,cl,cf,ca,b.sha(ca));n+=1
    ro,rl,rf,ra=fixture(b.RECORD,ri,12346,124,provider);record=b.record_output_reference(ROOT,ro,rl,rf,ra,b.sha(ra),provider);n+=1
    b.verify_record_descriptor_inputs(record,rf,ra,provider);n+=1
    need(record["actualRuntimeCertified"] is False and record["actual_install_roster_sha256"]==b.compare_provider(ROOT,b.RECORD,ri)["actualInstallRosterSha256"],"record own prior member map, not runtime");n+=1
    reject(lambda:b.record_output_reference(ROOT,ro,rl,rf,ra,"0"*64,provider),"wrong record approval");n+=1
    reject(lambda:b.record_output_reference(ROOT,ro,dict(rl,run=12347),rf,ra,b.sha(ra),provider),"wrong record Run");n+=1
    p,row,f,a,x,_=t.fixture(b.RECORD);row["selected_SDK_edge"]=True;row["sdk_expected"].update(selectedPgfrMemberCount=14,selectedPgfrMemberRosterSha256=b.SELECTED_SDK["rosterSha256"]);row["depends_on_provider_slots"]=[b.CRON];row["planned_runtime_scope"]=r.SCOPE
    f.update(mode=r.MODE,scope=r.SCOPE,source_intake_mode=r.INTAKE,actual_source_archive_or_checkout_receipt_sha256=record["prior_source_checkout_receipt_sha256"],actual_toolchain_receipt_sha256=None,toolchain_observation="NO_COMPILER_RUNTIME_WITNESS",provider_inputs=[provider],actual_provider_descriptor_sha256=provider_grant(provider)["provider_input_sha256"],actual_final_package=record,actual_record_output_descriptor_sha256=b.sha(b.canon(record)+b"\n"))
    f["sdk"].update(selected_member_count=14,selected_member_roster_sha256=b.SELECTED_SDK["rosterSha256"])
    f["live_preflight_record"].update(same_head_workflow_slot_prior_runs=1,same_head_workflow_slot_mode_prior_runs=0,same_head_workflow_slot_mode={**f["live_preflight_record"]["same_head_workflow_slot"],"mode":"runtime_witness"})
    a.update(provider_grant(provider));a.update(mode=r.MODE,scope=r.SCOPE,source_intake_mode=r.INTAKE,allow_pinned_source_get=False,source_git_url=None,allow_pinned_winflex_get=False,
      allow_pinned_record_artifact_get=True,record_repository=record["producer_repository"],record_run=record["producer_run"],record_artifact_id=record["producer_artifact_id"],record_head=record["producer_head"],record_outer_bytes=record["producer_outer_bytes"],record_outer_sha256=record["producer_outer_sha256"],record_output_descriptor_sha256=f["actual_record_output_descriptor_sha256"])
    v=w.validate_single_slot_frame(p,row,r.MODE,f,x,a,x)["input_values"]
    need(v["allow_runtime_witness"] is True and v["allow_build_only"] is False and v["allow_prior_artifact"] is True and v["allow_source_get"] is False and v["allow_winflex_get"] is False,"separate runtime mode authorization");n+=1
    reject(lambda:w.validate_single_slot_frame(p,row,r.MODE,f,x,dict(a,allow_pinned_record_artifact_get=False),x),"own artifact absent");n+=1
    reject(lambda:w.validate_single_slot_frame(p,row,r.MODE,f,x,dict(a,record_artifact_id=999),x),"wrong own artifact");n+=1
    ff=copy.deepcopy(f);ff["live_preflight_record"]["same_head_workflow_slot_mode_prior_runs"]=1
    reject(lambda:w.validate_single_slot_frame(p,row,r.MODE,ff,x,a,x),"repeat runtime mode not admitted");n+=1
    rr={k:b.canon({}) for k in r.FIELDS};rr["private-frame.json"]=b.canon(f);rr["approval.json"]=b.canon(a);rr["receipts/provider.json"]=b.canon(provider);rr["receipts/record-output.json"]=b.canon(record);rr["receipts/producer-frame.json"]=cf;rr["receipts/producer-approval.json"]=ca;rr["receipts/record-frame.json"]=rf;rr["receipts/record-approval.json"]=ra
    e=r.envelope(rr);need(r.decode(e)==rr and len(e)<48000,"bounded producer-descriptor-only envelope");n+=1
    q=BASE/"record16-runtime";full=(q/"functional.sql").read_bytes();before=(q/"functional-before-cleanup.sql").read_bytes();after=(q/"functional-cleanup.sql").read_bytes()
    need(full==before+after and b.fact(full)=={"bytes":2309,"sha256":r.SMOKE["sha256"]} and b.fact(before)==r.SMOKE["beforeCleanup"] and b.fact(after)==r.SMOKE["cleanup"],"exact old successful SQL split");n+=1
    print(f"{n}/{n} local synthetic runtime input/approval/roster/SQL checks; example envelope {len(e)} characters; no actual GET/Windows/approval")
if __name__=="__main__":main()
