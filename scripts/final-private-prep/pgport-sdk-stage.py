#!/usr/bin/env python3
"""Stage only one explicitly authorized exact pinned SDK in this Run's fresh owned root.
No alternative origin, external fallback, execution or upload here.
"""
import argparse, hashlib, importlib.util, json, pathlib, re, shutil, stat, sys, tempfile, zipfile
BASE=pathlib.Path(__file__).resolve().parent
def module(path):
    spec=importlib.util.spec_from_file_location(path.stem,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def need(ok,why):
    if not ok:raise ValueError(why)
def mark(trace,phase):
    if trace is not None:trace["phase"]=phase
def stage(path,base,major,trace=None):
    mark(trace,"EXACT_HOST_CONTRACT")
    h=module(BASE/"host-intake-9.py");composer,bridge,mods,specs=h.contract()
    s=specs["sdk:"+str(major)]
    mark(trace,"STATIC_SDK_ORIGINAL")
    rec=composer.host_intake(s,path,bridge,*mods)
    need(rec["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY","ACTUAL_SDK_REQUIRED")
    # No extraction of alternate bytes: both full archive identities were verified.
    mark(trace,"SDK_EXTRACT_ROSTER")
    with zipfile.ZipFile(path) as z:
        es=z.infolist();seen={}
        need(len(es)==s["entryCount"] and sum(x.file_size for x in es)<=6*1024**3,"BOUND_EXTRACT")
        for e in es:
            n=e.filename[:-1] if e.is_dir() else e.filename
            parts=n.split("/")
            need(parts[0]=="pgsql" and all(x and x not in (".","..") and not x.endswith((".", " ")) for x in parts)
                 and not any(c in n for c in '\\:*?"<>|\0') and all(ord(c)>=32 and ord(c)!=127 for c in n),
                 "SDK_MEMBER_PATH")
            k=n.casefold();need(k not in seen,"DUPLICATE_SDK_MEMBER");seen[k]=e.is_dir()
            kind=stat.S_IFMT((e.external_attr>>16)&0xffff)
            need(not e.flag_bits&1 and (kind in (0,stat.S_IFDIR) if e.is_dir() else kind in (0,stat.S_IFREG)),"SDK_MEMBER_TYPE")
        for k in seen:
            p=k.split("/")
            need(all(seen.get("/".join(p[:i]),True) for i in range(1,len(p))),"SDK_MEMBER_COLLISION")
        mark(trace,"SDK_EXTRACT_BYTES")
        for e in es:
            p=base.joinpath(*e.filename.rstrip("/").split("/"))
            if e.is_dir():p.mkdir(parents=True,exist_ok=True);continue
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("xb") as out, z.open(e) as src:shutil.copyfileobj(src,out)
    # same raw bytes after extraction; never trust a mutable transport copy.
    mark(trace,"SDK_POST_EXTRACT_REHASH")
    after=composer.host_intake(s,path,bridge,*mods);need(after==rec,"SDK_SOURCE_CHANGED")
    mark(trace,"SDK_REQUIRED_TOOLS")
    for n in ("bin/postgres.exe","bin/initdb.exe","bin/pg_ctl.exe","bin/psql.exe"):
        need((base/"pgsql"/n).is_file(),"REQUIRED_PG_TOOL")
    return rec
def download_and_stage(base,major,authorized,trace=None):
    mark(trace,"EXPLICIT_PINNED_GET")
    need(authorized is True,"EXPLICIT_SAME_RUN_PINNED_SDK_GET_REQUIRED")
    mark(trace,"EXACT_HOST_CONTRACT")
    h=module(BASE/"host-intake-9.py");_,_,_,specs=h.contract()
    s=specs["sdk:"+str(major)]
    # Owned original lives inside a temporary child and is deleted before return.
    mark(trace,"OWNED_SDK_TEMP_DIRECTORY")
    with tempfile.TemporaryDirectory(prefix="pgextwin-sdk-original-",dir=base) as d:
        path=pathlib.Path(d)/s["filename"]
        mark(trace,"FIXED_SDK_DOWNLOAD")
        info=h.download(s,path)
        rec=stage(path,base,major,trace)
        mark(trace,"OWNED_SDK_ORIGINAL_DELETE")
        path.unlink()
        need(not path.exists(),"OWNED_SDK_DELETE")
    return {"status":"EXACT_LOCAL_SDK_STAGED","sdkSha256":s["sha256"],"entryCount":s["entryCount"],
            "actualStaticReceipt":rec,"download":info,"originalDeleted":True}
def main():
    p=argparse.ArgumentParser();p.add_argument("--base",type=pathlib.Path,required=True)
    p.add_argument("--pg-major",type=int,choices=(15,16,17,18,19),required=True)
    p.add_argument("--allow-pinned-get",required=True)
    a=p.parse_args()
    trace={"phase":"EXPLICIT_PINNED_GET"}
    try:
        r=download_and_stage(a.base,a.pg_major,a.allow_pinned_get=="true",trace)
        print(json.dumps(r,sort_keys=True));return 0
    except Exception as e:
        typ=type(e).__name__
        reason=str(e) if re.fullmatch("[A-Z0-9_]{1,100}",str(e)) else typ
        print(json.dumps({"status":"HOLD_SAME_RUN_SDK_STAGE","phase":trace["phase"],
                          "reason":reason,"exceptionType":typ},sort_keys=True))
        return 2
if __name__=="__main__":sys.exit(main())
