#!/usr/bin/env python3
"""Five fixed route/actual frame-pack regressions; no GET, Windows or true approval.
Synthetic fixture and optional actual historical DLL/ZIP (not new Run).
"""
import argparse,base64,contextlib,copy,hashlib,importlib.util,io,json,pathlib,tempfile,time,types,zipfile,struct
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=module("pgtt-build-inputs");prep=module("prepare-seq1-dispatch");q=prep.q;tf=module("test-first-five-same-run")
def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError,StopIteration):return
    raise AssertionError("unexpected accepted test fixture")
def pack_json(obj):return q.canonical(obj)+b"\n"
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
        n=n.encode("ascii")+b"\0";u32(addr+4*i,0x1800+4*i);u32(names+4*i,rva(cursor));u16(ords+2*i,i)
        raw[cursor:cursor+len(n)]=n;cursor+=len(n)
    return bytes(raw)
def fixture_inner(n):
    d,m,_=h.manifest(ROOT)
    data={h.DLL:synthetic_pe(h.selected_spec(d)["exports"]),
          "LICENSE":(d/"licenses/COPYING").read_bytes(),"PGEXTWIN-README.md":(d/"README.md").read_bytes(),
          "UPSTREAM-README.md":b"synthetic README","pgtt.md":b"synthetic upstream doc",
          "AUTHORS":b"synthetic AUTHORS","CONTRIBUTORS":b"synthetic CONTRIBUTORS",
          "PACKAGE-INFO.json":b"{}","PACKAGE-INFO.txt":b"synthetic"}
    for name in h.install_sql_rules(m):
        data[name]=b"default_version = '4.6.0'\n" if name==h.CONTROL else b"-- synthetic SQL\n"
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,"w") as z:
        for k,v in data.items():z.writestr(k,v)
    return bio.getvalue()
OLD_INNER={
    15:(17449064953,55505,"9126c3e3571891f87a7e082b25ce9d6120455109f0fea6f85fed208dd56716fc"),
    16:(17449463479,55541,"c481ae5f04efe4ce2d1d6000ebcfdffad3d6c5c2b3215f61f0e8ea4a9716d37b"),
    17:(17449204549,55402,"c9eb159cdaad55c837bf98e2ff53890b372ce4c4e0e102de046716b0a2421e97"),
    18:(17449587746,55427,"3b4840c50a786deae79bcf4c6eded08bb9466df705f2b2e67c73bc4dcea17ac1"),
    19:(17448154062,55563,"e69a8643814f7127ef5f5b29bc0844ba517dcf26c05016cb81f7ccb532d31b6f")}
def retained_inner(path,n):
    aid,size,sha=OLD_INNER[n]
    # Read only the specific held package archive member; no raw log contents.
    with zipfile.ZipFile(path) as z:
        outer=z.read(f"archives/{aid}.zip")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        assert z.testzip() is None
        raw=z.read(f"pgtt-v4.6-pg{n}-windows-x64.zip")
    assert h.fact(raw)=={"bytes":size,"sha256":sha}
    return raw
def main():
    a=argparse.ArgumentParser();a.add_argument("--retained-originals",type=pathlib.Path);v=a.parse_args();count=0;held=0
    plan=prep.w.fixed_plan()
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and h.SLOTS==q.PGTT_SLOTS;count+=1
    assert set(q.SAME_RUN_SLOTS)-set(q.PGTT_SLOTS)==set(q.PLLUA_SLOTS+q.HINT_EARLY_SLOTS+q.PGSENTINEL_PG15_SLOTS+q.PGUINT_SLOTS+q.PGSENTINEL_SLOTS+q.SYSTEM_STATS_SLOTS+q.CREDCHECK_SLOTS+q.PG_INCREMENTAL_SLOTS+q.IP4R_SLOTS+q.PG_QUALSTATS_SLOTS+q.VECTOR_SLOTS+q.PGBOUNCER_FDW_SLOTS+q.PGTAP_SLOTS+q.PGAUDIT_SLOTS+q.PG_WAIT_SAMPLING_SLOTS+q.PG_BACKGROUND_SLOTS+q.TDIGEST_SLOTS+q.WAL2JSON_SLOTS+q.SAFEUPDATE_SLOTS+q.STORE_PLANS_SLOTS+q.TEXTSEARCH_SLOTS+q.STATVIZ_SLOTS+q.DBMS_METADATA_SLOTS+q.PERMISSIONS_SLOTS+q.TRACK_SETTINGS_SLOTS+q.FACETING_SLOTS+q.INDEX_ADVISOR_SLOTS+q.JOBMON_SLOTS+q.PLAN_FILTER_SLOTS+q.FAILOVER_SLOTS+q.BIGM_ORDINARY_SLOTS+q.VARIABLES_SLOTS+q.FIXED_SLOTS+q.CRON_SLOTS+q.PARTMAN_SLOTS+q.RECORD_SLOTS+q.ROARING_SLOTS+q.HTTP_SLOTS+q.HINT_SLOTS+q.BIGM_SLOTS+q.PLPGSQL_CHECK_SLOTS+q.NOTICE_61_SLOTS);count+=1
    for bad in ("pgtt|14","pgtt|20","pgtap|14","anon|15"):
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
        is_retained=v.retained_originals is not None
        raw=retained_inner(v.retained_originals,n) if is_retained else fixture_inner(n)
        if is_retained:held+=1
        with tempfile.TemporaryDirectory() as td:
            work=pathlib.Path(td);up=work/"upstream";up.mkdir();pg=work/"pgsql";(pg/"lib").mkdir(parents=True)
            (pg/"lib/postgres.lib").write_bytes(b"synthetic SDK import library")
            roster={};_,manifest,_=h.manifest(ROOT);rules=h.install_sql_rules(manifest)
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                names=z.namelist()
                for dest in names:
                    if dest=="LICENSE":source="COPYING"
                    elif dest=="UPSTREAM-README.md":source="README.md"
                    elif dest in ("pgtt.md","AUTHORS","CONTRIBUTORS"):source=dest
                    elif dest in rules:source=rules[dest]
                    else:continue
                    data=z.read(dest);(up/source).parent.mkdir(parents=True,exist_ok=True);(up/source).write_bytes(data);roster[source]=h.fact(data)
                installed={k:z.read(k) for k in names if k.startswith(("lib/","share/extension/"))}
            # Synthetic C/import lib fixture only. Optional actual old package
            # for PE/SQL/docs comparison, not a fresh Git/Windows build.
            unit=b"synthetic C fixture"
            (up/h.UNITS[0]).write_bytes(unit);roster[h.UNITS[0]]=h.fact(unit)
            (pg/"lib/libpq.lib").write_bytes(b"synthetic SDK libpq import library")
            facts=h.package_source_facts(ROOT,up,roster,slot)
            assert len(facts["noticeMembers"])==6 and len(facts["installSqlControl"])==42 and len(facts["sourceTranslationUnits"])==1 and len(facts["requiredExports"])==3;count+=1
            missing=dict(roster);missing.pop(h.UNITS[0])
            reject(lambda:h.package_source_facts(ROOT,up,missing,slot));count+=1
            missing=dict(roster);missing.pop(rules[h.CONTROL])
            reject(lambda:h.package_source_facts(ROOT,up,missing,slot));count+=1
            source_fixture={"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"],"actualPackageInputFacts":facts}
            before=h.sdk_before(pg,slot,source_fixture)
            for k,data in installed.items():(pg/k).parent.mkdir(parents=True,exist_ok=True);(pg/k).write_bytes(data)
            reject(lambda:h.sdk_before(pg,slot,source_fixture));count+=1
            rb={"schema":"pgextwin.final-private-build-readback/v1","slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,
                "stage":{"packageBytes":len(raw),"packageSha256":h.sha(raw)},"result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
            out=h.observe_diagnostic(ROOT,slot,raw,source_fixture,rb,pg,before,up)
            assert out["formalBindingCount"]==0 and out["verifiedInstallMemberCount"]==43 and out["actualRuntimeCertified"] is False and out["actualExportTableIndependentlyRead"] is True and len(out["requiredExports"])==3;count+=1
            (pg/h.DLL).write_bytes(installed[h.DLL]+b"altered")
            reject(lambda:h.observe_diagnostic(ROOT,slot,raw,source_fixture,rb,pg,before,up));count+=1
            (pg/h.DLL).write_bytes(installed[h.DLL]);(pg/"lib/postgres.lib").write_bytes(b"altered")
            reject(lambda:h.observe_diagnostic(ROOT,slot,raw,source_fixture,rb,pg,before,up));count+=1
            (pg/"lib/postgres.lib").write_bytes(b"synthetic SDK import library")
            invalid=copy.deepcopy(source_fixture);invalid["actualPackageInputFacts"]["installSqlControl"][h.CONTROL]["sha256"]="0"*64
            reject(lambda:h.observe_diagnostic(ROOT,slot,raw,invalid,rb,pg,before,up));count+=1
            bad=copy.deepcopy(rb);bad["formalBindingCount"]=1
            reject(lambda:h.observe_diagnostic(ROOT,slot,raw,source_fixture,bad,pg,before,up));count+=1
            bad=copy.deepcopy(source_fixture);bad["actualPackageInputFacts"]["noticeMembers"]["LICENSE"]["sha256"]="0"*64
            reject(lambda:h.observe_diagnostic(ROOT,slot,raw,bad,rb,pg,before,up));count+=1
            (up/h.UNITS[0]).write_bytes(unit+b"altered")
            reject(lambda:h.observe_diagnostic(ROOT,slot,raw,source_fixture,rb,pg,before,up));count+=1
            (up/h.UNITS[0]).write_bytes(unit)
            (pg/"lib/libpq.lib").write_bytes(b"altered")
            reject(lambda:h.observe_diagnostic(ROOT,slot,raw,source_fixture,rb,pg,before,up));count+=1
            reject(lambda:h.b.bigm_named_exports(b"not a PE"));count+=1
    print(f"PASS {count}/{count} exact five route/frame/pack and native ZIP/install/PE fixture checks; historical PE/SQL fixtures={held}/5; new real Git/Windows/approval/dispatch=0")
if __name__=="__main__":main()
