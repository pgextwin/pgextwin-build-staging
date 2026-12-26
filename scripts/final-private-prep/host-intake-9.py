#!/usr/bin/env python3
"""Only the approved host-intake workflow fetches the nine reviewed fixed origins.
The byte originals are never uploaded and are removed before each receipt is written.
"""
import argparse, hashlib, importlib.util, json, os, pathlib, re, shutil, sys, tempfile, types, urllib.error, urllib.parse, urllib.request
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
META=ROOT/"metadata/final-private-prep"
REVIEWED=BASE/"reviewed"
SDK_ORIGINS={
    15: "https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip",
    16: "https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip",
    17: "https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip",
    18: "https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip",
    19: "https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip",
}
KEYS=("sdk:15","sdk:16","sdk:17","sdk:18","sdk:19","winflex","pg-core:15.20","pg-core:16.16","curl")
GITHUB_ASSET_HOSTS=("release-assets.githubusercontent.com","objects.githubusercontent.com")
class Hold(ValueError): pass
def need(ok,code):
    if not ok:raise Hold(code)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load_module(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def contract():
    raw=(REVIEWED/"compose-host-and-bridge-receipts.py").read_bytes()
    need(blob(raw)=="50f72606281511521e3443d81a12a399dac69100","REVIEWED_COMPOSER_REQUIRED")
    composer=load_module(REVIEWED/"compose-host-and-bridge-receipts.py")
    lock=composer.reviewed_lock((META/"host-original-lock.json").read_bytes())
    bridge_raw=(META/"provider-sdk-lock.json").read_bytes()
    composer.exact_input(bridge_raw,lock["existingExactInputs"]["provider-sdk-lock.json"])
    bridge=composer.parse(bridge_raw)
    composer.inventory(lock,bridge)
    modules=[composer.checked_module(n,(REVIEWED/n).read_bytes(),lock) for n in
       ("compare-final-dependency-inputs.py","verify-final-local-tar-original.py","verify-winflex-local-original.py")]
    specs={x["key"]:x for x in lock["hostOriginalSpecs"]}
    need(set(specs)==set(KEYS),"EXACT_HOST9_KEYS")
    return composer,bridge,modules,specs
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def origin(s):
    if s["kind"]=="sdk":return SDK_ORIGINS[s["pg"]],()
    u=s["officialOrigin"]
    return u,GITHUB_ASSET_HOSTS if s["key"] in ("winflex","curl") else ()
def download(spec,path):
    fixed,allow=origin(spec);parts=urllib.parse.urlsplit(fixed)
    need(parts.scheme=="https" and parts.port in (443,None) and not parts.username and
         not parts.password and not parts.fragment and not parts.query and
         parts.path.rsplit("/",1)[-1]==spec["filename"],"FIXED_REVIEWED_ORIGIN")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    url=fixed;redirects=0;h=hashlib.sha256();count=0
    while True:
        try:
            req=urllib.request.Request(url,headers={"Accept":"application/octet-stream","User-Agent":"pgextwin-private-host-intake"})
            response=opener.open(req,timeout=60)
            break
        except urllib.error.HTTPError as e:
            if e.code not in (301,302,303,307,308) or redirects or not allow:raise Hold("FIXED_DOWNLOAD_HTTP")
            new=e.headers.get("Location")
            e.close()
            need(isinstance(new,str),"REDIRECT_LOCATION")
            p=urllib.parse.urlsplit(new)
            need(p.scheme=="https" and p.hostname in allow and p.port in (443,None) and
                 not p.username and not p.password and not p.fragment,"REVIEWED_ASSET_REDIRECT_ONLY")
            url=new;redirects+=1
    with response:
        need(response.status==200,"FIXED_DOWNLOAD_STATUS")
        size=response.headers.get("Content-Length")
        if size is not None:need(re.fullmatch("[0-9]+",size) is not None and int(size)==spec["bytes"],"FIXED_DOWNLOAD_LENGTH")
        with path.open("xb") as out:
            while True:
                b=response.read(1024*1024)
                if not b:break
                count+=len(b);need(count<=spec["bytes"],"FIXED_DOWNLOAD_BOUND")
                h.update(b);out.write(b)
    need(count==spec["bytes"] and h.hexdigest()==spec["sha256"],"FIXED_DOWNLOAD_BYTES")
    return {"bytes":count,"sha256":h.hexdigest(),"redirectCount":redirects,"origin":fixed}
def main():
    a=argparse.ArgumentParser();a.add_argument("--expected-commit",required=True);a.add_argument("--allow-pinned-get",required=True);q=a.parse_args()
    c=None;out=None;owned_out=False;phase="PRIVATE_CONTEXT"
    try:
        c=load_module(BASE/"private-context.py").context(q.expected_commit)
        phase="FRESH_RECEIPT_DIR"
        out=c["temp"]/("pgextwin-host-intake-"+c["run"])
        out.mkdir(exist_ok=False);owned_out=True
        phase="EXPLICIT_PINNED_GET"
        need(q.allow_pinned_get=="true","EXPLICIT_PINNED_GET_REQUIRED")
        phase="EXACT_REVIEWED_INPUT_CONTRACT"
        # The workflow step has no credentials and this script never reads a token.
        composer,bridge,modules,specs=contract()
    except (ValueError,KeyError,OSError,TypeError) as e:
        # Do not expose raw paths, arguments, response bodies or arbitrary
        # error text. The existing pin-rejection codes are bounded identifiers.
        typ=type(e).__name__
        reason=str(e) if re.fullmatch("[A-Z0-9_]{1,100}",str(e)) else typ
        print("HOLD_NOT_RUN: HOST_PRECONTEXT "+phase+" "+reason)
        if owned_out:
            hold={"schema":"pgextwin.private-host-intake-preflight-hold/v1","repo":c["repo"],
                  "ref":c["ref"],"commit":c["head"],"run":c["run"],"attempt":1,
                  "status":"HOLD_NOT_RUN","phase":phase,"reason":reason,"exceptionType":typ,
                  "downloadsStarted":0,"staticAdmissions":0,"formalBindingCount":0}
            try:
                (out/"precontext-hold.json").write_text(json.dumps(hold,sort_keys=True)+"\n",encoding="utf-8")
            except OSError:
                print("HOLD_NOT_RUN: PREFLIGHT_RECEIPT_WRITE")
        return 2
    unsafe=False;passes=0
    for key in KEYS:
        result={"schema":"pgextwin.private-host-intake-observation/v1","key":key,
                "repo":c["repo"],"ref":c["ref"],"commit":c["head"],"run":c["run"],"attempt":1,
                "status":"HOLD_NOT_RUN","formalBindingCount":0,"bytesUploaded":False,
                "actualRuntimeCertified":False,"originalDeleted":False,"staticReceipt":None}
        work=None;path=None
        try:
            need(not unsafe,"PREVIOUS_OWNED_CLEANUP_INCOMPLETE")
            s=specs[key]
            work=pathlib.Path(tempfile.mkdtemp(prefix="pgextwin-host-original-",dir=c["temp"]))
            path=work/s["filename"]
            result["download"]=download(s,path)
            receipt=composer.host_intake(s,path,bridge,*modules)
            need(receipt["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY","STATIC_ORIGINAL_NOT_VERIFIED")
            result.update(receipt)
            result["status"]="EXACT_STATIC_LOCAL_BYTES_ONLY"
        except Exception as e:
            # Never include an exception's text/URL/path/raw response.
            result["status"]="HOLD_NOT_RUN";result["reason"]=type(e).__name__
        finally:
            try:
                if work is not None:
                    # The only original is owned by this job; never remove other inputs.
                    if path is not None and path.exists():path.unlink()
                    work.rmdir()
                    need(not work.exists(),"OWNED_ORIGINAL_NOT_DELETED")
                result["originalDeleted"]=not unsafe and (work is None or not work.exists())
            except Exception:
                unsafe=True;result["status"]="HOLD_ORIGINAL_CLEANUP";result["originalDeleted"]=False
        if result["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and result["originalDeleted"]:passes+=1
        name=key.replace(":","-")+".json"
        (out/name).write_text(json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    actual=sorted(p.name for p in out.iterdir())
    need(actual==sorted(k.replace(":","-")+".json" for k in KEYS),"EXACT_RECEIPT_ROSTER")
    print(f"host static intake {passes}/9; receipt-only; no retained originals")
    return 0 if passes==9 and not unsafe else 2
if __name__=="__main__":sys.exit(main())
