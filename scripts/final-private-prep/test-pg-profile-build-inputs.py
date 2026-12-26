#!/usr/bin/env python3
"""Offline tests for the five exact ordinary pg_profile PG15-19 routes."""
import hashlib, importlib.util, io, json, pathlib, subprocess, tempfile, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def mod(name):
    s=importlib.util.spec_from_file_location(name.replace("-","_"),BASE/(name+".py"))
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=mod("pg-profile-build-inputs"); q=mod("seq1-same-run-intake"); prep=mod("prepare-seq1-dispatch"); host=mod("host-intake-9")
def reject(fn):
    try: fn()
    except (SystemExit, ValueError) as e:
        if isinstance(e, SystemExit): assert e.code!=0
        return
    raise AssertionError("expected rejection")
def synth_source(root,cand_dir):
    up=root/"up"; up.mkdir(parents=True)
    files={
        "Makefile":b"EXTENSION = pg_profile\n",
        "LICENSE":(cand_dir/"licenses/LICENSE").read_bytes(),
        "README.md":b"# pg_profile\n",
    }
    roster={}
    for rel,raw in files.items():
        p=up/rel; p.write_bytes(raw)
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
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and h.SLOTS==q.PG_PROFILE_SLOTS;count+=1
    assert set(q.SAME_RUN_SLOTS)-set(q.PG_PROFILE_SLOTS)==set(q.PG_REPACK_SLOTS+q.PG_BULKLOAD_SLOTS+q.DUCKDB_FDW_SLOTS+q.TIMESCALEDB_SLOTS+q.PG_IVM_SLOTS+q.ANON_SLOTS+q.POWA_SLOTS+q.PG_QUALSTATS_SLOTS+q.PGAUDIT_SLOTS+q.PGTAP_SLOTS+q.PGBOUNCER_FDW_SLOTS+q.TEXTSEARCH_SLOTS+q.VARIABLES_SLOTS+q.BIGM_ORDINARY_SLOTS+q.FAILOVER_SLOTS+q.PLAN_FILTER_SLOTS+q.STATVIZ_SLOTS+q.DBMS_METADATA_SLOTS+q.PERMISSIONS_SLOTS+q.TRACK_SETTINGS_SLOTS+q.FACETING_SLOTS+q.INDEX_ADVISOR_SLOTS+q.JOBMON_SLOTS+q.FIXED_SLOTS+q.CRON_SLOTS+q.PARTMAN_SLOTS+q.RECORD_SLOTS+q.ROARING_SLOTS+q.HTTP_SLOTS+q.HINT_SLOTS+q.BIGM_SLOTS+q.PLPGSQL_CHECK_SLOTS+q.NOTICE_61_SLOTS);count+=1
    for bad in ("pg_profile|14","pg_profile|20","credcheck|15","unknown_ext|15"):
        reject(lambda:q.route(bad));count+=1
    cand_dir,_,_=h.manifest(ROOT)
    _,_,_,specs=host.contract()
    for slot in h.SLOTS:
        r=q.route(slot); n=r["major"]; v,_,_,sdk_sha=h.SDK[n]
        assert r["source_url"]==h.URL and r["source_commit"]==h.UPSTREAM["commit"] and r["needsWinflex"] is False and r["sdk_sha256"]==sdk_sha;count+=1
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
        notice={"slot":slot,"sourceCommit":h.UPSTREAM["commit"],"members":ref["noticeInputRoster"],"actualFinalZipClosure":False,"formalBindingCount":0}
        assert q.notice_reference(ROOT,ref,notice,slot)==ref["noticeInputRoster"];count+=1
        with tempfile.TemporaryDirectory() as td:
            t=pathlib.Path(td); up,roster=synth_source(t,cand_dir)
            facts=h.package_source_facts(ROOT,up,roster,slot)
            assert sorted(facts["noticeMembers"])==["LICENSE","UPSTREAM-README.md"] and len(facts["expectedInstallMembers"])==3;count+=1
            src={"actualGitCheckoutVerified":True,"actualCommit":h.UPSTREAM["commit"],"actualPackageInputFacts":facts}
            members={
                h.CONTROL:b"default_version = '4.16'\nrelocatable = false\n",
                h.INSTALL_SQL:(h.GUARDS[h.INSTALL_SQL]+"\nCREATE SCHEMA profile;\n").encode(),
                h.MIGRATION_SQL:(h.GUARDS[h.MIGRATION_SQL]+"\n-- migrate\n").encode(),
                "LICENSE":(up/"LICENSE").read_bytes(),
                "UPSTREAM-README.md":(up/"README.md").read_bytes(),
                "PACKAGE-INFO.txt":b"info",
            }
            raw=make_zip(members)
            rb={"schema":"pgextwin.final-private-build-readback/v1","slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,
                "stage":{"packageBytes":len(raw),"packageSha256":hashlib.sha256(raw).hexdigest()},
                "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
            obs=h.observe_diagnostic(ROOT,slot,raw,src,rb)
            assert obs["status"]=="MATCH_PG_PROFILE_DECLARED_SQL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY" and obs["verifiedInstallMemberCount"]==3 and obs["verifiedDocumentationMemberCount"]==2 and obs["formalBindingCount"]==0;count+=1
            # Negative: wrong SQL guard rejected
            bad_m=dict(members); bad_m[h.INSTALL_SQL]=b"-- missing guard\n"
            bad_raw=make_zip(bad_m)
            bad_rb=dict(rb,stage={"packageBytes":len(bad_raw),"packageSha256":hashlib.sha256(bad_raw).hexdigest()})
            reject(lambda:h.observe_diagnostic(ROOT,slot,bad_raw,src,bad_rb));count+=1
            # Negative: wrong control version rejected
            bad_m2=dict(members); bad_m2[h.CONTROL]=b"default_version = '4.15'\n"
            bad_raw2=make_zip(bad_m2)
            bad_rb2=dict(rb,stage={"packageBytes":len(bad_raw2),"packageSha256":hashlib.sha256(bad_raw2).hexdigest()})
            reject(lambda:h.observe_diagnostic(ROOT,slot,bad_raw2,src,bad_rb2));count+=1
    with tempfile.TemporaryDirectory() as td:
        out=pathlib.Path(td)/"ref.json"
        p=subprocess.run(["python3","-B",str(BASE/"pg-profile-build-inputs.py"),"source-reference","--slot","pg_profile|15","--out",str(out)],capture_output=True,text=True,check=True)
        meta=json.loads(p.stdout); assert meta["slot"]=="pg_profile|15" and meta["formalBindingCount"]==0 and out.is_file();count+=1
    print(f"PG_PROFILE_BUILD_INPUTS_OK assertions={count} slots=5/5 formalBindingCount=0; no GET/Windows/approval/dispatch")
if __name__=="__main__":main()
