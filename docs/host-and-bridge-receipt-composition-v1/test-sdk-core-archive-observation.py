#!/usr/bin/env python3
"""Offline exact SDK-intake composition regression; local synthetic ZIPs only.

The pinned helper verifies a whole SDK and selected members, then the composer
observes the core members. Model two local observations with stable pathname,
size and mtime. All mutations are benign in-memory fixture data. This is not a
trusted Windows host, approved original, runtime or formal admission.
"""
import argparse
import ast
import hashlib
import io
import json
import pathlib
import stat
import types
import zipfile

PARENT_BLOB="50f72606281511521e3443d81a12a399dac69100"
ROOT_BLOB="780f28400f4ae306792a58fb8d53039edc85aeb8"
ROOT="receipt-composition-lock.json"
BRIDGE="provider-sdk-lock.json"
HELPERS=("compare-final-dependency-inputs.py","verify-final-local-tar-original.py",
         "verify-winflex-local-original.py")
MAJORS=tuple(range(15,20))
P="pgsql/bin/postgres.exe"
I="pgsql/lib/postgres.lib"
D="pgsql/lib/runtime-test-fixture.dll"
A="pgsql/share/fixture-note.txt"
def sha(raw): return hashlib.sha256(raw).hexdigest()
def blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def facts(raw): return [len(raw),sha(raw)]
def canonical(mapping):
    return sha(json.dumps(mapping,sort_keys=True,separators=(",",":")).encode())
def pack(members):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
        for name,raw in members.items():
            item=zipfile.ZipInfo(name,(2020,1,1,0,0,0))
            z.writestr(item,raw)
    return out.getvalue()
def load_module(name,raw):
    mod=types.ModuleType(name)
    exec(compile(raw,name+".py","exec"),mod.__dict__)
    return mod

class LocalArchiveObservation(io.BytesIO):
    """Fixture-only file reads. No path, filesystem or Windows API mutation."""
    def __init__(self,name,first,second):
        assert len(first)==len(second)
        super().__init__(second)
        self.name=name
        self.first=first;self.second=second
        self.parents=()
        self.opens=0
        # Same observed local metadata, even if the byte observations differ.
        self.info=types.SimpleNamespace(st_mode=stat.S_IFREG|0o444,
                    st_size=len(first),st_mtime_ns=12345,st_file_attributes=0)
    def lstat(self): return self.info
    def is_absolute(self): return True
    def is_symlink(self): return False
    def open(self,mode):
        assert mode=="rb"
        self.opens+=1
        return io.BytesIO(self.first if self.opens==1 else self.second)

def fixture(pg):
    members={P:b"fixture-core-pg"+str(pg).encode(),I:b"fixture-import-pg"+str(pg).encode(),
             D:b"fixture-member-v1",A:b"fixture-notes--v1"}
    raw=pack(members)
    selected={} if pg==19 else {D:facts(members[D])}
    rel={k[6:]:v for k,v in selected.items()}
    sdk={"pg_major":pg,"archive_bytes":len(raw),"archive_sha256":sha(raw),
         "entry_count":len(members),"member_specs":selected,"member_roster_sha256":canonical(rel)}
    spec={"key":"sdk:"+str(pg),"kind":"sdk","pg":pg,"filename":"synthetic-pg"+str(pg)+".zip",
          "bytes":len(raw),"sha256":sha(raw),"entryCount":len(members),"selectedMemberCount":len(selected),
          "postgresMember":{"path":P,"bytes":len(members[P]),"sha256":sha(members[P])},
          "importMember":{"path":I,"bytes":len(members[I]),"sha256":sha(members[I])}}
    bridge={"retainedBridgeLock":{"sdk":[] if pg==19 else [sdk]}}
    return members,raw,spec,bridge

def read_fixture(mod,spec,bridge,helpers,first,second):
    arc=LocalArchiveObservation(spec["filename"],first,second)
    try:
        result=mod.host_intake(spec,arc,bridge,*helpers)
        return {"status":result["status"],"result":result,"opens":arc.opens}
    except (ValueError,OSError,zipfile.BadZipFile) as e:
        return {"status":"HOLD_NOT_RUN","reason":str(e),"opens":arc.opens}
def accepted(r,spec):
    return (r["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and
            r["result"]["actual"]["archive"]=={"bytes":spec["bytes"],"sha256":spec["sha256"]} and
            r["result"]["actualRuntimeBound"] is False and
            r["result"]["executedOriginal"] is False and
            r["result"]["formalBindingCount"]==0)
def functions(source):
    return {node.name:ast.dump(node,include_attributes=False)
            for node in ast.parse(source).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
def run(parent,new,public):
    assert blob(parent)==PARENT_BLOB
    assert blob(public[ROOT])==ROOT_BLOB
    old=load_module("prior_composer",parent);fix=load_module("corrected_composer",new)
    root=fix.reviewed_lock(public[ROOT])
    fix.exact_input(public[BRIDGE],root["existingExactInputs"][BRIDGE])
    bridge=json.loads(public[BRIDGE])
    # Use the actual pinned helpers; fixture specs are local test-only objects,
    # not substituted into a production root/CLI path.
    modules=[fix.checked_module(name,public[name],root) for name in HELPERS]
    counts={};cases={}
    def check(group,case,ok):
        assert ok,(group,case)
        counts[group]=counts.get(group,0)+1
        cases.setdefault(group,[]).append(case)
    a,b=functions(parent),functions(new)
    check("unchangedContract","only host_intake function changes",
          set(a)==set(b) and [k for k in a if a[k]!=b[k]]==["host_intake"])
    check("unchangedContract","exact root and inventory",
          old.reviewed_lock(public[ROOT])==root and old.inventory(root,bridge)==fix.inventory(root,bridge))
    for pg in MAJORS:
        members,raw,spec,edge=fixture(pg)
        x=read_fixture(old,spec,edge,modules,raw,raw)
        y=read_fixture(fix,spec,edge,modules,raw,raw)
        check("normalSynthetic","PG"+str(pg)+" coherent archive",accepted(x,spec) and accepted(y,spec)
              and x["result"]==y["result"] and y["opens"]==2)
        # Core members remain identical; the second observation has different
        # whole bytes. Previously that mismatch went unnoticed.
        mutations=[("unselected member",A)]
        if pg!=19: mutations.append(("selected member changed between observations",D))
        for label,path in mutations:
            altered=members.copy()
            altered[path]=altered[path][:-1]+b"2"
            second=pack(altered)
            assert len(second)==len(raw) and sha(second)!=sha(raw)
            before=read_fixture(old,spec,edge,modules,raw,second)
            after=read_fixture(fix,spec,edge,modules,raw,second)
            key="PG"+str(pg)+" "+label
            check("oldIncorrectStaticAccept",key,accepted(before,spec))
            check("correctedReject",key,after["status"]=="HOLD_NOT_RUN" and
                  after["reason"]=="SDK_CORE_ARCHIVE_IDENTITY")
        # Core-member and first-pass archive mismatch remain denied.
        changed=members.copy();changed[P]=changed[P][:-1]+b"0"
        wrong=pack(changed)
        a=read_fixture(old,spec,edge,modules,raw,wrong)
        b=read_fixture(fix,spec,edge,modules,raw,wrong)
        check("existingCoreDenial","PG"+str(pg)+" changed core",
              a["status"]==b["status"]=="HOLD_NOT_RUN" and
              a["reason"]==b["reason"]=="SDK_CORE_MEMBER_BYTES")
        changed=members.copy();changed[A]=changed[A][:-1]+b"9";wrong_first=pack(changed)
        a=read_fixture(old,spec,edge,modules,wrong_first,raw)
        b=read_fixture(fix,spec,edge,modules,wrong_first,raw)
        check("existingFirstPassDenial","PG"+str(pg)+" wrong whole archive",
              a["status"]==b["status"]=="HOLD_NOT_RUN" and a["opens"]==b["opens"]==1 and
              a["reason"]==b["reason"]=="SDK whole archive SHA256")
    return {"status":"PASS_OFFLINE_SDK_CORE_ARCHIVE_JOIN_ONLY","passed":sum(counts.values()),
            "counts":counts,"cases":cases,"newActualHostAdmissions":0,"hostOriginalsTotal":9,
            "sdkOriginalsTotal":5,"actualWindowsHostObserved":False,
            "actualFinalEdgesBound":0,"formalBindingCount":0,"dispatches":0}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("prior-composer","corrected-composer","reviewed-inputs"):
        p.add_argument("--"+name,type=pathlib.Path,required=True)
    a=p.parse_args()
    public={name:(a.reviewed_inputs/name).read_bytes() for name in (ROOT,BRIDGE,*HELPERS)}
    print(json.dumps(run(a.prior_composer.read_bytes(),a.corrected_composer.read_bytes(),public),sort_keys=True,indent=2))
if __name__=="__main__": main()
