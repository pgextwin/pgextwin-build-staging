#!/usr/bin/env python3
"""Five fixed route/actual frame-pack regressions; no GET, Windows or true approval.
Synthetic package and source fixture bytes only; actual candidate LICENSE/README are locally read.
"""
import argparse,base64,contextlib,copy,hashlib,importlib.util,io,json,pathlib,tempfile,time,types,zipfile
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=module("jobmon-build-inputs");prep=module("prepare-seq1-dispatch");q=prep.q;tf=module("test-first-five-same-run")
def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError,StopIteration):return
    raise AssertionError("unexpected accepted test fixture")
def pack_json(obj):return q.canonical(obj)+b"\n"
def fixture_inner(n):
    d,m,_=h.manifest(ROOT)
    data={row["destination"]:b"synthetic fixture only\n" for row in m["packaging"]["files"] if row["source"]=="upstream"}
    license_raw=(d/"licenses/LICENSE").read_bytes()
    data.update({"LICENSE":license_raw,"PGEXTWIN-README.md":(d/"README.md").read_bytes(),
                 "UPSTREAM-README.md":b"synthetic README prefix\n"+license_raw,
                 "share/extension/pg_jobmon--1.4.1.sql":(d/h.GENERATED_PATH).read_bytes()})
    data.update({"PACKAGE-INFO.json":b"{}","PACKAGE-INFO.txt":b"synthetic"})
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,"w") as z:
        for k,v in data.items():z.writestr(k,v)
    return bio.getvalue()
def main():
    count=0
    plan=prep.w.fixed_plan()
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and h.SLOTS==q.JOBMON_SLOTS;count+=1
    assert set(q.SAME_RUN_SLOTS)-set(q.JOBMON_SLOTS)==set(q.PLLUA_SLOTS+q.HINT_EARLY_SLOTS+q.PGSENTINEL_PG15_SLOTS+q.PGUINT_SLOTS+q.PGSENTINEL_SLOTS+q.SYSTEM_STATS_SLOTS+q.CREDCHECK_SLOTS+q.PG_INCREMENTAL_SLOTS+q.IP4R_SLOTS+q.PG_QUALSTATS_SLOTS+q.VECTOR_SLOTS+q.PGBOUNCER_FDW_SLOTS+q.PGTAP_SLOTS+q.PGAUDIT_SLOTS+q.PG_WAIT_SAMPLING_SLOTS+q.PGTT_SLOTS+q.PG_BACKGROUND_SLOTS+q.TDIGEST_SLOTS+q.WAL2JSON_SLOTS+q.SAFEUPDATE_SLOTS+q.STORE_PLANS_SLOTS+q.TEXTSEARCH_SLOTS+q.VARIABLES_SLOTS+q.BIGM_ORDINARY_SLOTS+q.FAILOVER_SLOTS+q.PLAN_FILTER_SLOTS+q.STATVIZ_SLOTS+q.DBMS_METADATA_SLOTS+q.PERMISSIONS_SLOTS+q.TRACK_SETTINGS_SLOTS+q.FACETING_SLOTS+q.INDEX_ADVISOR_SLOTS+q.FIXED_SLOTS+q.CRON_SLOTS+q.PARTMAN_SLOTS+q.RECORD_SLOTS+q.ROARING_SLOTS+q.HTTP_SLOTS+q.HINT_SLOTS+q.BIGM_SLOTS+q.PLPGSQL_CHECK_SLOTS+q.NOTICE_61_SLOTS);count+=1
    for bad in ("pg_jobmon|14","pg_jobmon|20","pgtap|14","anon|15"):
        reject(lambda:q.route(bad));count+=1
    for slot in h.SLOTS:
        n=int(slot.rsplit("|",1)[1]);rt=h.route(slot);p,row=prep.row_plan(slot)
        assert row["kind"]=="BUILD_COMPARE" and row["depends_on_provider_slots"]==[] and rt["needsWinflex"] is False;count+=1
        source=h.planned_reference(ROOT,slot);assert q.source_reference(ROOT,source,slot)==source and source["actualGitCheckoutVerified"] is False;count+=1
        bogus=copy.deepcopy(source);bogus["sourceCommit"]="0"*40
        reject(lambda:q.source_reference(ROOT,bogus,slot));count+=1
        _,_,f,a0,_,_=tf.fixture(slot);head="a"*40
        a0.update(allow_pinned_curl_get=False,allow_pinned_meson_ninja_get=False,allow_pinned_h3_core_fetch_get=False,
                  allow_pinned_plpgsql_tool_wheels_get=False)
        live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,
              "windows_x64":True,"guards_independently_reviewed":True,"live_preflight_record":dict(f["live_preflight_record"],observed_epoch=int(time.time()))}
        sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+str(n),
             "platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,
             "actual":{"archive":{"bytes":row["sdk_expected"]["bytes"],"sha256":rt["sdk_sha256"]},"entryCount":row["sdk_expected"]["entryCount"]}}
        iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,
             **dict.fromkeys(("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe"),True)}
        with tempfile.TemporaryDirectory() as td:
            d=pathlib.Path(td)
            for name,obj in (("source",source),("sdk",sdk),("iso",iso),("live",live)):(d/(name+".json")).write_bytes(pack_json(obj))
            folder=d/"frame"
            with patch.object(prep,"current_head",return_value=head),contextlib.redirect_stdout(io.StringIO()):
                prep.make_frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=d/"live.json",source_reference=d/"source.json",
                    sdk_receipt=d/"sdk.json",isolation_receipt=d/"iso.json",winflex_receipt=None,curl_receipt=None,out=folder,provider_reference=None,
                    producer_frame=None,producer_approval=None))
                raw=(folder/"private-frame.json").read_bytes();frame=q.parse(raw)
                assert frame["planned_source_descriptor_sha256"]==q.sha(pack_json(source)) and frame["actual_source_archive_or_checkout_receipt_sha256"] is None;count+=1
                a0.update(candidate_input_manifest_sha256=q.sha(raw),recorded_epoch=int(time.time()))
                # Local ephemeral fixture ticket; not a real approval.
                for k in ("allow_pinned_source_get","allow_pinned_get"):
                    bad=copy.deepcopy(a0);bad[k]=False
                    reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",frame,q.sha(raw),bad,q.sha(pack_json(bad))));count+=1
                bad=copy.deepcopy(a0);bad["allow_pinned_provider_artifact_get"]=True
                reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",frame,q.sha(raw),bad,q.sha(pack_json(bad))));count+=1
                bad=copy.deepcopy(a0);bad["source_commit"]="0"*40
                reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",frame,q.sha(raw),bad,q.sha(pack_json(bad))));count+=1
                bad=copy.deepcopy(frame);bad["live_preflight_record"]["same_head_workflow_slot_prior_runs"]=1
                reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",bad,q.sha(raw),a0,q.sha(pack_json(a0))));count+=1
                ticket=d/"fixture-approval.json";ticket.write_bytes(pack_json(a0))
                prep.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=folder,approval=ticket,output=d/"fixture-dispatch.json"))
                payload=q.parse((d/"fixture-dispatch.json").read_bytes());assert payload["slot"]==slot and payload["mode"]=="build_compare" and payload["allow_pinned_get"] is True
                assert set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot)=={"private-frame.json","approval.json","receipts/source.json","receipts/notice.json","receipts/isolation.json","receipts/sdk.json"};count+=1
        # Explicit synthetic package and source/readback fixture only, not Run evidence.
        raw=fixture_inner(n)
        with tempfile.TemporaryDirectory() as td:
            up=pathlib.Path(td);roster={}
            candidate,m,_=h.manifest(ROOT)
            paths={p["destination"]:p["path"] for p in m["packaging"]["files"] if p["source"]=="upstream"}
            paths["UPSTREAM-README.md"]="README.md"
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                for name,src in paths.items():
                    data=z.read(name);(up/src).parent.mkdir(parents=True,exist_ok=True)
                    (up/src).write_bytes(data);roster[src]=h.fact(data)
            facts=h.package_source_facts(ROOT,up,roster,slot)
            assert len(facts)==32 and len([x for x in facts if x.startswith("share/extension/")])==29;count+=1
            missing=dict(roster);missing.pop("updates/pg_jobmon--1.4.0--1.4.1.sql")
            reject(lambda:h.package_source_facts(ROOT,up,missing,slot));count+=1
            original=(up/"README.md").read_bytes()
            badreadme=b"synthetic marker missing";(up/"README.md").write_bytes(badreadme);badroster=dict(roster);badroster["README.md"]=h.fact(badreadme)
            reject(lambda:h.package_source_facts(ROOT,up,badroster,slot));count+=1
            (up/"README.md").write_bytes(original)
        source_fixture={"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"],"actualPackageInputFacts":facts}
        rb={"schema":"pgextwin.final-private-build-readback/v1","slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,
            "stage":{"packageBytes":len(raw),"packageSha256":h.sha(raw)},"result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
        out=h.observe_diagnostic(ROOT,slot,raw,source_fixture,rb)
        assert out["formalBindingCount"]==0 and out["verifiedInstallMemberCount"]==29 and out["actualRuntimeCertified"] is False and out["runtimeDependencyClosed"] is False and out["runtimeDependency"]=="dblink" and out["upstreamRegenerationCertified"] is False and out["candidateGeneratedSql"]==h.GENERATED;count+=1
        bad=copy.deepcopy(source_fixture);bad["actualPackageInputFacts"]["share/extension/pg_jobmon.control"]["sha256"]="0"*64
        reject(lambda:h.observe_diagnostic(ROOT,slot,raw,bad,rb));count+=1
        bad=copy.deepcopy(source_fixture);bad["actualPackageInputFacts"]["share/extension/pg_jobmon--1.4.1.sql"]["sha256"]="0"*64
        reject(lambda:h.observe_diagnostic(ROOT,slot,raw,bad,rb));count+=1
        bad=copy.deepcopy(rb);bad["formalBindingCount"]=1
        reject(lambda:h.observe_diagnostic(ROOT,slot,raw,source_fixture,bad));count+=1
    print(f"PASS {count}/{count} exact five route/frame/pack and declared ZIP fixture checks; synthetic fixtures=5/5; new real Git/Windows/approval/dispatch=0")
if __name__=="__main__":main()
