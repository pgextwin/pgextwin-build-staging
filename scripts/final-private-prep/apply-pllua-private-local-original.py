#!/usr/bin/env python3
"""Materialize the single PL/Lua adapter local-original splice in the private candidate.
The full private adapter is never placed in the public staging repository.
"""
import argparse,hashlib,json,os,pathlib,tempfile
REL=pathlib.Path("build/extensions/pllua/adapter.ps1")
PRE="e093c4af0b8e1e66fba50aeb25293a29d79a7f9aa2183b205537bd6023a65f17"
POST="d3af9793b13d1026dcc0c7062ebae14112e1e8806ecaff485b248f53c67524a4"
OLD=b' Invoke-WebRequest -Uri $spec.lua.archiveURL -TimeoutSec 60 -MaximumRedirection 3 -OutFile $tgz'
NEW=b''' # Private single-slot driver supplies an already verified, owned pinned original.
 # No network fallback when the explicit local input is supplied.
 if (-not [string]::IsNullOrWhiteSpace($env:PGEXTWIN_PLLUA_LUA_ARCHIVE)) {
   $raw=Get-Item -LiteralPath $env:PGEXTWIN_PLLUA_LUA_ARCHIVE -ErrorAction Stop
   if ($raw.PSIsContainer -or $raw.Length -ne [long]$spec.lua.archivesize -or
       (Get-FileHash -LiteralPath $raw.FullName -Algorithm SHA256).Hash.ToLowerInvariant() -cne $spec.lua.archiveSHA256) {throw 'Exact pinned local Lua original required'}
   [IO.File]::Copy($raw.FullName,$tgz,$false)
 } else {
   Invoke-WebRequest -Uri $spec.lua.archiveURL -TimeoutSec 60 -MaximumRedirection 3 -OutFile $tgz
 }'''
def hash_bytes(b):return hashlib.sha256(b).hexdigest()
def splice(raw):
    if len(raw)!=7579 or hash_bytes(raw)!=PRE or raw.count(OLD)!=1:raise ValueError("EXACT_PRIVATE_PLLUA_ADAPTER_PREIMAGE")
    result=raw.replace(OLD,NEW)
    if len(result)!=8194 or hash_bytes(result)!=POST:raise ValueError("EXACT_PRIVATE_PLLUA_ADAPTER_POSTIMAGE")
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--candidate-root",type=pathlib.Path,required=True);p.add_argument("--apply",action="store_true");a=p.parse_args()
    root=a.candidate_root.resolve(strict=True);path=root/REL
    if any(k.is_symlink() for k in (path,*[root/x for x in REL.parents if str(x)!="."])) or not path.is_file():raise ValueError("EXACT_PRIVATE_PLLUA_ADAPTER_PATH")
    original=path.read_bytes();out=splice(original)
    if a.apply:
        # Atomic local candidate write, no push, dispatch, or publication.
        fd,n=tempfile.mkstemp(prefix="pllua-local-",dir=path.parent)
        tmp=pathlib.Path(n)
        try:
            with os.fdopen(fd,"wb") as f:f.write(out)
            if path.read_bytes()!=original:raise ValueError("PLLUA_ADAPTER_CHANGED_DURING_SPLICE")
            os.replace(tmp,path)
            if hash_bytes(path.read_bytes())!=POST:raise ValueError("PLLUA_LOCAL_ADAPTER_READBACK")
        finally:
            if tmp.exists():tmp.unlink()
    print(json.dumps({"path":REL.as_posix(),"preimageSha256":PRE,"postimageSha256":POST,"applied":a.apply,"formalBindingCount":0}))
if __name__=="__main__":main()
