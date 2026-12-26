#!/usr/bin/env python3
"""Actual existing frame/pack with synthetic local receipts/tickets, no GET/Run.
Sidecar tests use synthetic producer pair + actual #829 extraction, no Syft GET.
"""
import argparse,contextlib,io,pathlib,tempfile,time,types,zipfile
from unittest.mock import patch
import importlib.util
HERE=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location("notice68",HERE/"prepare-notice68-single-slot.py")
b=importlib.util.module_from_spec(s);s.loader.exec_module(b)
def deny(fn):
    try:fn()
    except (ValueError,KeyError,OSError):return
    raise AssertionError("unexpected accepted fixture")
def main():
    ap=argparse.ArgumentParser()
    for n in ("candidate","index","retained-source-reference","sidecar-tool","sidecar-manifest"):ap.add_argument("--"+n,type=pathlib.Path,required=True)
    a=ap.parse_args();missing=b.index(a.index);root,prep,q=b.candidate(a.candidate)
    tf=b.mod(root/"scripts/final-private-prep/test-first-five-same-run.py")
    result=b.inventory(types.SimpleNamespace(index=a.index,candidate=a.candidate,slot=None))
    assert len(result)==68 and len({x["slot"] for x in result})==68
    assert sum(x["sourceKind"]=="CURRENT_REVIEWED_NOTICE_PLANNED_SOURCE" for x in result)==46
    assert sum(x["sourceKind"]=="CURRENT_REVIEWED_FIXED_GIT_PLANNED_SOURCE" for x in result)==17
    assert sum(x["sourceKind"]=="RETAINED_PG_TLE_SOURCE_REFERENCE" for x in result)==5
    count=4
    for old in missing.values():
        slot=old["slot"];rt,row,source_kind=b.route_for(root,prep,q,old)
        _,_,f,_,_,_=tf.fixture(slot);head="a"*40
        live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,
              "windows_x64":True,"guards_independently_reviewed":True,"live_preflight_record":dict(f["live_preflight_record"],observed_epoch=int(time.time()))}
        def prior(name):return {"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":name,
               "platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0}
        sdk=prior("sdk:"+str(rt["major"]))
        sdk["actual"]={"archive":{"bytes":row["sdk_expected"]["bytes"],"sha256":rt["sdk_sha256"]},"entryCount":row["sdk_expected"]["entryCount"]}
        iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,
              **dict.fromkeys(("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe"),True)}
        win=prior("winflex")
        h=q.bridge_helper();curl=prior("curl");curl.update(executedOriginal=False,download={"origin":h.CURL_URL,"sha256":h.CURL_SHA,"bytes":h.CURL_BYTES},
              actual={"archive":{"sha256":h.CURL_SHA,"bytes":h.CURL_BYTES},"requiredMembers":{"COPYING":{"sha256":h.CURL_COPYING_SHA},"CMakeLists.txt":{"sha256":"c"*64}}})
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)
            for n,obj in (("live",live),("sdk",sdk),("isolation",iso),("winflex",win),("curl",curl)):
                (p/(n+".json")).write_bytes(b.packet(obj))
            out=p/"prepared"
            opts=types.SimpleNamespace(slot=slot,index=a.index,candidate=a.candidate,expected_commit=head,
               live_preflight=p/"live.json",sdk_receipt=p/"sdk.json",isolation_receipt=p/"isolation.json",
               retained_source_reference=a.retained_source_reference if source_kind=="RETAINED_PG_TLE_SOURCE_REFERENCE" else None,
               winflex_receipt=p/"winflex.json" if rt["needsWinflex"] else None,curl_receipt=p/"curl.json" if slot in q.HTTP_SLOTS else None,out=out)
            with patch.object(b,"candidate",return_value=(root,prep,q)),patch.object(prep,"current_head",return_value=head),contextlib.redirect_stdout(io.StringIO()):
                b.prepare(opts);request=b.parse((out/"approval-request.json").read_bytes())
                assert "approved" not in request["binding_values"] and "recorded_epoch" not in request["binding_values"];count+=1
                # Explicit ephemeral fixture approval. Never a genuine ticket, never output/publish.
                approval={**request["binding_values"],"approved":True,"recorded_epoch":int(time.time())}
                apath=p/"fixture-ticket.json";apath.write_bytes(b.packet(approval))
                b.pack(types.SimpleNamespace(slot=slot,index=a.index,candidate=a.candidate,expected_commit=head,prepared=out,approval=apath,output=p/"fixture-dispatch.json"))
                payload=b.parse((p/"fixture-dispatch.json").read_bytes())
                assert payload["slot"]==slot and payload["mode"]=="build_compare" and set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot);count+=1
    # Build a clearly synthetic ZIP carrying the standard PINFO for a single slot.
    # Existing #829 actual extractor is exercised; no package repacking or SBOM fabrication
    # on any real artifact. Syft remains unexecuted in this fixture.
    slot="pgmq|15";old=missing[slot];head="f"*40
    args=types.SimpleNamespace(slot=slot,sidecar_tool=a.sidecar_tool,sidecar_manifest=a.sidecar_manifest)
    tool,manifest,row=b.tools(args)
    def carrier(p,standard):
        info=tool.build_standard_diagnostic_package_info(row,candidate_head=head,sdk_archive_sha256="1"*64)
        if not standard:
            info.pop("package");info.pop("upstream")
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:z.writestr("PACKAGE-INFO.json",b.packet(info));z.writestr("fixture.txt",b"synthetic package only")
        inner=buf.getvalue()
        rb=b.packet({"repo":b.REPO,"ref":b.REF,"commit":head,"run":"99999999","attempt":1,"slot":slot,
           "mode":"BUILD_COMPARE","formalBindingCount":0,"workspaceRemoved":True,
           "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0,"cleanupSafe":True},
           "stage":{"packageSha256":b.sha(inner),"packageBytes":len(inner),"sdkSha256":"1"*64}})
        ob=io.BytesIO()
        with zipfile.ZipFile(ob,"w") as z:z.writestr("readback.json",rb);z.writestr("unsigned-inner.zip",inner)
        outer=ob.getvalue();op=p/"original.zip";op.write_bytes(outer)
        loc=p/"locator.json";loc.write_bytes(b.packet({"repository":b.REPO,"ref":b.REF,"slot":slot,"head":head,
          "run":99999999,"artifactId":99999998,"attempt":1,"status":"completed","conclusion":"success",
          "outerBytes":len(outer),"outerSha256":b.sha(outer),"readbackSha256":b.sha(rb)}))
        args.expected_commit=head;args.outer=op;args.locator=loc;args.out=p/"out"
        return inner,outer
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td);inner,outer=carrier(p,True)
        out,receipt,actual=b.admit_pair(args,old,tool,row)
        assert actual==inner and (out/row["localZipName"]).read_bytes()==inner and args.outer.read_bytes()==outer
        assert receipt["sidecarInputReady"] is True and receipt["sidecarActualClosure"] is False;count+=1
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td);carrier(p,False)
        deny(lambda:b.admit_pair(args,old,tool,row));assert not args.out.exists();count+=1
    print(f"PASS {count}/{count} actual 68-slot route/frame/pack fixtures + original #829 synthetic pair extraction/missing-native-PINFO rejection; no real new Run/approval/Syft/dispatch.")
if __name__=="__main__":main()
