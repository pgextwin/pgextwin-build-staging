#!/usr/bin/env python3
"""Local input and component regression only: actual old bytes as fixtures."""
import argparse, copy, importlib.util, io, pathlib, tempfile, types, zipfile, json
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent; ROOT=BASE.parents[1]
def mod(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
p=mod("plpgsql-check-inputs");prep=mod("prepare-seq1-dispatch");q=prep.q;w=prep.w;tf=mod("test-first-five-same-run")
def packet(v):return q.canonical(v)+b"\n"
def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError("Unexpected acceptance")
def old_inner(path,old):
    raw=path.read_bytes();assert p.fact(raw)=={"bytes":old["historicalSupply"]["bytes"],"sha256":old["historicalSupply"]["sha256"]}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        inner=z.read(next(n for n in z.namelist() if n.endswith(".zip")))
    assert p.fact(inner)==old["oldInner"];return inner
def diagnostic_fixture(inner,row):
    major=row["pg_major"]
    with zipfile.ZipFile(io.BytesIO(inner)) as z:files={n:z.read(n) for n in z.namelist()}
    raw=files["PACKAGE-INFO.txt"];fixed=raw.replace(b"License:             BSD 3-Clause; see LICENSE",b"License:             MIT (see LICENSE)")
    assert fixed!=raw;files["PACKAGE-INFO.txt"]=fixed
    files["PACKAGE-INFO.json"]=packet({"schema":"pgextwin.unsigned-diagnostic-package/v1","extension":"plpgsql_check","upstreamCommit":p.COMMIT,"postgresql":{"major":major,"version":row["pg_version"],"distribution":"EDB binaries","archiveSha256":row["sdk_expected"]["sha256"]},"candidateHead":"f"*40,"formalBindingCount":0,"runtimeExecuted":False})
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for n,b in files.items():z.writestr(n,b)
    return buf.getvalue(),files
def main():
    a=argparse.ArgumentParser();a.add_argument("--retained-root",type=pathlib.Path,required=True);v=a.parse_args();n=0
    fn={15:"plpgsql-check-license-audit-private/plpgsql-check-pg15-retained-17425962586.zip",16:"plpgsql-check-pg16-samebyte-diagnostic-private/retained-old.zip",17:"plpgsql-check-license-audit-private/plpgsql-check-pg17-retained-17426001895.zip",18:"plpgsql-check-license-audit-private/plpgsql-check-pg18-retained-17425956316.zip",19:"plpgsql-check-license-audit-private/plpgsql-check-pg19-retained-17426345642.zip"}
    for slot in p.SLOTS:
        r=p.route(slot);major=r["major"];plan,row=prep.row_plan(slot);reader,old=p.review(ROOT,major)
        source=p.planned_reference(ROOT,slot);assert row["slot_key"]==slot and row["kind"]=="BUILD_COMPARE" and row["sdk_expected"]["sha256"]==r["sdk_sha256"] and source["actualGitCheckoutVerified"] is False;n+=1
        reject(lambda:p.source_reference(ROOT,dict(source,sourceCommit="0"*40),slot));n+=1
        _,_,base,approval,_,_=tf.fixture("pg_bigm|15");head="f"*40
        pre=base["live_preflight_record"];pre.update(branch_head=head,same_head_workflow_slot={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":slot})
        live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,"windows_x64":True,"guards_independently_reviewed":True,"live_preflight_record":pre}
        sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+str(major),"platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,"actual":{"archive":{"bytes":row["sdk_expected"]["bytes"],"sha256":row["sdk_expected"]["sha256"]},"entryCount":row["sdk_expected"]["entryCount"]}}
        iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,**{k:True for k in ("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe")}}
        with tempfile.TemporaryDirectory() as td:
            tmp=pathlib.Path(td);lp=tmp/"live.json";lp.write_bytes(packet(live));sr=tmp/"source.json";sr.write_bytes(packet(source));sp=tmp/"sdk.json";sp.write_bytes(packet(sdk));ip=tmp/"isolation.json";ip.write_bytes(packet(iso))
            frame=tmp/"frame"
            with patch.object(prep,"current_head",return_value=head):
                prep.make_frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=lp,source_reference=sr,sdk_receipt=sp,isolation_receipt=ip,out=frame,winflex_receipt=None,curl_receipt=None,provider_reference=None,producer_frame=None,producer_approval=None))
                fr=(frame/"private-frame.json").read_bytes();m=q.parse(fr);n+=1
                approval.update(slot_key=slot,mode="BUILD_COMPARE",scope=row["planned_scope"],workflow_head=head,candidate_input_manifest_sha256=p.sha(fr),source_intake_mode=r["mode"],source_git_url=r["source_url"],source_commit=r["source_commit"],sdk_url=r["sdk_url"],sdk_sha256=r["sdk_sha256"],allow_pinned_winflex_get=False,allow_pinned_plpgsql_tool_wheels_get=True,plpgsql_tool_wheels=p.WHEELS)
                for bad in (dict(approval,allow_pinned_plpgsql_tool_wheels_get=False),dict(approval,plpgsql_tool_wheels=list(reversed(p.WHEELS))),dict(approval,source_commit="0"*40)):
                    ar=packet(bad);reject(lambda:w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",m,p.sha(fr),bad,p.sha(ar)));n+=1
                reject(lambda:p.acquire_wheels(None,tmp,slot,dict(approval,allow_pinned_plpgsql_tool_wheels_get=False)));n+=1
                ap=tmp/"genuine-fixture.json";ap.write_bytes(packet(approval));out=tmp/"dispatch.json"
                prep.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=frame,approval=ap,output=out))
                payload=q.parse(out.read_bytes());assert payload["slot"]==slot and payload["mode"]=="build_compare" and set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot);n+=1
        inner=old_inner(v.retained_root/fn[major],old);dg,files=diagnostic_fixture(inner,row);n+=1
        src={"actualGitCheckoutVerified":True,"actualCommit":p.COMMIT,"actualSourceFacts":{n:p.fact(files[n]) for n in ("LICENSE","UPSTREAM-README.md","share/extension/plpgsql_check.control","share/extension/plpgsql_check--2.12.sql")}}
        rb={"schema":"pgextwin.final-private-build-readback/v1","slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,"commit":"f"*40,"stage":{"packageSha256":p.sha(dg),"packageBytes":len(dg),"sdkSha256":row["sdk_expected"]["sha256"]}}
        obs=p.compare_diagnostic(ROOT,slot,dg,src,rb)
        assert obs["status"]=="MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE_DIAGNOSTIC_ONLY" and obs["installComparisonToHistoricalReference"]=="SAME_MEMBER_PATHS_AND_BYTES" and obs["actualFinalMetadataBinding"] is False;n+=1
        wrong=copy.deepcopy(rb);wrong["stage"]["packageSha256"]="0"*64;reject(lambda:p.compare_diagnostic(ROOT,slot,dg,src,wrong));n+=1
    reject(lambda:p.route("plpgsql_check|20"));n+=1
    print(f"{n}/{n} fixed plpgsql_check local frame/pack and component checks; historical bytes as fixtures, no real wheel GET, build, Windows or dispatch")
if __name__=="__main__":main()
