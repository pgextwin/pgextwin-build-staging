#!/usr/bin/env python3
"""Offline existing generated29 comparator namespace regression.

Uses only an already retained, byte-locked original as an install roster.
All changed ZIPs are benign synthetic memory fixtures; no extract/write,
new original acquisition, Windows execution, approval, or formal operation.
"""
import argparse
import ast
import hashlib
import io
import json
import pathlib
import stat
import struct
import types
import zipfile

PARENT_BLOB="97ebd091f97af294090d882cf6fbe6713d80b74c"
ROOT_BLOB="3d3fbd527fae6b44f0fc2dfac21379ef918795a0"
HARNESS_BLOB="f196a64b92305777a7ba8cce3400a3f21c97453c"
def sha(raw): return hashlib.sha256(raw).hexdigest()
def blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def module(name,raw):
    m=types.ModuleType(name);exec(compile(raw,name+".py","exec"),m.__dict__);return m
def pack(entries):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_STORED) as ar:
        for name,raw in entries:
            item=zipfile.ZipInfo(name,(2020,1,1,0,0,0))
            item.create_system=3
            item.external_attr=((stat.S_IFDIR|0o755)<<16|0x10) if name.endswith("/") else ((stat.S_IFREG|0o644)<<16)
            ar.writestr(item,raw)
    return stream.getvalue()
def central_offset(data,member):
    with zipfile.ZipFile(io.BytesIO(data)) as ar:
        off=ar.start_dir
        for item in ar.infolist():
            assert data[off:off+4]==b"PK\x01\x02"
            n,e,c=struct.unpack_from("<HHH",data,off+28)
            name=data[off+46:off+46+n]
            if item.filename==member:
                assert name==member.encode("ascii")
                return off,item.header_offset
            off+=46+n+e+c
    raise AssertionError("fixture central member missing")
def malformed_name(raw,name):
    data=bytearray(raw);central,local=central_offset(raw,name)
    i=name.index("X")
    assert data[central+46+i]==data[local+30+i]==ord("X")
    data[central+46+i]=data[local+30+i]=0
    return bytes(data)
def malformed_dir_crc(raw,name):
    data=bytearray(raw);central,local=central_offset(raw,name)
    struct.pack_into("<I",data,central+16,0x12345678)
    struct.pack_into("<I",data,local+14,0x12345678)
    return bytes(data)
def malformed_dir_local_name(raw,name):
    data=bytearray(raw);_,local=central_offset(raw,name)
    data[local+30]=ord("x") if name[0]!="x" else ord("y")
    return bytes(data)
def invoke(h,code,root,slot,raw):
    try:
        return h.invoke(code,{"root":root,"package":raw},["--lock","root","--slot",slot,"--candidate-zip","package"])
    except (zipfile.BadZipFile,RuntimeError,NotImplementedError) as e:
        # Exception before any comparison result is a refusal, not SAME.
        return {"exit":1,"exception":type(e).__name__}
def same(result):
    return (result["exit"]==0 and result.get("result",{}).get("comparison")=="SAME_INSTALL_MEMBER_BYTES_ONLY"
            and result["result"]["formal_binding_count"]==0)
def refused(result):
    return result["exit"]!=0 and "result" not in result
def differs(result):
    return result["exit"]==2 and result.get("result",{}).get("comparison")=="INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED"
def run(parent,new,root,harness,actual_dirs):
    assert blob(parent)==PARENT_BLOB and blob(root)==ROOT_BLOB and blob(harness)==HARNESS_BLOB
    h=module("prior_root_test",harness);p=json.loads(root)
    groups={}
    def check(group,label,ok):
        assert ok,(group,label);groups.setdefault(group,[]).append(label)
    baseline=next(r for r in p["slots"] if r["slot_key"]=="rum|15")
    raw=h.actual_outer(actual_dirs,baseline["artifact_id"],baseline["outer_bytes"],baseline["outer_sha256"])
    assert raw is not None,"already retained exact RUM PG15 baseline required"
    inner=h.get_inner(raw,baseline["inner_name"],baseline["inner_bytes"],baseline["inner_sha256"])
    with zipfile.ZipFile(io.BytesIO(inner)) as ar:
        files=[(name,ar.read(name)) for name in baseline["install_members"]]
    assert h.member_facts(dict(files))==baseline["install_members"]
    slot=baseline["slot_key"];dll=next(n for n,_ in files if n.startswith("lib/"))
    sql=next(n for n,_ in files if n.startswith("share/extension/"))
    def pair(data): return invoke(h,parent,root,slot,data),invoke(h,new,root,slot,data)
    a,b=pair(inner);check("actualRetainedFixture","held original inner and locked installed map",same(a) and a==b)
    invalid=[
        ("regular root lib with DLL child",pack(files+[("lib",b"fixture")])),
        ("case-folded parent and lexical sibling",pack(files+[("LIB",b"fixture"),("lib-note.txt",b"fixture")])),
        ("regular root share with SQL child",pack(files+[("share",b"fixture")])),
        ("regular share/extension parent before SQL child",pack([("share/extension",b"fixture")]+files)),
        ("DLL file with explicit directory descendant",pack(files+[(dll+"/child/",b"")])),
        ("SQL file with case-folded directory descendant",pack(files+[(sql.upper()+"/child/",b"")])),
        ("noninstall regular path with case-folded child",pack(files+[("fixture-note",b"text"),("FIXTURE-NOTE/child.txt",b"text")])),
    ]
    named="fixtureXnote.txt"
    invalid.append(("raw ZIP name truncated at NUL",malformed_name(pack(files+[(named,b"text")]),named)))
    named="fixture-empty-dir/"
    invalid.append(("empty directory with contradictory CRC",malformed_dir_crc(pack(files+[(named,b"")]),named)))
    invalid.append(("directory local and central header name mismatch",
                   malformed_dir_local_name(pack(files+[(named,b"")]),named)))
    for label,data in invalid:
        a,b=pair(data)
        check("oldIncorrectSame",label,same(a))
        check("correctedRefusal",label,refused(b))
    positives=[
      ("synthetic exact install only",pack(files)),
      ("explicit valid parent directories",pack([("lib/",b""),("share/",b""),("share/extension/",b"")]+files)),
      ("empty unrelated directory and independent NOTICE change",pack(files+[("fixture-dir/",b""),("NOTICE",b"fixture notice text")])),
      ("valid nested noninstall member",pack(files+[("fixture-dir/",b""),("fixture-dir/child.txt",b"text")]))]
    for label,data in positives:
        a,b=pair(data);check("normalSynthetic",label,same(a) and a==b)
    changed=[(n,v+b"fixture" if n==dll else v) for n,v in files]
    for label,data in [("changed installed member",pack(changed)),
                        ("case variant extra runtime path",pack(files+[("BIN/fixture-extra.dat",b"test")]))]:
        a,b=pair(data);check("existingDifference",label,differs(a) and a==b)
    for label,data in [("case-colliding duplicate",pack(files+[(dll.upper(),b"duplicate")])),
                       ("unsafe relative traversal",pack(files+[("../fixture.txt",b"test")])),
                       ("disallowed special path character",pack(files+[("fixture:note",b"test")]))]:
        a,b=pair(data);check("existingRefusal",label,refused(a) and refused(b))
    def functions(source):
        return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
    a,b=functions(parent),functions(new)
    check("unchangedContract","only ZIP inspection function changes",
          set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={"inspect_bytes"})
    return {"status":"PASS_OFFLINE_PACKAGE_NAMESPACE_ONLY","passed":sum(map(len,groups.values())),
            "counts":{k:len(v) for k,v in groups.items()},"cases":groups,
            "actualRetainedFixture":slot,"actualRetainedInstalledMembers":len(files),
            "generatedComparisonScope":29,"actualNewFinalOutputsCompared":0,"formalBindingCount":0,"dispatches":0}
def main():
    q=argparse.ArgumentParser()
    for n in ("prior","corrected","root","prior-harness"):q.add_argument("--"+n,type=pathlib.Path,required=True)
    q.add_argument("--retained-dir",type=pathlib.Path,action="append",default=[])
    q.add_argument("--retained-file",type=pathlib.Path,action="append",default=[])
    x=q.parse_args()
    print(json.dumps(run(x.prior.read_bytes(),x.corrected.read_bytes(),x.root.read_bytes(),
                         x.prior_harness.read_bytes(),(x.retained_dir,x.retained_file)),sort_keys=True,indent=2))
if __name__=="__main__": main()
