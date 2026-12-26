#!/usr/bin/env python3
"""Five fixed route/actual frame-pack regressions; no GET, Windows or true approval.
Synthetic fixture and optional actual historical DLL/ZIP (not new Run).
"""
import argparse,base64,contextlib,copy,hashlib,importlib.util,io,json,pathlib,tempfile,time,types,zipfile,struct,subprocess,re
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=module("credcheck-build-inputs");prep=module("prepare-seq1-dispatch");q=prep.q;tf=module("test-first-five-same-run")
def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError,StopIteration):return
    raise AssertionError("unexpected accepted test fixture")
def pack_json(obj):return q.canonical(obj)+b"\n"
def synthetic_pe(symbols):
    raw=bytearray(32768);raw[:2]=b"MZ";pe=128
    def u16(o,v):struct.pack_into("<H",raw,o,v)
    def u32(o,v):struct.pack_into("<I",raw,o,v)
    u32(60,pe);raw[pe:pe+4]=b"PE\0\0";u16(pe+4,0x8664);u16(pe+6,1);u16(pe+20,240)
    opt=pe+24;u16(opt,0x20b);u32(opt+108,16);u32(opt+112,0x1000);u32(opt+116,0x600)
    sec=opt+240;u32(sec+12,0x1000);u32(sec+16,32256);u32(sec+20,512)
    e=512;N=len(symbols);addr=552;names=addr+N*4;ords=names+N*4;cursor=ords+N*2
    rva=lambda p:0x1000+p-512
    u32(e+20,N);u32(e+24,N);u32(e+28,rva(addr));u32(e+32,rva(names));u32(e+36,rva(ords))
    for i,n in enumerate(symbols):
        n=n.encode("ascii")+b"\0";u32(addr+4*i,0x5000+4*i);u32(names+4*i,rva(cursor));u16(ords+2*i,i)
        raw[cursor:cursor+len(n)]=n;cursor+=len(n)
    return bytes(raw)
def fixture_inner(n):
    d,m,_=h.manifest(ROOT)
    names=h.EXPLICIT+tuple(n for f in h.FUNCTIONS for n in (f,"pg_finfo_"+f))
    data={h.DLL:synthetic_pe(names),"LICENSE":(d/"licenses/LICENSE").read_bytes(),
          "PGEXTWIN-README.md":(d/"README.md").read_bytes(),"UPSTREAM-README.md":b"synthetic upstream README",
          "PACKAGE-INFO.json":b"{}","PACKAGE-INFO.txt":b"synthetic"}
    data[h.CONTROL]=b"default_version = '6.0.0'\n"
    data["share/extension/credcheck--6.0.0.sql"]=b"-- synthetic fixture SQL\n"
    r=next(x for x in m["packaging"]["files"] if x["path"]=="updates/credcheck--*--*.sql")
    upgrades=list(r["requiredMatches"])+[f"credcheck--9.0.{i}--9.0.{i+1}.sql" for i in range(26-len(r["requiredMatches"]))]
    assert len(set(upgrades))==26
    for n in upgrades:data["share/extension/"+n]=b"-- synthetic fixture SQL\n"
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,"w") as z:
        for k,v in data.items():z.writestr(k,v)
    return bio.getvalue()
def retained_inner(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        raw=z.read("credcheck-v6.0-pg16-windows-x64.zip")
    assert h.fact(raw)=={"bytes":53831,"sha256":"a5d638bf0480724f6b5d2789e12a5d241798fa523a93834265f0a133b43f6eba"}
    return raw
def local_git(where,*args,timeout=60):
    assert args[0] in ("init","apply"),args[0]
    p=subprocess.run(["git","-c","core.autocrlf=false","-C",str(where),*args],capture_output=True,timeout=timeout)
    if p.returncode:raise ValueError("SYNTHETIC_LOCAL_PATCH_FIXTURE")
    return p.stdout
def synthetic_patch_source(patch):
    # ONLY existing patch context with unmistakable synthetic gap lines.
    # This fixture is not upstream source, never built and never dispatched.
    tables={};current=None;pos=None
    for l in patch.splitlines():
        if l.startswith(b"diff --git a/"):
            current=l.split()[2][2:].decode();tables[current]={};pos=None
        elif l.startswith(b"@@ "):
            pos=int(re.match(rb"@@ -(\d+)",l).group(1))-1
        elif current is not None and pos is not None and l[:1] in (b" ",b"-"):
            old=tables[current].setdefault(pos,l[1:]);assert old==l[1:];pos+=1
        elif l.startswith(b"diff "):
            pos=None
    raw={}
    for name,t in tables.items():
        filler=[b"/* synthetic non-source gap */"]*(max(t)+1)
        for i,line in t.items():filler[i]=line
        filler+=[b"/* synthetic non-source trailing gap */"]
        raw[name]=b"\n".join(filler)+b"\n"
    for u in h.UNITS:raw.setdefault(u,b"/* synthetic non-source unit */\n")
    assert set(raw)==set(h.PATCH_TARGETS)|set(h.UNITS)
    return raw
def main():
    a=argparse.ArgumentParser();a.add_argument("--retained-pg16",type=pathlib.Path);v=a.parse_args();count=0;held=0
    plan=prep.w.fixed_plan()
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and h.SLOTS==q.CREDCHECK_SLOTS;count+=1
    assert set(q.SAME_RUN_SLOTS)-set(q.CREDCHECK_SLOTS)==set(q.PLLUA_SLOTS+q.HINT_EARLY_SLOTS+q.PGSENTINEL_PG15_SLOTS+q.PGUINT_SLOTS+q.PGSENTINEL_SLOTS+q.SYSTEM_STATS_SLOTS+q.PG_INCREMENTAL_SLOTS+q.IP4R_SLOTS+q.PG_QUALSTATS_SLOTS+q.VECTOR_SLOTS+q.PGBOUNCER_FDW_SLOTS+q.PGTAP_SLOTS+q.PGAUDIT_SLOTS+q.PG_WAIT_SAMPLING_SLOTS+q.PGTT_SLOTS+q.PG_BACKGROUND_SLOTS+q.TDIGEST_SLOTS+q.WAL2JSON_SLOTS+q.SAFEUPDATE_SLOTS+q.STORE_PLANS_SLOTS+q.TEXTSEARCH_SLOTS+q.STATVIZ_SLOTS+q.DBMS_METADATA_SLOTS+q.PERMISSIONS_SLOTS+q.TRACK_SETTINGS_SLOTS+q.FACETING_SLOTS+q.INDEX_ADVISOR_SLOTS+q.JOBMON_SLOTS+q.PLAN_FILTER_SLOTS+q.FAILOVER_SLOTS+q.BIGM_ORDINARY_SLOTS+q.VARIABLES_SLOTS+q.FIXED_SLOTS+q.CRON_SLOTS+q.PARTMAN_SLOTS+q.RECORD_SLOTS+q.ROARING_SLOTS+q.HTTP_SLOTS+q.HINT_SLOTS+q.BIGM_SLOTS+q.PLPGSQL_CHECK_SLOTS+q.NOTICE_61_SLOTS);count+=1
    for bad in ("credcheck|14","credcheck|20","vector|14","anon|15"):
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
        is_retained=v.retained_pg16 is not None and n==16
        raw=retained_inner(v.retained_pg16) if is_retained else fixture_inner(n)
        if is_retained:held+=1
        with tempfile.TemporaryDirectory() as td:
            work=pathlib.Path(td);up=work/"upstream";up.mkdir();pg=work/"pgsql";(pg/"lib").mkdir(parents=True)
            for lib in h.LIBS:(pg/lib).write_bytes(b"synthetic SDK import library")
            roster={}
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                names=z.namelist()
                for dest in names:
                    if dest=="LICENSE":source=dest
                    elif dest=="UPSTREAM-README.md":source="README.md"
                    elif dest==h.CONTROL:source="credcheck.control"
                    elif dest=="share/extension/credcheck--6.0.0.sql":source="sql/credcheck--6.0.0.sql"
                    elif dest.startswith("share/extension/"):source="updates/"+dest.split("/")[-1]
                    else:continue
                    data=z.read(dest);(up/source).parent.mkdir(parents=True,exist_ok=True);(up/source).write_bytes(data);roster[source]=h.fact(data)
                installed={k:z.read(k) for k in names if k.startswith(("lib/","share/extension/"))}
            exports=h.b.bigm_named_exports(installed[h.DLL])
            funcs=sorted(k[len("pg_finfo_"):] for k in exports if k.startswith("pg_finfo_") and exports.get(k[len("pg_finfo_"):]) is True)
            assert len(exports)==22 and set(funcs)==set(h.FUNCTIONS)
            d,_,_=h.manifest(ROOT);patchfile=(d/"patches/win32-msvc-compat.patch")
            units=synthetic_patch_source(patchfile.read_bytes())
            units["credcheck.c"]+=b"PG_MODULE_MAGIC;\nvoid _PG_init(void){}\nvoid _PG_fini(void){}\nvoid lastlog_bgworker_main(void){}\n"
            units["credcheck.c"]+=b"".join(("PG_FUNCTION_INFO_V1("+f+");\n").encode() for f in funcs)
            for n,data in units.items():(up/n).parent.mkdir(parents=True,exist_ok=True);(up/n).write_bytes(data);roster[n]=h.fact(data)
            facts=h.package_source_facts(ROOT,up,roster,slot,local_git)
            assert len(facts["noticeMembers"])==3 and len(facts["installSqlControl"])==28 and len(facts["requiredExports"])==22;count+=1
            bad=units["credcheck.c"].replace(b"PG_FUNCTION_INFO_V1(",b"NO_FUNCTION(",1)
            reject(lambda:h.required_exports(bad));count+=1
            missing=dict(roster);missing.pop(h.UNITS[0]);reject(lambda:h.package_source_facts(ROOT,up,missing,slot,local_git));count+=1
            bad=dict(units);bad["credcheck.c"]=b"missing preimage\n";reject(lambda:h.expected_adapter_postimages(d,up,bad,local_git));count+=1
            assert facts["sourcePreimages"]=={n:h.fact(v) for n,v in units.items()} and facts["expectedAdapterPostimages"]["credcheck.c"]!=facts["sourcePreimages"]["credcheck.c"];count+=1
            source_fixture={"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"],"actualPackageInputFacts":facts}
            before=h.sdk_before(pg,slot,source_fixture)
            for k,data in installed.items():(pg/k).parent.mkdir(parents=True,exist_ok=True);(pg/k).write_bytes(data)
            reject(lambda:h.sdk_before(pg,slot,source_fixture));count+=1
            local_git(up,"init","--quiet")
            local_git(up,"apply","--ignore-space-change",str(patchfile.resolve()))
            post={n:(up/n).read_bytes() for n in units}
            rb={"schema":"pgextwin.final-private-build-readback/v1","slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,
                "stage":{"packageBytes":len(raw),"packageSha256":h.sha(raw)},"result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
            out=h.observe_diagnostic(ROOT,slot,raw,source_fixture,rb,pg,before,up)
            assert out["formalBindingCount"]==0 and out["verifiedInstallMemberCount"]==29 and out["actualRuntimeCertified"] is False and out["actualExportTableIndependentlyRead"] is True and len(out["requiredExports"])==22;count+=1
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
            (up/h.PATCH_TARGETS[0]).write_bytes(units[h.PATCH_TARGETS[0]])
            reject(lambda:h.observe_diagnostic(ROOT,slot,raw,source_fixture,rb,pg,before,up));count+=1
            (up/h.PATCH_TARGETS[0]).write_bytes(post[h.PATCH_TARGETS[0]])
            reject(lambda:h.b.bigm_named_exports(b"not a PE"));count+=1
    print(f"PASS {count}/{count} exact five route/frame/pack and native ZIP/install/PE fixture checks; historical PG16 PE/SQL fixtures={held}/1; new real Git/Windows/approval/dispatch=0")
if __name__=="__main__":main()
