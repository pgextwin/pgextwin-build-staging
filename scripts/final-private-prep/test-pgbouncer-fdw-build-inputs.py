#!/usr/bin/env python3
"""Five fixed route/actual frame-pack regressions for pgbouncer_fdw PG15-19;
no GET, Windows or true approval. Synthetic package and source fixture bytes only;
actual candidate manifest/adapter/LICENSE/README are locally read.
"""
import contextlib,copy,hashlib,importlib.util,io,json,pathlib,tempfile,time,types,zipfile
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n.replace("-","_"),BASE/(n+".py"))
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=module("pgbouncer-fdw-build-inputs");prep=module("prepare-seq1-dispatch");q=prep.q;tf=module("test-first-five-same-run")
def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError,StopIteration):return
    raise AssertionError("unexpected accepted test fixture")
def pack_json(obj):return q.canonical(obj)+b"\n"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def make_synthetic_upstream(up,d):
    (up/"pgbouncer_fdw.control").write_bytes(b"default_version = '1.4.0'\nrequires = 'dblink'\n")
    (up/"LICENSE.txt").write_bytes((d/"licenses/LICENSE").read_bytes())
    (up/"README.md").write_bytes(b"# pgbouncer_fdw synthetic upstream README\n")
    for grp,prefix in (("sql/tables","t"),("sql/functions","f"),("sql/views","v")):
        gd=up/grp;gd.mkdir(parents=True,exist_ok=True)
        (gd/f"01_{prefix}.sql").write_bytes((f"-- {grp} synthetic sql\n"+("SELECT 1;\n"*1800)).encode("utf-8"))
    ud=up/"updates";ud.mkdir(parents=True,exist_ok=True)
    update_names=[
        "pgbouncer_fdw--0.1--0.2.sql",
        "pgbouncer_fdw--0.2--0.3.sql",
        "pgbouncer_fdw--0.3--0.4.sql",
        "pgbouncer_fdw--0.4--0.5.sql",
        "pgbouncer_fdw--0.5--1.0.sql",
        "pgbouncer_fdw--1.0--1.1.sql",
        "pgbouncer_fdw--1.1--1.1.1.sql",
        "pgbouncer_fdw--1.1.1--1.2.0.sql",
        "pgbouncer_fdw--1.2.0--1.3.0.sql",
        "pgbouncer_fdw--1.3.0--1.4.0.sql",
    ]
    for name in update_names:
        (ud/name).write_bytes(f"-- upgrade {name}\n".encode("utf-8"))
    roster={}
    for p in sorted(up.rglob("*")):
        if p.is_file():
            rel=p.relative_to(up).as_posix()
            raw=p.read_bytes()
            roster[rel]={"bytes":len(raw),"sha256":sha(raw)}
    return roster
def fixture_inner(up,d,roster,facts):
    gen,_=h._concat_sql_components(up,roster)
    data={
        "share/extension/pgbouncer_fdw.control":(up/"pgbouncer_fdw.control").read_bytes(),
        "share/extension/pgbouncer_fdw--1.4.0.sql":gen,
        "LICENSE":(d/"licenses/LICENSE").read_bytes(),
        "PGEXTWIN-README.md":(d/"README.md").read_bytes(),
        "UPSTREAM-README.md":(up/"README.md").read_bytes(),
        "PACKAGE-INFO.json":b"{}",
        "PACKAGE-INFO.txt":b"synthetic",
    }
    for rel in sorted(roster):
        if rel.startswith("updates/pgbouncer_fdw--"):
            data["share/extension/"+rel.split("/",1)[1]]=(up/rel).read_bytes()
    assert set(data)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(facts)
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,"w") as z:
        for k,v in data.items():z.writestr(k,v)
    return bio.getvalue()
def main():
    count=0
    plan=prep.w.fixed_plan()
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and h.SLOTS==q.PGBOUNCER_FDW_SLOTS;count+=1
    assert set(q.SAME_RUN_SLOTS)-set(q.PGBOUNCER_FDW_SLOTS)==set(q.PLLUA_SLOTS+q.HINT_EARLY_SLOTS+q.PGSENTINEL_PG15_SLOTS+q.PGUINT_SLOTS+q.PGSENTINEL_SLOTS+q.SYSTEM_STATS_SLOTS+q.CREDCHECK_SLOTS+q.PG_INCREMENTAL_SLOTS+q.IP4R_SLOTS+q.PG_QUALSTATS_SLOTS+q.VECTOR_SLOTS+q.STORE_PLANS_SLOTS+q.SAFEUPDATE_SLOTS+q.WAL2JSON_SLOTS+q.TDIGEST_SLOTS+q.PG_BACKGROUND_SLOTS+q.PGTT_SLOTS+q.PG_WAIT_SAMPLING_SLOTS+q.PGAUDIT_SLOTS+q.PGTAP_SLOTS+q.TEXTSEARCH_SLOTS+q.VARIABLES_SLOTS+q.BIGM_ORDINARY_SLOTS+q.FAILOVER_SLOTS+q.PLAN_FILTER_SLOTS+q.STATVIZ_SLOTS+q.DBMS_METADATA_SLOTS+q.PERMISSIONS_SLOTS+q.TRACK_SETTINGS_SLOTS+q.FACETING_SLOTS+q.INDEX_ADVISOR_SLOTS+q.JOBMON_SLOTS+q.FIXED_SLOTS+q.CRON_SLOTS+q.PARTMAN_SLOTS+q.RECORD_SLOTS+q.ROARING_SLOTS+q.HTTP_SLOTS+q.HINT_SLOTS+q.BIGM_SLOTS+q.PLPGSQL_CHECK_SLOTS+q.NOTICE_61_SLOTS);count+=1
    for bad in ("pgbouncer_fdw|14","pgbouncer_fdw|20","powa|15","anon|15"):
        reject(lambda:q.route(bad));count+=1
    cand_dir,_,_=h.manifest(ROOT)
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td)
        up=tdp/"upstream";up.mkdir()
        roster=make_synthetic_upstream(up,cand_dir)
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
            sdir=tdp/f"slot_{n}";sdir.mkdir()
            for name,obj in (("source",source),("sdk",sdk),("iso",iso),("live",live)):(sdir/(name+".json")).write_bytes(pack_json(obj))
            folder=sdir/"frame"
            with patch.object(prep,"current_head",return_value=head),contextlib.redirect_stdout(io.StringIO()):
                prep.make_frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=sdir/"live.json",source_reference=sdir/"source.json",
                    sdk_receipt=sdir/"sdk.json",isolation_receipt=sdir/"iso.json",winflex_receipt=None,curl_receipt=None,out=folder,provider_reference=None,
                    producer_frame=None,producer_approval=None))
                raw=(folder/"private-frame.json").read_bytes();frame=q.parse(raw)
                assert frame["planned_source_descriptor_sha256"]==q.sha(pack_json(source)) and frame["actual_source_archive_or_checkout_receipt_sha256"] is None;count+=1
                a0.update(candidate_input_manifest_sha256=q.sha(raw),recorded_epoch=int(time.time()))
                for k in ("allow_pinned_source_get","allow_pinned_get"):
                    bad=copy.deepcopy(a0);bad[k]=False
                    reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",frame,q.sha(raw),bad,q.sha(pack_json(bad))));count+=1
                bad=copy.deepcopy(a0);bad["allow_pinned_provider_artifact_get"]=True
                reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",frame,q.sha(raw),bad,q.sha(pack_json(bad))));count+=1
                bad=copy.deepcopy(a0);bad["source_commit"]="0"*40
                reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",frame,q.sha(raw),bad,q.sha(pack_json(bad))));count+=1
                bad=copy.deepcopy(frame);bad["live_preflight_record"]["same_head_workflow_slot_prior_runs"]=1
                reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",bad,q.sha(raw),a0,q.sha(pack_json(a0))));count+=1
                ticket=sdir/"fixture-approval.json";ticket.write_bytes(pack_json(a0))
                prep.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=folder,approval=ticket,output=sdir/"fixture-dispatch.json"))
                payload=q.parse((sdir/"fixture-dispatch.json").read_bytes());assert payload["slot"]==slot and payload["mode"]=="build_compare" and payload["allow_pinned_get"] is True
                assert set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot)=={"private-frame.json","approval.json","receipts/source.json","receipts/notice.json","receipts/isolation.json","receipts/sdk.json"};count+=1
            facts=h.package_source_facts(ROOT,up,roster,slot)
            assert len(facts)==15 and sum(1 for k in facts if k.startswith("share/extension/"))==12;count+=1
            missing_upd=dict(roster);missing_upd.pop("updates/pgbouncer_fdw--1.3.0--1.4.0.sql")
            reject(lambda:h.package_source_facts(ROOT,up,missing_upd,slot));count+=1
            inner=fixture_inner(up,cand_dir,roster,facts)
            actual_src={"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"],"actualPackageInputFacts":facts}
            rb={"schema":"pgextwin.final-private-build-readback/v1","slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,
                "stage":{"packageBytes":len(inner),"packageSha256":sha(inner)},
                "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
            obs=h.observe_diagnostic(ROOT,slot,inner,actual_src,rb)
            assert obs["status"]=="MATCH_PGBOUNCER_FDW_DECLARED_SQL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY" and obs["verifiedInstallMemberCount"]==12 and obs["verifiedDocumentationMemberCount"]==3 and obs["formalBindingCount"]==0;count+=1
            bad_bio=io.BytesIO()
            with zipfile.ZipFile(io.BytesIO(inner)) as zin, zipfile.ZipFile(bad_bio,"w") as zout:
                for info in zin.infolist():
                    braw=zin.read(info.filename)
                    if info.filename=="share/extension/pgbouncer_fdw--1.4.0.sql":braw+=b"-- tamper\n"
                    zout.writestr(info.filename,braw)
            bad_inner=bad_bio.getvalue()
            bad_rb=copy.deepcopy(rb);bad_rb["stage"]={"packageBytes":len(bad_inner),"packageSha256":sha(bad_inner)}
            reject(lambda:h.observe_diagnostic(ROOT,slot,bad_inner,actual_src,bad_rb));count+=1
    print(f"PGBOUNCER_FDW_BUILD_INPUTS_OK assertions={count} slots=5/5 formalBindingCount=0; no GET/Windows/approval/dispatch")
if __name__=="__main__":main()
