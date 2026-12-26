#!/usr/bin/env python3
"""Offline same-run pg_hint_plan PG17/18/19 inputs; retained packages only."""
import argparse,base64,copy,importlib.util,io,pathlib,tempfile,types,time,zipfile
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
    ap=argparse.ArgumentParser();ap.add_argument("--retained-dir",type=pathlib.Path,required=True);args=ap.parse_args()
    plan=w.fixed_plan();c,lock=b.generation_comparator(ROOT);prepare=module("prepare-seq1-dispatch");n=0
    need(q.HINT_SLOTS==b.HINT_SLOTS==("pg_hint_plan|17","pg_hint_plan|18","pg_hint_plan|19"),"fixed hint slots only");n+=1
    host=module("host-intake-9");_,_,_,specs=host.contract();s=specs["winflex"]
    need([s["bytes"],s["sha256"]]==b.HINT_WINFLEX_ARCHIVE and s["officialOrigin"]==q.WIN_URL,"exact host WinFlex archive");n+=1
    for seq,slot in enumerate(b.HINT_SLOTS,34):
        r0=next(x for x in plan["actions"] if x["slot_key"]==slot);rt=q.route(slot)
        major=rt["major"];ver,commit=b.HINT_UPSTREAM[major][1:]
        need(rt["sequence"]==r0["sequence"]==seq and rt["sdk_sha256"]==r0["sdk_expected"]["sha256"] and
             rt["source_commit"]==commit==r0["candidate_source"]["upstreamCommit"] and rt["needsWinflex"] is True,"fixed source/sdk/WinFlex");n+=1
        ref=b.planned_reference(ROOT,slot);need(ref["candidateManifest"]["sha256"]==b.PINS[slot]["manifest"][1] and len(ref["noticeInputRoster"])==3 and
          ref["noticeInputRoster"]["licenses/FLEX-COPYING"]["origin"]=="packaging" and ref["sourceArchive"] is None and ref["actualGitCheckoutVerified"] is False,"exact per-major local intake and notice");n+=1
        bad=copy.deepcopy(ref);bad["sourceCommit"]="0"*40
        reject(lambda:b.source_reference(ROOT,bad,slot),"wrong source ref");n+=1
        p,r,f,a,d,_=t.fixture(slot);f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
        f["host"].pop("pg_tle_local_intake_wired",None);f["host"].update(hint_separate_local_intake_wired=True,hint_flex_version_expected="2.6.4")
        v=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)["input_values"]
        need(v["allow_source_get"] is True and v["allow_winflex_get"] is True and not v["allow_prior_artifact"] and not v["allow_runtime_witness"],"build-only exact hint grant");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_winflex_get=False),d),"missing true WinFlex grant");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,winflex_sha256="0"*64),d),"wrong WinFlex hash");n+=1
        bad=copy.deepcopy(f);bad["host"]["hint_flex_version_expected"]="2.5.24"
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",bad,d,a,d),"correct executable version distinct from archive version");n+=1
        with tempfile.TemporaryDirectory() as td:
            path=pathlib.Path(td);head="a"*40;prepare.current_head=lambda expected:head
            live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,"windows_x64":True,"guards_independently_reviewed":True,
                  "live_preflight_record":dict(f["live_preflight_record"],observed_epoch=int(time.time()))}
            def prior(key):
                return {"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":key,"platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0}
            iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,
                 **dict.fromkeys(("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe"),True)}
            for name,obj in (("live",live),("source",ref),("sdk",prior("sdk:"+str(major))),("iso",iso),("winflex",prior("winflex"))):
                (path/(name+".json")).write_bytes(q.canonical(obj)+b"\n")
            frame=path/"frame";prepare.make_frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=path/"live.json",source_reference=path/"source.json",sdk_receipt=path/"sdk.json",isolation_receipt=path/"iso.json",
              provider_reference=None,producer_frame=None,producer_approval=None,winflex_receipt=path/"winflex.json",curl_receipt=None,out=frame))
            raw=(frame/"private-frame.json").read_bytes();m=q.parse(raw)
            need(m["host"]["hint_separate_local_intake_wired"] is True and m["host"]["hint_flex_version_expected"]=="2.6.4" and "pg_tle_local_intake_wired" not in m["host"],"separate hint intake frame");n+=1
            a["candidate_input_manifest_sha256"]=q.sha(raw);(path/"approval.json").write_bytes(q.canonical(a)+b"\n")
            prepare.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=frame,approval=path/"approval.json",output=path/"dispatch.json"))
            payload=q.parse((path/"dispatch.json").read_bytes())
            need(set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot) and payload["slot"]==slot and payload["mode"]=="build_compare","actual local frame/pack code with synthetic receipt/approval");n+=1
        old=next(x for x in lock["slots"] if x["slot_key"]==slot)
        outer=(args.retained_dir/("practical2-generation-"+str(old["artifact_id"])+".zip")).read_bytes()
        need(b.pair(outer)==[old["outer_bytes"],old["outer_sha256"]],"actual retained outer");n+=1
        with zipfile.ZipFile(io.BytesIO(outer)) as z:
            need(z.testzip() is None,"outer CRC");inner=z.read(old["inner_name"])
        need(b.pair(inner)==[old["inner_bytes"],old["inner_sha256"]],"actual retained inner");n+=1
        with zipfile.ZipFile(io.BytesIO(inner)) as z:need(z.testzip() is None,"inner CRC")
        dll=old["install_members"]["lib/pg_hint_plan.dll"]
        # Synthetic report fields join only to actual retained DLL; newly
        # generated source and Windows behavior have not been observed.
        def fact(v):return {"bytes":v[0],"sha256":v[1]}
        source={"actualGitCheckoutVerified":True,"actualCommit":commit,"hintQueryScanInput":{"bytes":10,"sha256":"a"*64}}
        report={"schema":"pgextwin.hint-private-build-observation/v1","extension":"pg_hint_plan","pgMajor":major,"winFlexVersion":"2.6.4",
          "winFlexArchive":fact(b.HINT_WINFLEX_ARCHIVE),"winFlexExe":fact(b.HINT_WINFLEX_EXE),"queryScanInput":source["hintQueryScanInput"],
          "generatedQueryScan":{"bytes":500,"sha256":"b"*64},"dll":fact(dll),"requiredExports":["Pg_magic_func","_PG_init"],"c11":major==19,"runtimeExecuted":False,"formalBindingCount":0}
        got=b.compare_hint(ROOT,slot,inner,source,report)
        need(got["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY" and got["candidate_install_member_count"]=={17:32,18:34,19:35}[major],"actual retained same-major install comparison");n+=1
        bad=copy.deepcopy(report);bad["queryScanInput"]["sha256"]="0"*64
        badsource=copy.deepcopy(source);badsource["hintQueryScanInput"]["sha256"]="a"*64
        reject(lambda:b.compare_hint(ROOT,slot,inner,badsource,bad),"scanner input not joined");n+=1
        bad=copy.deepcopy(report);bad["dll"]["sha256"]="0"*64
        reject(lambda:b.compare_hint(ROOT,slot,inner,source,bad),"DLL mismatch");n+=1
    reject(lambda:q.route("pg_hint_plan|16"),"PG15/16 core route not authorized by this PR");n+=1
    print(f"{n}/{n} fixed hint-route fixtures; actual retained 32+34+35 install members; scanner report synthetic; no new GET, approval, build or runtime")
if __name__=="__main__":main()
