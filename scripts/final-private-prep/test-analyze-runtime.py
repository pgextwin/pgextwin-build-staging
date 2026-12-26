#!/usr/bin/env python3
"""Offline synthetic seq38–41 source, exact producer and frame/pack tests.
Retained historical provider bytes are fixtures, never a genuine new custody
record or approval. Analyze own package test is synthetic, no real Git/SDK/CI.
"""
import argparse,copy,importlib.util,io,pathlib,tempfile,types,zipfile
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
a=module("analyze-runtime");r=a.r;b=a.b;f=module("test-record16-runtime");t=module("test-record-next-three-inputs")
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def reject(fn,msg):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(msg)
def fixture(slot,ci,ri,pair):
    rc=a.contract(slot);co,cl,cf,ca=t.producer(rc["cron"],ci,*pair[0]);pr=b.provider_reference(ROOT,co,cl,cf,ca,b.sha(ca),rc["record"])
    ro,rl,rf,ra=f.fixture(rc["record"],ri,*pair[1],pr);re=b.record_output_reference(ROOT,ro,rl,rf,ra,b.sha(ra),pr,rc["record"])
    sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+str(rc["major"]),"platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,
      "actual":{"archive":{"bytes":rc["bytes"],"sha256":rc["sdksha"]},"entryCount":rc["entry_count"],"selectedMemberCount":rc["selection"]["count"],"selectedMemberRosterSha256":rc["selection"]["rosterSha256"]}}
    iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,**{k:True for k in ("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe")}}
    return {"sdk":r.packet(sdk),"isolation":r.packet(iso),"provider":r.packet(pr),"producer-frame":cf,"producer-approval":ca,"record-output":r.packet(re),"record-frame":rf,"record-approval":ra},pr,re
def rec_grant(re):
    return {"allow_pinned_record_artifact_get":True,"record_repository":re["producer_repository"],"record_run":re["producer_run"],"record_artifact_id":re["producer_artifact_id"],"record_head":re["producer_head"],"record_outer_bytes":re["producer_outer_bytes"],"record_outer_sha256":re["producer_outer_sha256"],"record_output_descriptor_sha256":b.sha(r.packet(re))}
def package_test():
    with tempfile.TemporaryDirectory() as td:
        d=pathlib.Path(td);pg=d/"pg";up=d/"src";up.mkdir();(pg/"share/extension").mkdir(parents=True)
        (up/"README.md").write_bytes(b"synthetic not a source checkout")
        expected={n:("synthetic own "+n).encode() for n in a.INSTALL}
        for n,data in expected.items():(pg/n).write_bytes(data)
        expected.update({"LICENSE":(ROOT/"build/extensions/pgfr_analyze/licenses/LICENSE").read_bytes(),"NOTICE":(ROOT/"build/extensions/pgfr_analyze/licenses/NOTICE").read_bytes(),"PGEXTWIN-README.md":(ROOT/"build/extensions/pgfr_analyze/README.md").read_bytes(),"UPSTREAM-README.md":(up/"README.md").read_bytes(),"PACKAGE-INFO.json":b"{}","PACKAGE-INFO.txt":b"synthetic"})
        def inner(entries):
            buf=io.BytesIO()
            with zipfile.ZipFile(buf,"w") as z:
                for n,v in entries.items():z.writestr(n,v)
            return buf.getvalue()
        own,ft=a.own_package_facts(ROOT,up,pg,inner(expected),"pgfr_analyze|16")
        need(len(own)==2 and ft["memberCount"]==8 and ft["runtimeCertified"] is False,"new own roster only fixture")
        reject(lambda:a.own_package_facts(ROOT,up,pg,inner({**expected,"lib/unexpected.dll":b"not real"}),"pgfr_analyze|16"),"extra package member")
        (pg/a.INSTALL[0]).write_bytes(b"different")
        reject(lambda:a.own_package_facts(ROOT,up,pg,inner(expected),"pgfr_analyze|16"),"different installed own bytes")
        return 3
def main():
    ap=argparse.ArgumentParser()
    for major in (16,15,17,18):
        for name in ("cron","record"):ap.add_argument("--"+name+str(major),type=pathlib.Path,required=True)
    args=ap.parse_args();n=0
    for slot,pair in a.PAIRS.items():
        rc=a.contract(slot);major=rc["major"];_,row=a.plan_row(slot);src=b.planned_reference(ROOT,slot)
        need(row["candidate_source"]["upstreamCommit"]==src["sourceCommit"] and src["candidateAdapter"]=={"bytes":4453,"sha256":b.ANALYZE_ADAPTER[1]} and src["actualGitCheckoutVerified"] is False,"exact selected analyze source plan only");n+=1
        ci=t.historical(getattr(args,"cron"+str(major)),rc["cron"]);ri=t.historical(getattr(args,"record"+str(major)),rc["record"])
        rr,pr,re=fixture(slot,ci,ri,pair)
        _,_,m,ar,_,_=f.t.fixture(rc["record"]);head="e"*40;pre=m["live_preflight_record"]
        pre.update(branch_head=head,same_head_workflow_slot={**pre["same_head_workflow_slot"],"head":head,"slot":slot},same_head_workflow_slot_prior_runs=0)
        live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,"windows_x64":True,"guards_independently_reviewed":True,"live_preflight_record":pre}
        with tempfile.TemporaryDirectory() as td:
            temp=pathlib.Path(td);frame=temp/"frame";lp=temp/"live.json";lp.write_bytes(r.packet(live));paths={}
            for k,v in rr.items():
                path=temp/(k+".json");path.write_bytes(v);paths[k.replace("-","_")]=path
            with patch.object(a.prep,"current_head",return_value=head):
                a.frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=lp,out=frame,**paths))
                fr=(frame/"private-frame.json").read_bytes();fm=b.parse(fr);n+=1
                rr={k:(frame/"receipts"/(k+".json")).read_bytes() for k in a.RECEIPTS}
                ar.update(f.provider_grant(pr));ar.update(rec_grant(re));ar.update(slot_key=slot,mode=a.MODE,scope=rc["scope"],workflow_head=head,candidate_input_manifest_sha256=b.sha(fr),source_intake_mode=rc["intake"],allow_pinned_source_get=True,source_git_url=src["sourceGitUrl"],source_commit=src["sourceCommit"],allow_pinned_winflex_get=False,sdk_url=rc["sdkurl"],sdk_sha256=rc["sdksha"])
                apath=temp/"synthetic-approval.json";apath.write_bytes(r.packet(ar));out=temp/"dispatch-fixture.json"
                a.pack(types.SimpleNamespace(expected_commit=head,inputs=frame,approval=apath,output=out))
                payload=b.parse(out.read_bytes());need(payload["slot"]==slot and payload["expected_commit"]==head and payload["mode"]=="runtime_witness" and fm["actual_final_package"] is None and payload["sdk_preflight"].split(":")[1]==rc["scope"] and set(r.decode(payload["private_input_envelope"]))==r.FIELDS,"private analyze runtime input payload");n+=1
                c={"repo":"pgextwin/private-prep","id":123,"ref":pre["branch_ref"],"head":head}
                def denied(updates,why):
                    reject(lambda:a.validate(c,fr,r.packet(dict(ar,**updates)),rr,None,slot),why)
                denied({"slot_key":rc["record"],"mode":r.MODE},"record approval not analyze approval");n+=1
                denied({"allow_pinned_record_artifact_get":False},"own record provider grant absent");n+=1
                denied({"record_artifact_id":999},"wrong record provider artifact");n+=1
                denied({"provider_artifact_id":999},"wrong cron provider artifact");n+=1
                denied({"allow_pinned_source_get":False},"unapproved Git");n+=1
                denied({"allow_pinned_winflex_get":True},"unapproved tool");n+=1
                denied({"sdk_sha256":"0"*64},"wrong SDK approval");n+=1
                invalid,_,_=fixture(slot,ci,ri,((11111,111),(22222,222)));invalid.update(source=rr["source"],notice=rr["notice"])
                reject(lambda:a.receipt_check(invalid,slot,head),"different otherwise valid producer pair");n+=1
                reject(lambda:a.validate(c,fr,r.packet(ar),rr,None,"pgfr_analyze|19"),"unapproved slot");n+=1
    n+=package_test()
    fixed=BASE/"analyze-runtime";full=(fixed/"functional.sql").read_bytes();pre=(fixed/"functional-before-cleanup.sql").read_bytes();post=(fixed/"functional-cleanup.sql").read_bytes()
    need(full==pre+post and b.fact(full)=={"bytes":a.SMOKE["bytes"],"sha256":a.SMOKE["sha256"]} and b.fact(pre)==a.SMOKE["beforeCleanup"] and b.fact(post)==a.SMOKE["cleanup"],"fixed prior real SQL bytes");n+=1
    print(f"{n}/{n} synthetic analyze input and package tests; no actual GET, approval, Windows, runtime or dispatch")
if __name__=="__main__": main()
