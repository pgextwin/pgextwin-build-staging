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
        def lstat(self):return types.SimpleNamespace(st_size=len(files[self.v]),st_mode=stat.S_IFREG|0o444,st_file_attributes=0)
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

OLD_BLOB="9ce66b5d391f90ecbb6f527b10edc23661810c61"
ROOT_BLOB="3d3fbd527fae6b44f0fc2dfac21379ef918795a0"
def run(old,new,root,actual_dir=None):
    assert blob(old)==OLD_BLOB and blob(root)==ROOT_BLOB
    plan=json.loads(root);g={}
    def check(kind,name,ok):
        assert ok,(kind,name);g.setdefault(kind,[]).append(name)
    def call(code,r,slot,raw):return invoke(code,{"root":r,"package":raw},["--lock","root","--slot",slot,"--candidate-zip","package"])
    def altered(slot,members):
        p=copy.deepcopy(plan);r=next(x for x in p["slots"] if x["slot_key"]==slot)
        f=member_facts(members);r.update(install_members=f,install_count=len(f),install_sha=sha(js(f)))
        return js(p)
    def is_same(r):
        return r["exit"]==0 and r["result"]["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY" and r["result"]["formal_binding_count"]==0
    first=plan["slots"][0];slot=first["slot_key"]
    for name,members in (
        ("unrelated package bytes",{"lib/synthetic.dll":b"TEST"}),
        ("extra installed member accepted under changed map",{"lib/synthetic.dll":b"TEST","share/extension/extra.sql":b"TEST"}),
        ("no installed member accepted under changed map",{"NOTICE":b"TEST NOTICE"})):
        raw=zip_bytes(members);m={k:v for k,v in members.items() if k.startswith(("lib/","share/extension/"))}
        r=altered(slot,m)
        check("oldFalseSame",name,is_same(call(old,r,slot,raw)))
        check("rootDenied",name,root_denied(call(new,r,slot,raw)))
        check("genuineRootDifference",name,call(new,root,slot,raw)["exit"]==2)
    for name,r in (("whitespace",root+b"\n"),("duplicate JSON",b'{"scope":"fixture",'+root[1:])):
        check("rootDenied",name,root_denied(call(new,r,slot,zip_bytes({"NOTICE":b"TEST"}))))
    for r in plan["slots"]:
        x=invoke(new,{"root":root},["--lock","root","--slot",r["slot_key"],"--candidate-zip","not-supplied"])
        check("unsupplied","missing candidate "+r["slot_key"],x["exit"]!=0 and x.get("error")=="candidate must be a local regular file")
    actual=[]
    for r in plan["slots"]:
        raw=actual_outer(actual_dir,r["artifact_id"],r["outer_bytes"],r["outer_sha256"])
        if raw is None:continue
        b=get_inner(raw,r["inner_name"],r["inner_bytes"],r["inner_sha256"])
        a=call(old,root,r["slot_key"],b);f=call(new,root,r["slot_key"],b)
        check("actualRetainedRegression",r["slot_key"],a==f and is_same(f))
        actual.append((r,b))
    if len(actual)>=2:
        a,rawa=actual[0];b,rawb=next((r,raw) for r,raw in actual[1:] if r["install_sha"]!=a["install_sha"])
        true=call(new,root,a["slot_key"],rawb)
        check("actualCrossSlotDenied","different retained package under exact root",true["exit"]==2)
        p=copy.deepcopy(plan);r=next(x for x in p["slots"] if x["slot_key"]==a["slot_key"])
        for n in ("install_members","install_count","install_sha"):r[n]=copy.deepcopy(b[n])
        changed=js(p)
        check("oldActualCrossSlotFalseSame","different actual retained package under changed root",is_same(call(old,changed,a["slot_key"],rawb)))
        check("rootDenied","actual other-slot package with changed root",root_denied(call(new,changed,a["slot_key"],rawb)))
    return {"status":"OFFLINE_ONLY","counts":{k:len(v) for k,v in g.items()},"cases":g,
            "passed":sum(map(len,g.values())),"actualHistoricalOriginals":len(actual),
            "actualNewFinalOutputsCompared":0,"formalBindingCount":0,"dispatches":0}
def main():
    q=argparse.ArgumentParser()
    for v in ("prior","corrected","root"):q.add_argument("--"+v,type=pathlib.Path,required=True)
    q.add_argument("--retained-dir",type=pathlib.Path,action="append",default=[])
    q.add_argument("--retained-file",type=pathlib.Path,action="append",default=[])
    a=q.parse_args();print(json.dumps(run(a.prior.read_bytes(),a.corrected.read_bytes(),a.root.read_bytes(),(a.retained_dir,a.retained_file)),sort_keys=True,indent=2))
if __name__=="__main__": main()
