#!/usr/bin/env python3
"""Offline fixtures only; no Windows/GET/dispatch/real producer ticket."""
import argparse, contextlib, copy, importlib.util, io, json, pathlib, tempfile, time, types, zipfile
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def mod(name):
    s=importlib.util.spec_from_file_location(name,BASE/(name+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=mod("hint-early-build-inputs");q=mod("seq1-same-run-intake");prep=mod("prepare-seq1-dispatch");tf=mod("test-first-five-same-run");host=mod("host-intake-9")
def packet(obj):return q.canonical(obj)+b"\n"
def reject(call):
    try:call()
    except (ValueError,KeyError,TypeError,AssertionError,OSError):return
    raise AssertionError("unexpected accept")
def core_fixture(slot):
    n=h.route(slot)["major"];v=h.SDK[n][0];p=h.core_pin(slot)
    return {"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"pg-core:"+v,
       "platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"executedOriginal":False,"formalBindingCount":0,
       "download":{"origin":p["url"],"bytes":p["bytes"],"sha256":p["sha256"]},
       "actual":{"kind":"pg-core","pgVersion":v,"status":"LOCAL_SOURCE_STATIC_IDENTITY_ONLY","archive":{"bytes":p["bytes"],"sha256":p["sha256"]},
       "requiredMembers":{k:{"bytes":1,"sha256":"8"*64} for k in h.CORE[n][2]}}}
def main():
    a=argparse.ArgumentParser();a.add_argument("--retained-pg16",type=pathlib.Path,required=True);v=a.parse_args()
    x=v.retained_pg16.read_bytes()
    assert h.fact(x)=={"bytes":53179,"sha256":"8ae1b6faf5269ad5e90be9a0f5dc8e1f19e11bda6a5ea8ce00520f6e71680f48"}
    with zipfile.ZipFile(io.BytesIO(x)) as z:
        assert z.testzip() is None
        old=z.read("pg_hint_plan-REL16_1_6_3-pg16-windows-x64.zip")
    with zipfile.ZipFile(io.BytesIO(old)) as z:
        assert z.testzip() is None
        historical={n:z.read(n) for n in z.namelist()}
    count=1
    plan=prep.w.fixed_plan();_,_,_,specs=host.contract()
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and h.SLOTS==q.HINT_EARLY_SLOTS;count+=1
    assert all("WINFLEX" in q.route(k)["mode"] for k in q.HINT_SLOTS);count+=1
    for bad_slot in ("pg_hint_plan|14","pg_hint_plan|17","pg_hint_plan|20"):
        reject(lambda:h.route(bad_slot));count+=1
    # No real original/ticket is created. The host receipt fixtures test exact schema/binding;
    # historical PG16 PE/notice/SQL only exercise packaging relations.
    for slot in h.SLOTS:
        n=h.route(slot)["major"];r=h.route(slot);p,row=prep.row_plan(slot);pin=h.core_pin(slot)
        ref=h.planned_reference(ROOT,slot);core=core_fixture(slot)
        assert row==h.slot_row(plan,specs,slot) and row["kind"]=="BUILD_COMPARE" and r["needsWinflex"] is False;count+=1
        assert q.source_reference(ROOT,ref,slot)==ref and not ref["actualGitCheckoutVerified"];count+=1
        assert h.prior_core_receipt(core,slot)==core;count+=1
        other=core_fixture(h.SLOTS[1-h.SLOTS.index(slot)])
        reject(lambda:h.prior_core_receipt(other,slot));count+=1
        for key,value in (("originalDeleted",False),("bytesUploaded",True),("executedOriginal",True),("platformObserved","Linux")):
            reject(lambda:h.prior_core_receipt(dict(core,**{key:value}),slot));count+=1
        bad=copy.deepcopy(core);bad["actual"]["requiredMembers"].pop(next(iter(bad["actual"]["requiredMembers"])))
        reject(lambda:h.prior_core_receipt(bad,slot));count+=1
        _,_,f,ticket,_,_=tf.fixture(slot);head="a"*40
        ticket.update(allow_pinned_pg_core_get=True,pg_core_url=pin["url"],pg_core_sha256=pin["sha256"],pg_core_bytes=pin["bytes"])
        live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,"windows_x64":True,
          "guards_independently_reviewed":True,"live_preflight_record":dict(f["live_preflight_record"],observed_epoch=int(time.time()))}
        sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+str(n),
          "platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,
          "actual":{"archive":{"bytes":row["sdk_expected"]["bytes"],"sha256":r["sdk_sha256"]},"entryCount":row["sdk_expected"]["entryCount"]}}
        iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,
          **dict.fromkeys(("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe"),True)}
        with tempfile.TemporaryDirectory() as td:
            d=pathlib.Path(td)
            for name,obj in (("source",ref),("core",core),("sdk",sdk),("iso",iso),("live",live)):(d/(name+".json")).write_bytes(packet(obj))
            folder=d/"frame"
            args=types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=d/"live.json",source_reference=d/"source.json",
              sdk_receipt=d/"sdk.json",isolation_receipt=d/"iso.json",winflex_receipt=None,curl_receipt=None,pg_core_receipt=d/"core.json",
              provider_reference=None,producer_frame=None,producer_approval=None,out=folder)
            with patch.object(prep,"current_head",return_value=head),contextlib.redirect_stdout(io.StringIO()):
                reject(lambda:prep.make_frame(types.SimpleNamespace(**dict(vars(args),pg_core_receipt=None))));count+=1
                prep.make_frame(args)
                frame_raw=(folder/"private-frame.json").read_bytes();frame=q.parse(frame_raw)
                assert frame["pg_core_source"]==dict(pin,trusted_local_intake_wired=True,receipt_sha256=q.sha(packet(core)));count+=1
                ticket.update(candidate_input_manifest_sha256=q.sha(frame_raw),recorded_epoch=int(time.time()))
                for key,value in (("allow_pinned_pg_core_get",False),("pg_core_url","https://invalid.example/archive"),("pg_core_sha256","0"*64),
                      ("pg_core_bytes",0),("pg_core_bytes",float(pin["bytes"])),("allow_pinned_winflex_get",True),("allow_pinned_provider_artifact_get",True)):
                    bad=dict(ticket,**{key:value})
                    reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",frame,q.sha(frame_raw),bad,q.sha(packet(bad))));count+=1
                bad=copy.deepcopy(frame);bad["pg_core_source"]["sha256"]="0"*64
                reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",bad,q.sha(packet(bad)),ticket,q.sha(packet(ticket))));count+=1
                (d/"fixture-approval.json").write_bytes(packet(ticket))
                prep.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=folder,approval=d/"fixture-approval.json",output=d/"dispatch.json"))
                payload=q.parse((d/"dispatch.json").read_bytes());assert payload["slot"]==slot and payload["mode"]=="build_compare"
                assert set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot)=={"private-frame.json","approval.json","receipts/source.json","receipts/notice.json","receipts/isolation.json","receipts/sdk.json","receipts/pg-core.json"};count+=1
                assert q.read_files(payload["private_input_envelope"],slot)["receipts/pg-core.json"]==packet(core);count+=1
                # Prior priority hint tickets cannot acquire this extra core.
                _,_,_,later,_ ,_=tf.fixture("pg_tle|17")
                assert not q.approved(dict(later,allow_pinned_pg_core_get=True,pg_core_url=pin["url"],pg_core_sha256=pin["sha256"],pg_core_bytes=pin["bytes"]),"pg_tle|17");count+=1
            # No network: fake host and fake composer only establish invocation and strict same-reference binding.
            calls=[]
            def dl(spec,path):
                calls.append(spec["key"]);path.write_bytes(b"fixture-only")
                return core["download"]
            fake_composer=types.SimpleNamespace(host_intake=lambda *a:dict(core,actual=core["actual"]))
            fake_host=types.SimpleNamespace(contract=lambda:(fake_composer,{},(),specs),download=dl)
            core_path,observed=h.acquire_core(fake_host,d,core,slot)
            assert calls==["pg-core:"+h.SDK[n][0]] and observed["actualStaticReceipt"]["actual"]==core["actual"];count+=1
            core_path.unlink()
            # Existing historical PG16 SQL/PE only (not a fresh Git checkout).
            if n==16:
                up=d/"upstream";up.mkdir();pg=d/"pgsql";pg.mkdir();(pg/"lib").mkdir();(pg/"lib/postgres.lib").write_bytes(b"fixture import lib");(pg/"share/extension").mkdir(parents=True)
                source_members={"README.md":historical["UPSTREAM-README.md"],"COPYRIGHT":historical["COPYRIGHT"],"COPYRIGHT.postgresql":historical["COPYRIGHT.postgresql"],
                     "pg_hint_plan.c":b"fixture-source-only","pg_hint_plan.control":historical[h.CONTROL],**{k.rsplit("/",1)[1]:raw for k,raw in historical.items() if k.endswith(".sql")}}
                for k,raw in source_members.items():(up/k).write_bytes(raw)
                facts=h.package_source_facts(ROOT,up,{k:h.fact(raw) for k,raw in source_members.items()},slot)
                source={"actualPackageInputFacts":facts,"actualGitCheckoutVerified":True,"actualCommit":r["source_commit"]}
                before=h.sdk_before(pg,slot,source)
                for k in [h.DLL]+list(facts["installSqlControl"]):(pg/k).write_bytes(historical[k])
                rb={"slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,"stage":{"packageBytes":len(old),"packageSha256":h.sha(old)},
                    "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
                result=h.observe_diagnostic(ROOT,slot,old,source,rb,pg,before,up,observed)
                assert len(result["actualInstalledMembers"])==29 and len(result["verifiedDocumentationMembers"])==3 and not result["actualRuntimeCertified"];count+=1
                (pg/h.DLL).write_bytes(b"bad");reject(lambda:h.observe_diagnostic(ROOT,slot,old,source,rb,pg,before,up,observed));count+=1
    print(f"HINT_EARLY_ROUTE_TESTS_OK total={count}; 2 frame/pack fixtures, 2 host acquisition simulations; retained PG16 historical package 29 install/3 notice; actual Git/SDK/Windows/run=0, formal=0")
if __name__=="__main__":main()
