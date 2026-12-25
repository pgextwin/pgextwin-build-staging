#!/usr/bin/env python3
"""Read-only offline regression using explicit reviewed inputs, memory fixtures.
No workflow dispatch, archive extraction, formal action or network operation.
"""
import argparse,contextlib,copy,hashlib,io,json,pathlib,stat,sys,types,zipfile
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def js(obj):return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
def mod(raw):
    m=types.ModuleType("reviewed");exec(compile(raw,"reviewed.py","exec"),m.__dict__);return m
def invoke(code, files, args):
    m=mod(code);reads=[]
    class Path:
        def __init__(self,v):self.v=v
        def is_file(self):return self.v in files
        def is_symlink(self):return False
        def stat(self):return types.SimpleNamespace(st_size=len(files[self.v]))
        def lstat(self):return types.SimpleNamespace(st_size=len(files[self.v]),st_mode=stat.S_IFREG|0o444,st_file_attributes=0,st_mtime_ns=1)
        def read_bytes(self):reads.append(self.v);return files[self.v]
        def read_text(self,encoding="utf-8"):return self.read_bytes().decode(encoding)
        def open(self,mode):assert mode=="rb";reads.append(self.v);return io.BytesIO(files[self.v])
    m.pathlib=types.SimpleNamespace(Path=Path)
    if hasattr(m,"time"): m.time=types.SimpleNamespace(time=lambda:1700000000)
    old=sys.argv;s=io.StringIO()
    try:
        sys.argv=["review"]+args
        with contextlib.redirect_stdout(s): rc=m.main()
    except (ValueError,KeyError,TypeError,OSError) as e:
        return {"exit":1,"exception":type(e).__name__,"error":str(e),"reads":reads}
    finally:sys.argv=old
    return {"exit":rc,"result":json.loads(s.getvalue()),"reads":reads}
def root_denied(r):
    return r["exit"]==2 and r.get("result",{}).get("reason")=="EXACT_REVIEWED_ROOT_REQUIRED" and r["reads"] in ([],["root"])
def zip_bytes(members):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:
        for n,v in members.items():z.writestr(zipfile.ZipInfo(n,(2020,1,1,0,0,0)),v)
    return b.getvalue()
def member_facts(members):return {k:[len(v),sha(v)] for k,v in members.items()}
def actual_outer(directory,artifact_id,expected_size,expected_sha):
    if directory is None:return None
    dirs,explicit=directory
    candidates=list(explicit)
    for d in dirs:candidates.extend(d.glob("*"+str(artifact_id)+"*.zip"))
    for p in candidates:
        if not p.is_file() or p.is_symlink() or p.stat().st_size!=expected_size:continue
        raw=p.read_bytes()
        if sha(raw)==expected_sha:return raw
    return None
def get_inner(raw,name,expected_size,expected_sha):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.namelist().count(name)==1
        b=z.read(name)
    assert len(b)==expected_size and sha(b)==expected_sha
    return b

OLD_BLOB="bf2cf5496d54c150cbd047e0e4cacf6a39156178"
ROOT_BLOB="554bb8a4c206d691081a7144232e9e1343536114"
def run(old,new,root,actual_dir=None):
    assert blob(old)==OLD_BLOB and blob(root)==ROOT_BLOB
    plan=json.loads(root);g={}
    def check(kind,name,ok):
        assert ok,(kind,name);g.setdefault(kind,[]).append(name)
    def call(code,r,slot=None,raw=None,mode="inventory",pg=None):
        f={"root":r};a=["--lock","root","--mode",mode]
        if slot is not None:a+=["--provider-slot",slot]
        if pg is not None:a+=["--pg",str(pg)]
        if raw is not None:f["package"]=raw;a+=["--file","package"]
        return invoke(code,f,a)
    def same(r):return r["exit"]==0 and r["result"]["sameProviderInstallBytesOnly"] is True and r["result"]["formalBindingCount"]==0
    first=plan["retainedBridgeLock"]["providers"][0];slot=first["provider_slot_key"]
    a=call(old,root);b=call(new,root)
    check("positive","exact reviewed dependency inventory unchanged",a==b and b["result"]["centralProviderEdges"]==20 and b["result"]["specialSdkEdges"]==8)
    for name,members in (("unrelated package bytes",{"lib/synthetic.dll":b"TEST"}),
                         ("added installed member",{"lib/synthetic.dll":b"TEST","share/extension/extra.sql":b"TEST"}),
                         ("removed all installed members",{"NOTICE":b"TEST NOTICE"})):
        raw=zip_bytes(members);m=member_facts({k:v for k,v in members.items() if k.startswith(("lib/","share/extension/"))})
        x=copy.deepcopy(plan);r=x["retainedBridgeLock"]["providers"][0]
        r["install_paths"]=list(m);r["install_roster_sha256"]=sha(js(m));x["actualRetainedProviderInstallMembers"][slot]=m
        changed=js(x)
        check("oldFalseSame",name,same(call(old,changed,slot,raw,"final-provider")))
        check("rootDenied",name,root_denied(call(new,changed,slot,raw,"final-provider")))
        check("genuineRootDifference",name,call(new,root,slot,raw,"final-provider")["exit"]==2)
    # A changed selected-member archive spec is also caller data in the old CLI.
    # Keep the actual comparator code and use a harmless synthetic in-memory ZIP.
    x=copy.deepcopy(plan);s=x["retainedBridgeLock"]["sdk"][0];pg=s["pg_major"]
    mem={"pgsql/lib/synthetic.dll":b"TEST"};raw=zip_bytes(mem);f=member_facts(mem)
    s.update(archive_bytes=len(raw),archive_sha256=sha(raw),entry_count=1,
             member_specs=f,member_roster_sha256=sha(js({k[6:]:v for k,v in f.items()})))
    changed=js(x);r=call(old,changed,raw=raw,mode="sdk",pg=pg)
    check("oldFalseSDK","different SDK archive/member set",r["exit"]==0 and r["result"]["actualArchiveSha256"]==sha(raw))
    check("rootDenied","different SDK archive/member set",root_denied(call(new,changed,raw=raw,mode="sdk",pg=pg)))
    for name,r in (("whitespace",root+b"\n"),("duplicate JSON",b'{"mode":"fixture",'+root[1:])):
        check("rootDenied",name,root_denied(call(new,r)))
    for r in plan["retainedBridgeLock"]["providers"]:
        for mode in ("retained-provider","final-provider"):
            x=call(new,root,r["provider_slot_key"],mode=mode)
            check("unsupplied",mode+" "+r["provider_slot_key"],x["exit"]!=0 and x.get("error")=="exact provider slot/file required")
    for r in plan["retainedBridgeLock"]["sdk"]:
        x=call(new,root,mode="sdk",pg=r["pg_major"])
        check("unsupplied","sdk "+str(r["pg_major"]),x["exit"]!=0 and x.get("error")=="exact SDK slot/file required")
    actual=[]
    for r in plan["retainedBridgeLock"]["providers"]:
        raw=actual_outer(actual_dir,r["retained_artifact_id"],r["outer_bytes"],r["outer_sha256"])
        if raw is None:continue
        b=get_inner(raw,r["inner_path"],r["inner_bytes"],r["inner_sha256"]);k=r["provider_slot_key"]
        orig=call(old,root,k,raw,"retained-provider");fix=call(new,root,k,raw,"retained-provider")
        check("actualRetainedRegression","outer "+k,orig==fix and fix["exit"]==0 and fix["result"]["retained_artifact_id"]==r["retained_artifact_id"])
        orig=call(old,root,k,b,"final-provider");fix=call(new,root,k,b,"final-provider")
        check("actualRetainedRegression","inner "+k,orig==fix and same(fix))
        actual.append((r,raw,b))
    if len(actual)>=2:
        a,ra,ia=actual[0];b,rb,ib=next((r,raw,inn) for r,raw,inn in actual[1:] if r["install_roster_sha256"]!=a["install_roster_sha256"])
        ka=a["provider_slot_key"];kb=b["provider_slot_key"]
        check("actualCrossSlotDenied","wrong actual retained provider outer",call(new,root,ka,rb,"retained-provider")["exit"]!=0)
        check("actualCrossSlotDenied","wrong actual retained provider inner",call(new,root,ka,ib,"final-provider")["exit"]==2)
        p=copy.deepcopy(plan);dest=next(x for x in p["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==ka)
        for n,v in b.items():
            if n not in ("provider_slot_key","retained_artifact_id"):dest[n]=copy.deepcopy(v)
        p["actualRetainedProviderInstallMembers"][ka]=copy.deepcopy(p["actualRetainedProviderInstallMembers"][kb])
        r=js(p);oldr=call(old,r,ka,rb,"retained-provider")
        check("oldActualCrossSlotFalseSame","wrong actual outer falsely carrying target artifact id",oldr["exit"]==0 and oldr["result"]["retained_artifact_id"]==a["retained_artifact_id"])
        check("oldActualCrossSlotFalseSame","wrong actual inner compared to changed target map",same(call(old,r,ka,ib,"final-provider")))
        check("rootDenied","wrong actual outer with changed root",root_denied(call(new,r,ka,rb,"retained-provider")))
        check("rootDenied","wrong actual inner with changed root",root_denied(call(new,r,ka,ib,"final-provider")))
    return {"status":"OFFLINE_ONLY","counts":{k:len(v) for k,v in g.items()},"cases":g,
            "passed":sum(map(len,g.values())),"actualHistoricalOriginals":len(actual),
            "actualNewFinalEdgesBound":0,"actualSDKVerified":0,"formalBindingCount":0,"dispatches":0}
def main():
    q=argparse.ArgumentParser()
    for v in ("prior","corrected","root"):q.add_argument("--"+v,type=pathlib.Path,required=True)
    q.add_argument("--retained-dir",type=pathlib.Path,action="append",default=[])
    q.add_argument("--retained-file",type=pathlib.Path,action="append",default=[])
    a=q.parse_args();print(json.dumps(run(a.prior.read_bytes(),a.corrected.read_bytes(),a.root.read_bytes(),(a.retained_dir,a.retained_file)),sort_keys=True,indent=2))
if __name__=="__main__": main()
