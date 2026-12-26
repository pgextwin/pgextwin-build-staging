#!/usr/bin/env python3
"""Offline seq37 exact route and retained real DLL/package comparison. No new GET."""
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
    slot="pg_bigm|15";plan=w.fixed_plan();row=next(x for x in plan["actions"] if x["slot_key"]==slot);rt=q.route(slot)
    prepare=module("prepare-seq1-dispatch");n=0
    need(q.BIGM_SLOTS==b.BIGM_SLOTS==(slot,) and row["sequence"]==rt["sequence"]==37 and rt["sdk_sha256"]==row["sdk_expected"]["sha256"] and rt["source_commit"]==row["candidate_source"]["upstreamCommit"] and rt["needsWinflex"] is False,"exact seq37 only");n+=1
    reject(lambda:b.route("pg_bigm|16"),"other majors are not seq37 generation scope");n+=1
    ref=b.planned_reference(ROOT,slot)
    need(ref["candidateManifest"]["sha256"]==row["candidate_source"]["virtualSelectedManifestSha256"] and ref["candidateAdapter"]==dict(zip(("bytes","sha256"),b.BIGM_ADAPTER)) and ref["candidateCMake"]==dict(zip(("bytes","sha256"),b.BIGM_CMAKE)) and ref["candidateExportDefinition"]==dict(zip(("bytes","sha256"),b.BIGM_DEF)) and len(ref["noticeInputRoster"])==1 and ref["actualGitCheckoutVerified"] is False,"actual selected manifest/adapter/CMake/definition/license");n+=1
    bad=copy.deepcopy(ref);bad["candidateExportDefinition"]["sha256"]="0"*64
    reject(lambda:b.source_reference(ROOT,bad,slot),"wrong definition descriptor");n+=1
    p,r,f,a,d,_=t.fixture(slot);f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
    v=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)["input_values"]
    need(v["allow_source_get"] is True and not v["allow_prior_artifact"] and not v["allow_winflex_get"] and not v["allow_runtime_witness"],"build only");n+=1
    reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_source_get=False),d),"true source grant required");n+=1
    reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,sdk_sha256="0"*64),d),"wrong SDK grant");n+=1
    reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_winflex_get=True),d),"WinFlex not authorized");n+=1
    reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_curl_get=True),d),"curl not authorized");n+=1
    with tempfile.TemporaryDirectory() as td:
        path=pathlib.Path(td);head="a"*40;prepare.current_head=lambda expected:head
        live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,"windows_x64":True,"guards_independently_reviewed":True,
              "live_preflight_record":dict(f["live_preflight_record"],observed_epoch=int(time.time()))}
        sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:15","platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0}
        iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,
             **dict.fromkeys(("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe"),True)}
        for name,obj in (("live",live),("source",ref),("sdk",sdk),("iso",iso)):(path/(name+".json")).write_bytes(q.canonical(obj)+b"\n")
        frame=path/"frame";prepare.make_frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=path/"live.json",source_reference=path/"source.json",sdk_receipt=path/"sdk.json",isolation_receipt=path/"iso.json",provider_reference=None,producer_frame=None,producer_approval=None,winflex_receipt=None,curl_receipt=None,out=frame))
        raw=(frame/"private-frame.json").read_bytes();a["candidate_input_manifest_sha256"]=q.sha(raw);(path/"approval.json").write_bytes(q.canonical(a)+b"\n")
        prepare.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=frame,approval=path/"approval.json",output=path/"dispatch.json"))
        payload=q.parse((path/"dispatch.json").read_bytes())
        need(set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot) and payload["slot"]==slot and payload["mode"]=="build_compare","actual frame/pack code with synthetic receipt/approval");n+=1
    c,lock=b.generation_comparator(ROOT);old=next(x for x in lock["slots"] if x["slot_key"]==slot)
    outer=(args.retained_dir/("practical2-generation-"+str(old["artifact_id"])+".zip")).read_bytes()
    need(b.pair(outer)==[old["outer_bytes"],old["outer_sha256"]],"actual retained outer");n+=1
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        need(z.testzip() is None,"outer CRC");inner=z.read(old["inner_name"])
    need(b.pair(inner)==[old["inner_bytes"],old["inner_sha256"]],"actual retained inner");n+=1
    with zipfile.ZipFile(io.BytesIO(inner)) as z:need(z.testzip() is None,"inner CRC");dll=z.read("lib/pg_bigm.dll")
    # Test the actual retained DLL plus a synthetic source receipt, not a new execution.
    source={"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"]}
    got,obs=b.compare_bigm(ROOT,slot,inner,source)
    need(got["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY" and got["candidate_install_member_count"]==5 and obs["actualDll"]==b.fact(dll) and "_PG_init" in obs["requiredExports"] and obs["runtimeExecuted"] is False,"actual retained five-member comparison/export table");n+=1
    reject(lambda:b.compare_bigm(ROOT,slot,inner,dict(source,actualCommit="0"*40)),"wrong source scope");n+=1
    # Change only the actual retained export name in a synthetic mutated image.
    need(b"_PG_init\0" in dll,"retained native init export");n+=1
    changed=dll.replace(b"_PG_init\0",b"_PG_XXXX\0",1)
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        out=io.BytesIO()
        with zipfile.ZipFile(out,"w") as zn:
            for name in z.namelist():zn.writestr(name,changed if name=="lib/pg_bigm.dll" else z.read(name))
    reject(lambda:b.compare_bigm(ROOT,slot,out.getvalue(),source),"missing native init export");n+=1
    reject(lambda:b.bigm_named_exports(b"not a PE"),"not an actual PE");n+=1
    print(f"{n}/{n} seq37 fixtures and actual retained five-member install/export comparison, synthetic new approval/source; no actual new GET/build/runtime")
if __name__=="__main__":main()
