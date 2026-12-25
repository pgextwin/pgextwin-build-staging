#!/usr/bin/env python3
"""Offline frame/pack fixtures for the three approved new runtime input pairs.
Only retained historical ZIP bytes in synthetic tuples. No actual new producer,
owner approval, network, Windows process or runtime certification is exercised.
"""
import argparse,copy,importlib.util,pathlib,tempfile,types
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
r=module("record16-runtime");b=r.b;f=module("test-record16-runtime");t=module("test-record-next-three-inputs")
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def reject(fn,msg):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(msg)
def record_grant(re):
    return {"allow_pinned_record_artifact_get":True,"record_repository":re["producer_repository"],"record_run":re["producer_run"],"record_artifact_id":re["producer_artifact_id"],"record_head":re["producer_head"],"record_outer_bytes":re["producer_outer_bytes"],"record_outer_sha256":re["producer_outer_sha256"],"record_output_descriptor_sha256":b.sha(r.packet(re))}
def receipts(slot,ci,ri,pair):
    rc=r.runtime_contract(slot);notice=r.packet({"syntheticFixtureOnly":True})
    co,cl,cf,ca=t.producer(rc["cron"],ci,*pair[0]);pr=b.provider_reference(ROOT,co,cl,cf,ca,b.sha(ca),slot)
    ro,rl,rf,ra=f.fixture(slot,ri,*pair[1],pr,notice);re=b.record_output_reference(ROOT,ro,rl,rf,ra,b.sha(ra),pr,slot)
    sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+str(rc["major"]),"platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,
      "actual":{"archive":{"bytes":rc["bytes"],"sha256":rc["sdksha"]},"entryCount":rc["entry_count"],"selectedMemberCount":rc["selection"]["count"],"selectedMemberRosterSha256":rc["selection"]["rosterSha256"]}}
    iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,**{k:True for k in ("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe")}}
    return {"sdk":r.packet(sdk),"isolation":r.packet(iso),"source":r.packet(re["prior_source_checkout_receipt"]),"notice":notice,"provider":r.packet(pr),"producer-frame":cf,"producer-approval":ca,"record-output":r.packet(re),"record-frame":rf,"record-approval":ra}
def main():
    ap=argparse.ArgumentParser()
    for major in (15,17,18):
        for name in ("cron","record"):ap.add_argument("--"+name+str(major),type=pathlib.Path,required=True)
    a=ap.parse_args();n=0
    for slot,pair in r.NEW_BUILD_PAIRS.items():
        rc=r.runtime_contract(slot);major=rc["major"];_,plan=r.plan_row(slot)
        need(plan["sdk_expected"]["entryCount"]==rc["entry_count"] and plan["sdk_expected"]["sha256"]==rc["sdksha"] and plan["sdk_expected"]["selectedPgfrMemberCount"]==rc["selection"]["count"] and plan["sdk_expected"]["postgresExe"]=={"bytes":rc["tools"]["bin/postgres.exe"][0],"sha256":rc["tools"]["bin/postgres.exe"][1]},"same-major SDK/plan");n+=1
        ci=t.historical(getattr(a,"cron"+str(major)),rc["cron"]);ri=t.historical(getattr(a,"record"+str(major)),slot)
        rr=receipts(slot,ci,ri,pair);pr,re,sdk=r.receipt_check(rr,slot);n+=1
        invalid=receipts(slot,ci,ri,((11111,111),(22222,222)))
        reject(lambda:r.receipt_check(invalid,slot),"different otherwise valid build pair");n+=1
        reject(lambda:r.receipt_check(rr,"pgfr_record|16"),"other slot tuple");n+=1
        wrong=copy.deepcopy(sdk);wrong["actual"]["selectedMemberCount"]+=1
        reject(lambda:r.receipt_check(dict(rr,sdk=r.packet(wrong)),slot),"wrong selected SDK");n+=1
        reject(lambda:r.receipt_check(dict(rr,notice=b"{}"),slot),"wrong prior notice bytes");n+=1
        _,_,m,ar,_,_=f.t.fixture(slot);head="f"*40
        pre=m["live_preflight_record"];pre.update(branch_head=head,same_head_workflow_slot={**pre["same_head_workflow_slot"],"head":head},
          same_head_workflow_slot_mode={**pre["same_head_workflow_slot"],"head":head,"mode":"runtime_witness"},same_head_workflow_slot_mode_prior_runs=0)
        live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,"windows_x64":True,"guards_independently_reviewed":True,"live_preflight_record":pre}
        with tempfile.TemporaryDirectory() as td:
            temp=pathlib.Path(td);frame=temp/"frame";lp=temp/"live.json";lp.write_bytes(r.packet(live))
            paths={}
            for k,v in rr.items():
                if k=="source":continue
                p=temp/(k+".json");p.write_bytes(v);paths[k.replace("-","_")]=p
            with patch.object(r.prep,"current_head",return_value=head):
                r.frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=lp,out=frame,**paths))
                fr=(frame/"private-frame.json").read_bytes();fm=b.parse(fr);n+=1
                ar.update(f.provider_grant(pr));ar.update(record_grant(re));ar.update(mode=r.MODE,scope=rc["scope"],workflow_head=head,
                  candidate_input_manifest_sha256=b.sha(fr),source_intake_mode=rc["intake"],allow_pinned_source_get=False,source_git_url=None,
                  allow_pinned_winflex_get=False,sdk_url=rc["sdkurl"],sdk_sha256=rc["sdksha"])
                apath=temp/"synthetic-test-approval.json";apath.write_bytes(r.packet(ar));out=temp/"dispatch-fixture.json"
                r.pack(types.SimpleNamespace(expected_commit=head,inputs=frame,approval=apath,output=out))
                payload=b.parse(out.read_bytes());need(payload["slot"]==slot and payload["expected_commit"]==head and payload["mode"]=="runtime_witness" and payload["sdk_preflight"].split(":")[1]==rc["scope"] and set(r.decode(payload["private_input_envelope"]))==r.FIELDS,"same-major private input payload");n+=1
                c={"repo":"pgextwin/private-prep","id":123,"ref":live["live_preflight_record"]["branch_ref"],"head":head}
                def denied(updates,why):
                    reject(lambda:r.validate(c,fr,r.packet(dict(ar,**updates)),rr,None,slot),why)
                denied({"allow_pinned_record_artifact_get":False},"own grant absent");n+=1
                denied({"provider_artifact_id":999},"provider grant wrong");n+=1
                denied({"record_artifact_id":999},"own grant wrong");n+=1
                denied({"allow_pinned_source_get":True},"unapproved source");n+=1
                denied({"allow_pinned_winflex_get":True},"unapproved tool");n+=1
                denied({"sdk_sha256":"0"*64},"wrong SDK approval");n+=1
                reject(lambda:r.validate(c,fr,r.packet(ar),rr,None,"pgfr_record|19"),"unapproved PG19 slot");n+=1
        pin=r.runtime_pin(15432,{"lib/pg_cron.dll":[1,"a"*64]},{"share/extension/pgfr_record.control":[2,"b"*64]}, {},slot)
        need(pin["pgVersion"]==rc["version"] and pin["serverVersionNum"]==rc["num"] and len(pin["sdk"]["tools"])==6 and pin["smoke"]==r.SMOKE,"same-major six exact tools and fixed SQL");n+=1
    print(f"{n}/{n} next-three synthetic runtime descriptor/frame/pack/scope tests; held historical bytes only, no genuine approval, GET, runtime or dispatch")
if __name__=="__main__":main()
