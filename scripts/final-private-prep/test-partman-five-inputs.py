#!/usr/bin/env python3
"""Offline selected partman source/adapter and 104-member comparisons.
Historical originals are fixture inputs only, not current producer evidence."""
import argparse,base64,copy,importlib.util,io,pathlib,zipfile
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake");b=module("bridge-first-inputs");w=module("single-slot-final");t=module("test-first-five-same-run")
def need(ok,n):
    if not ok:raise AssertionError(n)
def reject(fn,n):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(n)
def main():
    p=argparse.ArgumentParser();p.add_argument("--retained-dir",type=pathlib.Path,required=True);args=p.parse_args()
    plan=w.fixed_plan();g,lock=b.generation_comparator(ROOT);n=0
    need(b.PARTMAN_SLOTS==q.PARTMAN_SLOTS==("pg_partman|16","pg_partman|15","pg_partman|17","pg_partman|18","pg_partman|19"),"exact selected partman sequence");n+=1
    for seq,slot in enumerate(q.PARTMAN_SLOTS,15):
        planrow=next(x for x in plan["actions"] if x["slot_key"]==slot)
        p,r,f,a,d,rt=t.fixture(slot);f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
        need(rt["sequence"]==planrow["sequence"]==seq and rt["sdk_sha256"]==planrow["sdk_expected"]["sha256"] and rt["source_commit"]==planrow["candidate_source"]["upstreamCommit"],"exact fixed source/SDK");n+=1
        ref=b.planned_reference(ROOT,slot)
        need(ref["candidateManifest"]["sha256"]==planrow["candidate_source"]["virtualSelectedManifestSha256"] and ref["candidateAdapter"]=={"bytes":6420,"sha256":b.PARTMAN_ADAPTER[1]} and len(ref["noticeInputRoster"])==1 and ref["sourceArchive"] is None and ref["actualGitCheckoutVerified"] is False,"actual candidate selected adapter/source-plan/license");n+=1
        bad=copy.deepcopy(ref);bad["candidateAdapter"]["sha256"]="0"*64
        reject(lambda:b.source_reference(ROOT,bad,slot),"changed selected adapter descriptor");n+=1
        v=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)["input_values"]
        need(v["allow_source_get"] is True and not v["allow_winflex_get"] and not v["allow_prior_artifact"] and not v["allow_runtime_witness"],"build-only permission");n+=1
        raw={k:base64.b64encode(b"{}").decode() for k in q.fields_for(slot)}
        need(set(q.read_files(q.canonical(raw).decode(),slot))==q.fields_for(slot),"bounded exact partman input roster");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_source_get=False),d),"genuine slot source grant required");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,sdk_sha256="0"*64),d),"different SDK grant");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_winflex_get=True),d),"no WinFlex");n+=1
        row=next(x for x in lock["slots"] if x["slot_key"]==slot);outer=(args.retained_dir/(str(row["artifact_id"])+".zip")).read_bytes()
        need(b.pair(outer)==[row["outer_bytes"],row["outer_sha256"]],"actual retained original outer exact");n+=1
        with zipfile.ZipFile(io.BytesIO(outer)) as z:
            need(z.testzip() is None,"actual retained outer CRC");inner=z.read(row["inner_name"])
        need(b.pair(inner)==[row["inner_bytes"],row["inner_sha256"]],"actual retained inner exact");n+=1
        generated,provider=b.compare_partman(ROOT,slot,inner)
        need(generated["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY" and generated["candidate_install_member_count"]==104 and generated["slot_key"]==slot and "lib/pg_partman_bgw.dll" in row["install_members"],"actual retained 104/104 including native BGW");n+=1
        if slot==q.PARTMAN_SLOTS[-1]:
            need(provider is None,"PG19 not a new bridge provider");n+=1
        else:
            need(provider["provider_slot_key"]==slot and provider["sameProviderInstallBytesOnly"] is True and provider["actualInstallMemberCount"]==104 and provider["actualInstallRosterSha256"]==generated["candidate_install_roster_sha256"],"actual bridge 104-member parity");n+=1
        other=next(x for x in q.PARTMAN_SLOTS if x!=slot)
        diff,_=b.compare_partman(ROOT,other,inner)
        need(diff["comparison"]=="INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED","wrong-major retained input distinct");n+=1
    reject(lambda:q.route("pg_partman|14"),"not an authorized fixed slot");n+=1
    reject(lambda:b.compare_partman(ROOT,b.CRON,b""),"not another provider route");n+=1
    print(f"{n}/{n} fixed partman local source/approval/actual retained 5*104 comparisons; no GET, Windows, build or actual approval")
if __name__=="__main__":main()
