#!/usr/bin/env python3
"""Offline tests for the five exact ordinary pg_qualstats PG15-19 routes."""
import hashlib, importlib.util, io, json, pathlib, struct, subprocess, tempfile, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def mod(name):
    s=importlib.util.spec_from_file_location(name.replace("-","_"),BASE/(name+".py"))
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=mod("pg-qualstats-build-inputs"); q=mod("seq1-same-run-intake"); prep=mod("prepare-seq1-dispatch"); host=mod("host-intake-9")
def reject(fn):
    try: fn()
    except (SystemExit, ValueError) as e:
        if isinstance(e, SystemExit): assert e.code!=0
        return
    raise AssertionError("expected rejection")
def synthetic_pe(names):
    rva=0x1000; sec=bytearray(0x1000); pos=0x300; rvas=[]
    for n in sorted(names):
        b=n.encode("ascii")+b"\x00"; sec[pos:pos+len(b)]=b; rvas.append(rva+pos); pos+=len(b)
    cnt=len(rvas)
    struct.pack_into("<10I",sec,0,0,0,0,0,1,cnt,cnt,rva+0x100,rva+0x180,rva+0x200)
    for i in range(cnt):
        struct.pack_into("<I",sec,0x100+4*i,rva+0x500+i)
        struct.pack_into("<I",sec,0x180+4*i,rvas[i])
        struct.pack_into("<H",sec,0x200+2*i,i)
    out=bytearray(0x200+len(sec)); out[0:2]=b"MZ"; struct.pack_into("<I",out,0x3C,0x80)
    out[0x80:0x84]=b"PE\0\0"; struct.pack_into("<HHIIIHH",out,0x84,0x8664,1,0,0,0,0xF0,0x2022)
    struct.pack_into("<H",out,0x98,0x20B); struct.pack_into("<I",out,0x98+108,16); struct.pack_into("<II",out,0x98+112,rva,0x400)
    sh=0x98+0xF0; out[sh:sh+8]=b".rdata\0\0"; struct.pack_into("<IIII",out,sh+8,len(sec),rva,len(sec),0x200)
    out[0x200:]=sec; return bytes(out)

def synth_source(root,cand_dir):
    up=root/"up"; (up/"doc").mkdir(parents=True)
    src=(
        b"PG_MODULE_MAGIC;\n"
        b"void _PG_init(void) {}\n"
        b"PG_FUNCTION_INFO_V1(pg_qualstats_reset);\n"
        b"PG_FUNCTION_INFO_V1(pg_qualstats);\n"
        b"PG_FUNCTION_INFO_V1(pg_qualstats_example_queries);\n"
    )
    ctrl=f"default_version = '{h.VERSION}'\nmodule_pathname = '$libdir/pg_qualstats'\n".encode()
    files={
        "pg_qualstats.c":src,
        "pg_qualstats.control":ctrl,
        "LICENSE":(cand_dir/"licenses/LICENSE").read_bytes(),
        "doc/README.md":b"# pg_qualstats\n",
    }
    sql_names=[
        "pg_qualstats--0.0.1--0.0.2.sql",
        "pg_qualstats--0.0.2--0.0.3.sql",
        "pg_qualstats--0.0.3--0.0.4.sql",
        "pg_qualstats--0.0.4--0.0.5.sql",
        "pg_qualstats--0.0.5--0.0.6.sql",
        "pg_qualstats--0.0.6--0.0.7.sql",
        "pg_qualstats--0.0.7--1.0.0.sql",
        "pg_qualstats--1.0.0--2.0.0.sql",
        "pg_qualstats--2.0.0--2.0.2.sql",
        "pg_qualstats--2.0.2--2.1.0.sql",
        "pg_qualstats--2.1.4.sql",
    ]
    assert len(sql_names)==h.SQL_COUNT
    for i,sn in enumerate(sql_names):
        files[sn]=f"-- {sn} ({i})\n".encode()
    roster={}
    for rel,raw in files.items():
        p=up/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(raw)
        roster[rel]={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    return up,roster
def make_zip(members):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for n,raw in members.items(): z.writestr(n,raw)
    return buf.getvalue()
def main():
    count=0
    plan=prep.w.fixed_plan()
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and h.SLOTS==q.PG_QUALSTATS_SLOTS;count+=1
    assert set(q.SAME_RUN_SLOTS)-set(q.PG_QUALSTATS_SLOTS)==set(q.PLLUA_SLOTS+q.HINT_EARLY_SLOTS+q.PGSENTINEL_PG15_SLOTS+q.PGUINT_SLOTS+q.PGSENTINEL_SLOTS+q.SYSTEM_STATS_SLOTS+q.CREDCHECK_SLOTS+q.PG_INCREMENTAL_SLOTS+q.IP4R_SLOTS+q.VECTOR_SLOTS+q.PG_WAIT_SAMPLING_SLOTS+q.PGTT_SLOTS+q.PG_BACKGROUND_SLOTS+q.TDIGEST_SLOTS+q.WAL2JSON_SLOTS+q.SAFEUPDATE_SLOTS+q.STORE_PLANS_SLOTS+q.PGAUDIT_SLOTS+q.PGTAP_SLOTS+q.PGBOUNCER_FDW_SLOTS+q.TEXTSEARCH_SLOTS+q.VARIABLES_SLOTS+q.BIGM_ORDINARY_SLOTS+q.FAILOVER_SLOTS+q.PLAN_FILTER_SLOTS+q.STATVIZ_SLOTS+q.DBMS_METADATA_SLOTS+q.PERMISSIONS_SLOTS+q.TRACK_SETTINGS_SLOTS+q.FACETING_SLOTS+q.INDEX_ADVISOR_SLOTS+q.JOBMON_SLOTS+q.FIXED_SLOTS+q.CRON_SLOTS+q.PARTMAN_SLOTS+q.RECORD_SLOTS+q.ROARING_SLOTS+q.HTTP_SLOTS+q.HINT_SLOTS+q.BIGM_SLOTS+q.PLPGSQL_CHECK_SLOTS+q.NOTICE_61_SLOTS);count+=1
    for bad in ("pg_qualstats|14","pg_qualstats|20","powa|15","anon|15"):
        reject(lambda:q.route(bad));count+=1
    cand_dir,_,_=h.manifest(ROOT)
    _,_,_,specs=host.contract()
    for slot in h.SLOTS:
        r=q.route(slot); n=r["major"]; v,_,_,sdk_sha=h.SDK[n]
        assert r["source_url"]==h.URL and r["source_commit"]==h.COMMIT and r["needsWinflex"] is False and r["sdk_sha256"]==sdk_sha;count+=1
        p2,row=prep.row_plan(slot)
        assert p2==plan and row["slot_key"]==slot and row["kind"]=="BUILD_COMPARE" and row["pg_version"]==v and row["depends_on_provider_slots"]==[];count+=1
        good_app={"source_intake_mode":r["mode"],"allow_pinned_source_get":True,"source_git_url":r["source_url"],"source_commit":r["source_commit"],
                  "allow_pinned_get":True,"sdk_url":r["sdk_url"],"sdk_sha256":r["sdk_sha256"],
                  "allow_pinned_winflex_get":False,"allow_pinned_curl_get":False,"allow_pinned_plpgsql_tool_wheels_get":False,
                  "private_dispatch_inputs_only":True,"no_other_external_get_or_public_output":True}
        assert q.approved(good_app,slot) is True;count+=1
        for k in ("allow_pinned_provider_artifact_get","allow_pinned_package_artifact_get"):
            bad_app=dict(good_app); bad_app[k]=True; assert q.approved(bad_app,slot) is False;count+=1
        ref=h.planned_reference(ROOT,slot); assert q.source_reference(ROOT,ref,slot)==ref;count+=1
        notice={"slot":slot,"sourceCommit":h.COMMIT,"members":ref["noticeInputRoster"],"actualFinalZipClosure":False,"formalBindingCount":0}
        assert q.notice_reference(ROOT,ref,notice,slot)==ref["noticeInputRoster"];count+=1
        with tempfile.TemporaryDirectory() as td:
            t=pathlib.Path(td); up,roster=synth_source(t,cand_dir)
            facts=h.package_source_facts(ROOT,up,roster,slot)
            assert len(facts["installSqlControl"])==h.SQL_COUNT+1 and sorted(facts["noticeMembers"])==["LICENSE","UPSTREAM-README.md"];count+=1
            pgroot=t/"pgsql"; (pgroot/"lib").mkdir(parents=True); (pgroot/"lib/postgres.lib").write_bytes(b"PGIMPORT")
            src={"actualGitCheckoutVerified":True,"actualCommit":h.COMMIT,"actualPackageInputFacts":facts}
            before=h.sdk_before(pgroot,slot,src); assert before["noInstalledPgQualstatsBeforeBuild"] is True;count+=1
            dll=synthetic_pe(facts["requiredExports"])
            members={h.DLL:dll,"LICENSE":(up/"LICENSE").read_bytes(),"UPSTREAM-README.md":(up/"doc/README.md").read_bytes(),"PACKAGE-INFO.txt":b"info"}
            for dest in facts["installSqlControl"]:
                src_name="pg_qualstats.control" if dest==h.CONTROL else dest.split("/")[-1]
                members[dest]=(up/src_name).read_bytes()
            for dest in [h.DLL]+list(facts["installSqlControl"]):
                dst=pgroot/dest; dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(members[dest])
            raw=make_zip(members)
            rb={"schema":"pgextwin.final-private-build-readback/v1","slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,
                "stage":{"packageBytes":len(raw),"packageSha256":hashlib.sha256(raw).hexdigest()},
                "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
            obs=h.observe_diagnostic(ROOT,slot,raw,src,rb,pgroot,before)
            assert obs["status"]=="MATCH_PG_QUALSTATS_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY" and obs["verifiedInstallMemberCount"]==h.SQL_COUNT+2 and obs["actualExportTableIndependentlyRead"] is True and obs["sharedPreloadRequired"] is True and obs["formalBindingCount"]==0;count+=1
            # Negative: missing export rejected
            bad_members=dict(members); bad_members[h.DLL]=synthetic_pe(["Pg_magic_func"]); (pgroot/h.DLL).write_bytes(bad_members[h.DLL])
            bad_raw=make_zip(bad_members)
            bad_rb=dict(rb,stage={"packageBytes":len(bad_raw),"packageSha256":hashlib.sha256(bad_raw).hexdigest()})
            reject(lambda:h.observe_diagnostic(ROOT,slot,bad_raw,src,bad_rb,pgroot,before));count+=1
            # Negative: pre-existing install rejected
            reject(lambda:h.sdk_before(pgroot,slot,src));count+=1
    with tempfile.TemporaryDirectory() as td:
        out=pathlib.Path(td)/"ref.json"
        p=subprocess.run(["python3","-B",str(BASE/"pg-qualstats-build-inputs.py"),"source-reference","--slot","pg_qualstats|15","--out",str(out)],capture_output=True,text=True,check=True)
        meta=json.loads(p.stdout); assert meta["slot"]=="pg_qualstats|15" and meta["formalBindingCount"]==0 and out.is_file();count+=1
    print(f"PG_QUALSTATS_BUILD_INPUTS_OK assertions={count} slots=5/5 formalBindingCount=0; no GET/Windows/approval/dispatch")
if __name__=="__main__":main()
