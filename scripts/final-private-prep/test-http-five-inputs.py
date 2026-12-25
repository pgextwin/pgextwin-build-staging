#!/usr/bin/env python3
"""Offline fixed HTTP route, retained originals and synthetic receipt exercise only."""
import argparse,base64,copy,importlib.util,io,pathlib,tarfile,zipfile,tempfile,types,time,shutil,subprocess
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake");b=module("bridge-first-inputs");w=module("single-slot-final");t=module("test-first-five-same-run")
def need(ok,n):
    if not ok:raise AssertionError(n)
def reject(fn,n):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(n)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--retained-dir",type=pathlib.Path,required=True);ap.add_argument("--source-pack",type=pathlib.Path,required=True);args=ap.parse_args()
    plan=w.fixed_plan();c,lock=b.generation_comparator(ROOT);n=0
    # Exact regression for the #764 five-slot parser failure: the intended
    # literal regex must remain one line, not splice the trailing finally
    # block into the PowerShell single-quoted string. The source's one finally
    # remains after the report and still fails closed on owned cleanup error.
    adapter=(ROOT/"build/extensions/http/adapter.ps1").read_text(encoding="utf-8")
    line="$hit=[regex]::Match($curlCache,('(?m)^'+$key+':(?:FILEPATH|STRING)=(.+?)\\r?$'))"
    def cache_line_ok(text):
        return text.count(line)==1 and text.count("\nfinally {")==1 and text.index("\nfinally {")>text.index("'http-build-readback.json'") and "catch { throw 'HTTP_OWNED_CURL_WORK_CLEANUP_FAILED' }" in text
    need(cache_line_ok(adapter),"fixed actual adapter regex/cleanup boundary");n+=1
    malformed=adapter.replace(line,"$hit=[regex]::Match($curlCache,('(?m)^'+$key+':(?:FILEPATH|STRING)=(.+?)\\r?\n}\nfinally {\n    if (Test-Path -LiteralPath $curlWorkDir) {\n        try { Remove-Item -LiteralPath $curlWorkDir -Recurse -Force }\n        catch { throw 'HTTP_OWNED_CURL_WORK_CLEANUP_FAILED' }\n    }\n}\n))",1)
    before,after=malformed.rsplit("catch { throw 'HTTP_OWNED_CURL_WORK_CLEANUP_FAILED' }",1)
    malformed=before+'catch { Write-Warning "Failed to clean up temporary curl directory: $_" }'+after
    need(b.sha(malformed.encode("utf-8"))=="8741e92e2a16d3bc8c22aeb1b411367e4971f350e8b940cacd8b95b9adcffa0f" and not cache_line_ok(malformed),"reproduced actual #764 bytes and corrupted boundary");n+=1
    # If PowerShell is actually installed, check the full native AST as well.
    # Local Linux environments without pwsh report this as unexecuted.
    pwsh=shutil.which("pwsh")
    if pwsh:
        cmd="$source=[Console]::In.ReadToEnd();$tokens=$null;$errors=$null;[void][System.Management.Automation.Language.Parser]::ParseInput($source,[ref]$tokens,[ref]$errors);if($errors.Count -ne 0){exit 1}"
        valid=subprocess.run([pwsh,"-NoLogo","-NoProfile","-Command",cmd],input=adapter,text=True,capture_output=True)
        invalid=subprocess.run([pwsh,"-NoLogo","-NoProfile","-Command",cmd],input=malformed,text=True,capture_output=True)
        need(valid.returncode==0 and invalid.returncode==1,"native PowerShell parser positive and negative");print("PowerShell AST check passed")
    else:print("PowerShell AST check unavailable (pwsh not installed)")
    need(q.HTTP_SLOTS==b.HTTP_SLOTS==("http|16","http|15","http|17","http|18","http|19"),"exact HTTP slots");n+=1
    with zipfile.ZipFile(args.source_pack) as z:source=z.read("upstream/http/src.tar.gz")
    need(b.pair(source)==[27565,"924d231a16448095c9eb42cd4f57c02c55bf5295001a6cf4f055d2790446e94d"],"retained actual source bytes");n+=1
    with tarfile.open(fileobj=io.BytesIO(source),mode="r:gz") as tar:
        files={i.name.split("/",1)[1]:tar.extractfile(i).read() for i in tar if i.isfile()}
    need(len(files)==21 and files["LICENSE.md"]==(ROOT/"build/extensions/http/licenses/LICENSE").read_bytes() and
         all(k in files for k in ("README.md","http.c","http.control")),"retained exact fixed upstream source/NOTICE");n+=1
    host=module("host-intake-9");_,_,_,specs=host.contract()
    s=specs["curl"]
    need((s["officialOrigin"],s["bytes"],s["sha256"],s["requiredMembers"]["COPYING"]["sha256"])==(b.CURL_URL,b.CURL_BYTES,b.CURL_SHA,b.CURL_COPYING_SHA),"existing exact host curl pin");n+=1
    # Synthetic prior envelope, never an actual signed approval or host intake.
    prior={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"curl",
      "platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,"executedOriginal":False,
      "download":{"origin":b.CURL_URL,"sha256":b.CURL_SHA,"bytes":b.CURL_BYTES},"actual":{"archive":{"sha256":b.CURL_SHA,"bytes":b.CURL_BYTES},"requiredMembers":{"COPYING":{"sha256":b.CURL_COPYING_SHA},"CMakeLists.txt":{"sha256":"c"*64}}}}
    need(q.curl_receipt(prior)==prior,"receipt contract fixture");n+=1
    bad=copy.deepcopy(prior);bad["actual"]["archive"]["bytes"]+=1
    reject(lambda:q.curl_receipt(bad),"wrong curl bytes");n+=1
    prepare=module("prepare-seq1-dispatch")
    for seq,slot in enumerate(b.HTTP_SLOTS,29):
        row=next(x for x in plan["actions"] if x["slot_key"]==slot);rt=q.route(slot)
        p,r,f,a,d,_=t.fixture(slot);f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
        p["sourceExtras"]["httpCurl"]=plan["sourceExtras"]["httpCurl"]
        f["curl_source"]={"sha256":b.CURL_SHA,"bytes":b.CURL_BYTES,"copying_sha256":b.CURL_COPYING_SHA,"trusted_local_intake_wired":True,"receipt_sha256":d}
        a.update(allow_pinned_curl_get=True,curl_url=b.CURL_URL,curl_sha256=b.CURL_SHA)
        need(rt["sequence"]==row["sequence"]==seq and rt["sdk_sha256"]==row["sdk_expected"]["sha256"] and rt["source_commit"]==row["candidate_source"]["upstreamCommit"],"fixed source/SDK");n+=1
        ref=b.planned_reference(ROOT,slot)
        need(ref["candidateManifest"]["sha256"]==b.PINS[slot]["manifest"][1] and len(ref["noticeInputRoster"])==4 and ref["sourceArchive"] is None and ref["actualGitCheckoutVerified"] is False,"selected HTTP local intake, not new checkout");n+=1
        v=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)["input_values"]
        need(v["allow_source_get"] is True and not v["allow_prior_artifact"] and not v["allow_winflex_get"] and not v["allow_runtime_witness"],"build-only exact authorization");n+=1
        for bad in (dict(a,allow_pinned_curl_get=False),dict(a,curl_url=b.CURL_URL+"-different"),dict(a,curl_sha256="0"*64)):
            reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,bad,d),"explicit exact curl approval");n+=1
        env={name:base64.b64encode(b"{}").decode() for name in q.fields_for(slot)}
        need("receipts/curl.json" in q.read_files(q.canonical(env).decode(),slot),"required curl receipt");n+=1
        env.pop("receipts/curl.json")
        reject(lambda:q.read_files(q.canonical(env).decode(),slot),"absent curl receipt");n+=1
        # Exercise the real frame and pack code, using explicitly synthetic
        # approval/receipt/preflight files and only a locally stubbed Git HEAD.
        # No genuine approval, network, workflow registration or dispatch.
        with tempfile.TemporaryDirectory() as td:
            path=pathlib.Path(td);head="a"*40
            prepare.current_head=lambda expected:head
            live={"repository":"pgextwin/private-prep","repository_visibility":"private","repository_id":123,
                  "windows_x64":True,"guards_independently_reviewed":True,"live_preflight_record":dict(f["live_preflight_record"],observed_epoch=int(time.time()))}
            sdk={"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+str(rt["major"]),"platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0}
            iso={"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep","port":15432,"formalBindingCount":0,
                 **dict.fromkeys(("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe"),True)}
            for name,obj in (("live",live),("source",ref),("sdk",sdk),("iso",iso),("curl",prior)):
                (path/(name+".json")).write_bytes(q.canonical(obj)+b"\n")
            frame=path/"frame";prepare.make_frame(types.SimpleNamespace(slot=slot,expected_commit=head,live_preflight=path/"live.json",source_reference=path/"source.json",sdk_receipt=path/"sdk.json",isolation_receipt=path/"iso.json",
              provider_reference=None,producer_frame=None,producer_approval=None,winflex_receipt=None,curl_receipt=path/"curl.json",out=frame))
            a["candidate_input_manifest_sha256"]=q.sha((frame/"private-frame.json").read_bytes())
            (path/"approval.json").write_bytes(q.canonical(a)+b"\n")
            prepare.pack(types.SimpleNamespace(slot=slot,expected_commit=head,inputs=frame,approval=path/"approval.json",output=path/"dispatch.json"))
            payload=q.parse((path/"dispatch.json").read_bytes())
            need(set(q.read_files(payload["private_input_envelope"],slot))==q.fields_for(slot) and payload["slot"]==slot and payload["mode"]=="build_compare","complete local frame/pack path");n+=1
        old=next(x for x in lock["slots"] if x["slot_key"]==slot)
        outer=(args.retained_dir/("practical2-generation-"+str(old["artifact_id"])+".zip")).read_bytes()
        need(b.pair(outer)==[old["outer_bytes"],old["outer_sha256"]],"actual retained outer");n+=1
        with zipfile.ZipFile(io.BytesIO(outer)) as z:
            need(z.testzip() is None,"outer CRC");inner=z.read(old["inner_name"])
        need(b.pair(inner)==[old["inner_bytes"],old["inner_sha256"]],"actual retained inner");n+=1
        with zipfile.ZipFile(io.BytesIO(inner)) as z:need(z.testzip() is None,"inner CRC")
        dll=old["install_members"]["lib/http.dll"]
        symbols=("http_reset_curlopt","http_list_curlopt","http_set_curlopt","http_request","urlencode","urlencode_jsonb","bytea_to_text","text_to_bytea")
        # Only exercise receipt joining against historical bytes; this is not a new build/receipt.
        report={"schema":"pgextwin.http-private-build-observation/v1","extension":"http","pgMajor":rt["major"],"upstreamCommit":rt["source_commit"],
              "curlVersion":"8.24.0","curlArchiveSha256":b.CURL_SHA,"curlCopyingSha256":b.CURL_COPYING_SHA,"schannelBuildProfileVerified":True,
              "runtimeExecuted":False,"formalBindingCount":0,"httpDll":{"name":"http.dll","bytes":dll[0],"sha256":dll[1]},
              "requiredExports":["Pg_magic_func","_PG_init","_PG_fini",*symbols,*("pg_finfo_"+k for k in symbols)]}
        def fact(name):return {"name":name,"bytes":123,"sha256":"d"*64}
        report.update(cmakeGenerator="Ninja",cmake=fact("cmake.exe"),curlStaticLibrary=fact("libcurl.lib"),
          cmakeTools={"CMAKE_C_COMPILER":fact("cl.exe"),"CMAKE_MAKE_PROGRAM":fact("ninja.exe")},
          msvcTools={k:fact(k) for k in ("cl.exe","link.exe","dumpbin.exe")})
        got=b.compare_http(ROOT,slot,inner,report)
        need(got["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY" and got["candidate_install_member_count"]==10,"actual retained ten-member comparison");n+=1
        bad=copy.deepcopy(report);bad["httpDll"]["sha256"]="0"*64
        reject(lambda:b.compare_http(ROOT,slot,inner,bad),"unjoined DLL");n+=1
    _,_,_,other,_,_=t.fixture("roaringbitmap|16")
    need(not q.approved(dict(other,allow_pinned_curl_get=True,curl_url=b.CURL_URL,curl_sha256=b.CURL_SHA),"roaringbitmap|16"),"no curl extension outside HTTP route");n+=1
    print(f"{n}/{n} HTTP build-only fixture checks; actual retained source 21 files and 5×10 old install members; no new GET, approval, build or runtime")
if __name__=="__main__":main()
