#!/usr/bin/env python3
"""Five fixed route/actual frame-pack and native PE regressions for pgaudit PG15-19;
no GET, Windows or true approval. Synthetic PE/source fixtures only;
actual candidate manifest/adapter/LICENSE are locally read.
"""
import contextlib,copy,hashlib,importlib.util,io,json,pathlib,struct,tempfile,time,types,zipfile
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n.replace("-","_"),BASE/(n+".py"))
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=module("pgaudit-build-inputs");prep=module("prepare-seq1-dispatch");q=prep.q;tf=module("test-first-five-same-run")
def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError,StopIteration):return
    raise AssertionError("unexpected accepted test fixture")
def pack_json(obj):return q.canonical(obj)+b"\n"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def synthetic_pe(symbols):
    raw=bytearray(4096);raw[:2]=b"MZ";pe=128
    def u16(o,v):struct.pack_into("<H",raw,o,v)
    def u32(o,v):struct.pack_into("<I",raw,o,v)
    u32(60,pe);raw[pe:pe+4]=b"PE\0\0";u16(pe+4,0x8664);u16(pe+6,1);u16(pe+20,240)
    opt=pe+24;u16(opt,0x20b);u32(opt+108,16);u32(opt+112,0x1000);u32(opt+116,0x600)
    sec=opt+240;u32(sec+12,0x1000);u32(sec+16,3584);u32(sec+20,512)
    e=512;N=len(symbols);addr=552;names=addr+N*4;ords=names+N*4;cursor=ords+N*2
    rva=lambda p:0x1000+p-512
    u32(e+20,N);u32(e+24,N);u32(e+28,rva(addr));u32(e+32,rva(names));u32(e+36,rva(ords))
    for i,n in enumerate(symbols):
        nb=n.encode("ascii")+b"\0";u32(addr+4*i,0x1800+4*i);u32(names+4*i,rva(cursor));u16(ords+2*i,i)
        raw[cursor:cursor+len(nb)]=nb;cursor+=len(nb)
    return bytes(raw)
def make_synthetic_upstream(up,d,pg_major):
    pin=h.PER_PG[pg_major]
    (up/"pgaudit.control").write_bytes(f"default_version = '{pin['version']}'\n".encode("utf-8"))
    (up/"pgaudit.c").write_bytes(b"PG_FUNCTION_INFO_V1(pgaudit_ddl_command_end);\nPG_FUNCTION_INFO_V1(pgaudit_sql_drop);\n")
    (up/"LICENSE").write_bytes((d/"licenses/LICENSE").read_bytes())
    (up/"README.md").write_bytes(b"# pgAudit synthetic README\n")
    for i in range(pin["sqlCount"]):
        fname=f"pgaudit--{pin['version']}.sql" if i==0 else f"pgaudit--1.{i-1}--1.{i}.sql"
        (up/fname).write_bytes(f"-- synthetic sql {fname}\n".encode("utf-8"))
    roster={}
    for p in sorted(up.rglob("*")):
        if p.is_file():
            rel=p.relative_to(up).as_posix()
            raw=p.read_bytes()
            roster[rel]={"bytes":len(raw),"sha256":sha(raw)}
    return roster
def main():
    count=0
    plan=prep.w.fixed_plan()
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and h.SLOTS==q.PGAUDIT_SLOTS;count+=1
    assert set(q.SAME_RUN_SLOTS)-set(q.PGAUDIT_SLOTS)==set(q.PLLUA_SLOTS+q.HINT_EARLY_SLOTS+q.PGSENTINEL_PG15_SLOTS+q.PGUINT_SLOTS+q.PGSENTINEL_SLOTS+q.SYSTEM_STATS_SLOTS+q.CREDCHECK_SLOTS+q.PG_INCREMENTAL_SLOTS+q.IP4R_SLOTS+q.PG_QUALSTATS_SLOTS+q.VECTOR_SLOTS+q.STORE_PLANS_SLOTS+q.SAFEUPDATE_SLOTS+q.WAL2JSON_SLOTS+q.TDIGEST_SLOTS+q.PG_BACKGROUND_SLOTS+q.PGTT_SLOTS+q.PG_WAIT_SAMPLING_SLOTS+q.PGTAP_SLOTS+q.PGBOUNCER_FDW_SLOTS+q.TEXTSEARCH_SLOTS+q.VARIABLES_SLOTS+q.BIGM_ORDINARY_SLOTS+q.FAILOVER_SLOTS+q.PLAN_FILTER_SLOTS+q.STATVIZ_SLOTS+q.DBMS_METADATA_SLOTS+q.PERMISSIONS_SLOTS+q.TRACK_SETTINGS_SLOTS+q.FACETING_SLOTS+q.INDEX_ADVISOR_SLOTS+q.JOBMON_SLOTS+q.FIXED_SLOTS+q.CRON_SLOTS+q.PARTMAN_SLOTS+q.RECORD_SLOTS+q.ROARING_SLOTS+q.HTTP_SLOTS+q.HINT_SLOTS+q.BIGM_SLOTS+q.PLPGSQL_CHECK_SLOTS+q.NOTICE_61_SLOTS);count+=1
    for bad in ("pgaudit|14","pgaudit|20","powa|15","anon|15"):
        reject(lambda:q.route(bad));count+=1
    cand_dir,_,_=h.manifest(ROOT)
    with tempfile.TemporaryDirectory() as td:
        tdp=pathlib.Path(td)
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
                ticket=sdir/"fixture-approval.json";ticket.write_bytes(pack_json(a0))
                prep.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=folder,approval=ticket,output=sdir/"fixture-dispatch.json"))
                payload=q.parse((sdir/"fixture-dispatch.json").read_bytes());assert payload["slot"]==slot and payload["mode"]=="build_compare" and payload["allow_pinned_get"] is True
                assert set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot)=={"private-frame.json","approval.json","receipts/source.json","receipts/notice.json","receipts/isolation.json","receipts/sdk.json"};count+=1
            up=sdir/"upstream";up.mkdir()
            roster=make_synthetic_upstream(up,cand_dir,n)
            facts=h.package_source_facts(ROOT,up,roster,slot)
            assert facts["requiredExports"]==["Pg_magic_func","_PG_init","pgaudit_ddl_command_end","pgaudit_sql_drop"];count+=1
            pgroot=sdir/"pgsql";(pgroot/"lib").mkdir(parents=True);(pgroot/"share/extension").mkdir(parents=True)
            (pgroot/"lib/postgres.lib").write_bytes(b"synthetic postgres.lib")
            actual_src={"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"],"actualPackageInputFacts":facts}
            before=h.sdk_before(pgroot,slot,actual_src)
            dll_bytes=synthetic_pe(facts["requiredExports"])
            (pgroot/h.DLL).write_bytes(dll_bytes)
            zip_data={h.DLL:dll_bytes,"LICENSE":(cand_dir/"licenses/LICENSE").read_bytes(),"UPSTREAM-README.md":(up/"README.md").read_bytes(),"PACKAGE-INFO.json":b"{}","PACKAGE-INFO.txt":b"synthetic"}
            for dest in facts["installSqlControl"]:
                src_name=dest.split("/",2)[-1]
                raw_m=(up/src_name).read_bytes()
                (pgroot/dest).write_bytes(raw_m)
                zip_data[dest]=raw_m
            bio=io.BytesIO()
            with zipfile.ZipFile(bio,"w") as z:
                for k,v in zip_data.items():z.writestr(k,v)
            inner=bio.getvalue()
            rb={"schema":"pgextwin.final-private-build-readback/v1","slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,
                "stage":{"packageBytes":len(inner),"packageSha256":sha(inner)},
                "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
            obs=h.observe_diagnostic(ROOT,slot,inner,actual_src,rb,pgroot,before)
            assert obs["status"]=="MATCH_PGAUDIT_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY" and obs["actualPeMachine"]=="AMD64" and obs["formalBindingCount"]==0;count+=1
            # Missing required export must reject
            bad_dll=synthetic_pe(["Pg_magic_func","_PG_init"])
            (pgroot/h.DLL).write_bytes(bad_dll)
            bad_zip=dict(zip_data);bad_zip[h.DLL]=bad_dll
            bio2=io.BytesIO()
            with zipfile.ZipFile(bio2,"w") as z:
                for k,v in bad_zip.items():z.writestr(k,v)
            bad_inner=bio2.getvalue()
            bad_rb=copy.deepcopy(rb);bad_rb["stage"]={"packageBytes":len(bad_inner),"packageSha256":sha(bad_inner)}
            reject(lambda:h.observe_diagnostic(ROOT,slot,bad_inner,actual_src,bad_rb,pgroot,before));count+=1
    print(f"PGAUDIT_BUILD_INPUTS_OK assertions={count} slots=5/5 formalBindingCount=0; no GET/Windows/approval/dispatch")
if __name__=="__main__":main()
