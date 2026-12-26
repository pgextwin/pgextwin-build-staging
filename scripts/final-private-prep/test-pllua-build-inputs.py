#!/usr/bin/env python3
"""Offline PL/Lua frame/approval/pin and historical package fixture; never GET."""
import argparse,contextlib,copy,importlib.util,io,json,pathlib,tempfile,time,types,zipfile
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def mod(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=mod("pllua-build-inputs");q=mod("seq1-same-run-intake");prep=mod("prepare-seq1-dispatch");tf=mod("test-first-five-same-run");host=mod("host-intake-9")
def packet(o):return q.canonical(o)+b"\n"
def reject(f):
    try:f()
    except (ValueError,KeyError,TypeError,AssertionError,OSError):return
    raise AssertionError("unexpected accept")
def main():
    a=argparse.ArgumentParser();a.add_argument("--retained",type=pathlib.Path,required=True);v=a.parse_args();count=0
    slot="pllua|16";plan=prep.w.fixed_plan();_,_,_,specs=host.contract();r=h.route(slot);p,row=prep.row_plan(slot)
    assert row==h.slot_row(plan,specs,slot) and h.SLOTS==q.PLLUA_SLOTS and plan["otherSlots"][249]["slot_key"]==slot;count+=1
    assert len(plan["actions"])==45 and len(plan["otherSlots"])==251 and not r["needsWinflex"];count+=1
    for x in ("pllua|15","pllua|17","pllua|19","pllua|20"):
        reject(lambda:q.route(x));count+=1
    recipe,m,spec=h.recipe(ROOT,slot);ref=h.planned_reference(ROOT,slot);assert not ref["actualGitCheckoutVerified"] and q.source_reference(ROOT,ref,slot)==ref;count+=1
    source=copy.deepcopy(ref);source["luaArchivePin"]["sha256"]="0"*64;reject(lambda:q.source_reference(ROOT,source,slot));count+=1
    driver=(ROOT/"build/scripts/invoke-final-private-diagnostic.ps1").read_text();adapter=(recipe/"adapter.ps1").read_text()
    assert "$extra['PGEXTWIN_PLLUA_LUA_ARCHIVE']=$luaPath" in driver and driver.count("if ($SlotKey -ceq 'pllua|16')")==1
    assert "if (-not [string]::IsNullOrWhiteSpace($env:PGEXTWIN_PLLUA_LUA_ARCHIVE))" in adapter and adapter.count("Invoke-WebRequest -Uri $spec.lua.archiveURL")==1
    assert "Run-Native $py @($script,'extract-lua'" in adapter;count+=1
    roster=json.loads((ROOT/"metadata/final-private-prep/q3c-control-roster-candidate.json").read_bytes())
    assert roster["buildFilesSHA256"]["scripts/invoke-final-private-diagnostic.ps1"]==h.sha((ROOT/"build/scripts/invoke-final-private-diagnostic.ps1").read_bytes());count+=1
    _,_,f,a0,_,_=tf.fixture(slot);head="a"*40
    a0.update(allow_pinned_pllua_lua_get=True,pllua_lua_pin=copy.deepcopy(h.LUA))
    live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,"windows_x64":True,"guards_independently_reviewed":True,
      "live_preflight_record":dict(f["live_preflight_record"],observed_epoch=int(time.time()))}
    sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:16","platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,
       "actual":{"archive":{"bytes":row["sdk_expected"]["bytes"],"sha256":r["sdk_sha256"]},"entryCount":row["sdk_expected"]["entryCount"]}}
    iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,
       **dict.fromkeys(("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe"),True)}
    with tempfile.TemporaryDirectory() as td:
        d=pathlib.Path(td)
        for n,o in (("source",ref),("sdk",sdk),("iso",iso),("live",live)):(d/(n+".json")).write_bytes(packet(o))
        folder=d/"frame"
        with patch.object(prep,"current_head",return_value=head),contextlib.redirect_stdout(io.StringIO()):
            prep.make_frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=d/"live.json",source_reference=d/"source.json",sdk_receipt=d/"sdk.json",
              isolation_receipt=d/"iso.json",winflex_receipt=None,curl_receipt=None,provider_reference=None,producer_frame=None,producer_approval=None,out=folder))
            fr=(folder/"private-frame.json").read_bytes();frame=q.parse(fr);assert frame["planned_lua_archive"]==h.LUA;count+=1
            a0.update(candidate_input_manifest_sha256=q.sha(fr),recorded_epoch=int(time.time()))
            for bad in (dict(a0,allow_pinned_pllua_lua_get=False),dict(a0,pllua_lua_pin=None),dict(a0,pllua_lua_pin=dict(h.LUA,bytes=0)),
                dict(a0,pllua_lua_pin=dict(h.LUA,bytes=float(h.LUA["bytes"]))),dict(a0,pllua_lua_pin=dict(h.LUA,url="https://invalid.example/raw")),
                dict(a0,pllua_lua_pin=dict(h.LUA,sha256="0"*64)),dict(a0,allow_pinned_winflex_get=True),dict(a0,allow_pinned_provider_artifact_get=True)):
                reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",frame,q.sha(fr),bad,q.sha(packet(bad))));count+=1
            bad=copy.deepcopy(frame);bad["planned_lua_archive"]["sha256"]="0"*64
            reject(lambda:prep.w.validate_single_slot_frame(plan,row,"BUILD_COMPARE",bad,q.sha(packet(bad)),a0,q.sha(packet(a0))));count+=1
            (d/"approval.fixture.json").write_bytes(packet(a0))
            prep.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=folder,approval=d/"approval.fixture.json",output=d/"dispatch.fixture.json"))
            payload=q.parse((d/"dispatch.fixture.json").read_bytes())
            assert payload["slot"]==slot and payload["mode"]=="build_compare" and set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot)=={"private-frame.json","approval.json","receipts/source.json","receipts/notice.json","receipts/isolation.json","receipts/sdk.json"};count+=1
        _,_,_,other,_,_=tf.fixture("pg_tle|17")
        assert not q.approved(dict(other,allow_pinned_pllua_lua_get=True,pllua_lua_pin=h.LUA),"pg_tle|17");count+=1
        calls=[]
        def fake_download(s,p):
            calls.append((s["officialOrigin"],s["bytes"],s["sha256"]));p.write_bytes(b"bad fixture")
            return {"origin":s["officialOrigin"],"bytes":s["bytes"],"sha256":s["sha256"]}
        fake=types.SimpleNamespace(download=fake_download)
        reject(lambda:h.acquire_lua(ROOT,fake,d,dict(a0,allow_pinned_pllua_lua_get=False),slot));assert not calls;count+=1
        reject(lambda:h.acquire_lua(ROOT,fake,d,a0,slot));assert calls==[(h.LUA["url"],h.LUA["bytes"],h.LUA["sha256"])];count+=1
        # Original archive unavailable here: actual existing extractor rejects
        # an invalid fixture, no claim of real Lua member extraction performed.
        reject(lambda:h.mod(recipe/"prepare-inputs.py").lua(d/"lua-5.4.9.tar.gz",d/"extract",spec["lua"],recipe/"licenses/LUA-5.4.9-COPYRIGHT"));count+=1
        raw=v.retained.read_bytes();assert h.fact(raw)=={"bytes":240967,"sha256":"65607e10a138908fe368c8af3708d0275551518d37132ad0075402f9dac4c253"};count+=1
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            inner=z.read("pllua-REL_2_0_12-pg16-windows-x64.zip")
        with zipfile.ZipFile(io.BytesIO(inner)) as z:
            assert z.testzip() is None
            old={n:z.read(n) for n in z.namelist()}
        docs={x["destination"]:h.fact(old[x["destination"]]) for x in m["packaging"]["files"] if "install" not in x["targets"]}
        sql={x["destination"]:h.fact(old[x["destination"]]) for x in m["packaging"]["files"] if "install" in x["targets"] and x["source"]!="buildOutput"}
        assert len(docs)==5 and len(sql)==6 and all(old[x["destination"]]==(recipe/x["path"]).read_bytes() for x in m["packaging"]["files"] if x["source"] in ("license","packaging"));count+=1
        required=sorted(set(spec["exports"])|{"pllua_pending_error_violation"})
        exports=h.b.bigm_named_exports(old[h.DLL]);assert len(required)==15 and all(exports.get(n) is True for n in required);count+=1
        pg=d/"pgsql";up=d/"upstream";pg.mkdir();up.mkdir();(pg/"lib").mkdir();(pg/"lib/postgres.lib").write_bytes(b"fixture lib")
        header=up/"src/pllua.h";header.parent.mkdir();header.write_bytes(b"synthetic patch postimage, actual upstream raw unavailable")
        src={"actualGitCheckoutVerified":True,"actualCommit":h.COMMIT,"actualPackageInputFacts":{"sourceTranslationUnits":{},"noticeMembers":docs,"installSqlControl":sql,"requiredExports":required}}
        before=h.sdk_before(pg,slot,src)
        for n in [h.DLL]+list(sql):
            pth=pg/n;pth.parent.mkdir(parents=True,exist_ok=True);pth.write_bytes(old[n])
        rb={"slot":slot,"mode":"BUILD_COMPARE","formalBindingCount":0,"stage":{"packageBytes":len(inner),"packageSha256":h.sha(inner)},
          "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0}}
        # Test only the package relation, using an explicitly mocked header
        # pin in this fixture; actual production pre/post pins remain unchanged.
        with patch.object(h,"HEADER_POST",h.sha(header.read_bytes())):
            ob=h.observe_diagnostic(ROOT,slot,inner,src,rb,pg,before,up);assert len(ob["actualInstalledMembers"])==7 and len(ob["verifiedDocumentationMembers"])==5 and not ob["actualRuntimeCertified"];count+=1
            (pg/h.DLL).write_bytes(b"bad");reject(lambda:h.observe_diagnostic(ROOT,slot,inner,src,rb,pg,before,up));count+=1
    print(f"PLLUA_ROUTE_TESTS_OK total={count}; retained PG16 7 install/5 notice/15 exports real old package, synthetic frame/pins only; actual Lua raw/61 members, Git, Windows, approval, dispatch=0; formal=0")
if __name__=="__main__":main()
