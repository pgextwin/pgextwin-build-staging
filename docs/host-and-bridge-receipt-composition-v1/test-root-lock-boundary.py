#!/usr/bin/env python3
"""Offline regression for the actual #598 standalone trust root.
Memory-only synthetic SDK fixtures; optional exact historical receipt files.
No host admission, private data output, network or external operation.
"""
import argparse
import contextlib
import copy
import hashlib
import io
import json
import pathlib
import stat
import sys
import types
import zipfile

ROOT = pathlib.Path("/synthetic-offline-host-review")
LOCK = "receipt-composition-lock.json"
BRIDGE = "provider-sdk-lock.json"
HELPERS = ("compare-final-dependency-inputs.py", "verify-final-local-tar-original.py",
           "verify-winflex-local-original.py")
OLD_BLOB = "a81301866c69c92b83b040f1b36b039c78262c6f"
ROOT_BLOB = "780f28400f4ae306792a58fb8d53039edc85aeb8"

def sha(raw): return hashlib.sha256(raw).hexdigest()
def blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def js(obj): return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
def new_module(raw):
    m=types.ModuleType("composer")
    exec(compile(raw,"composer.py","exec"),m.__dict__)
    return m

class MemoryArchive(io.BytesIO):
    """Read-only fixture I/O modeled as an already supplied local archive.
    This is NOT a Windows path/ACL or real SDK observation.
    """
    def __init__(self,raw,name):
        super().__init__(raw)
        self.raw=raw;self.name=name;self.parents=()
        self.info=types.SimpleNamespace(st_mode=stat.S_IFREG|0o444,st_size=len(raw),
                       st_mtime_ns=1,st_file_attributes=0)
    def lstat(self): return self.info
    def is_absolute(self): return True
    def is_symlink(self): return False
    def open(self,mode):
        assert mode=="rb"
        return io.BytesIO(self.raw)
    def read_bytes(self): return self.raw

def zip_fixture(members):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:
        for n,v in members.items():
            z.writestr(zipfile.ZipInfo(n,(2020,1,1,0,0,0)),v)
    return b.getvalue()

def alternate_19(trusted, members, postgres, implib):
    """Build a synthetic unreviewed root payload; no production pins changed."""
    x=copy.deepcopy(trusted)
    s=next(y for y in x["hostOriginalSpecs"] if y["key"]=="sdk:19")
    raw=zip_fixture(members)
    s.update(bytes=len(raw),sha256=sha(raw),entryCount=len(members))
    for role,name in (("postgresMember",postgres),("importMember",implib)):
        s[role]={"path":name,"bytes":len(members[name]),"sha256":sha(members[name])}
    return js(x),MemoryArchive(raw,s["filename"])

def invoke(code, public, mode="inventory", key=None, archive=None, receipt=None):
    """Execute the original CLI logic, replacing fixture-only filesystem I/O.
    Actual historical receipts remain real read-only files.
    """
    m=new_module(code)
    orig_read=m.read;orig_intake=m.host_intake;orig_checked=m.checked_module
    opened=[];loaded=[];intake=[]
    def local_read(p,limit):
        if p.parent==ROOT:
            opened.append(p.name)
            data=public[p.name]
            assert 0<len(data)<=limit
            return data
        return orig_read(p,limit)
    def checked(*args):
        val=orig_checked(*args);loaded.append(args[0]);return val
    def fixture_intake(spec,path,*mods):
        assert archive is not None
        intake.append(spec["key"])
        return orig_intake(spec,archive,*mods)
    m.read=local_read;m.checked_module=checked;m.host_intake=fixture_intake
    argv=["composer","--lock",str(ROOT/LOCK),"--bridge-lock",str(ROOT/BRIDGE),
          "--existing-scripts",str(ROOT),"--mode",mode]
    if key:
        argv+=["--slot" if mode=="historical" else "--key",key]
    if archive:
        argv+=["--file",str(ROOT/archive.name)]
    if receipt:
        argv+=["--file",str(receipt)]
    save=sys.argv;out=io.StringIO()
    try:
        sys.argv=argv
        with contextlib.redirect_stdout(out): rc=m.main()
    finally: sys.argv=save
    return {"exit":rc,"result":json.loads(out.getvalue()),"opened":opened,
            "loaded":loaded,"intake":intake}

def public_with(public,raw): return {**public,LOCK:raw}

def run(old,new,public,historical_dir=None):
    assert blob(old)==OLD_BLOB
    assert blob(public[LOCK])==ROOT_BLOB
    trusted=json.loads(public[LOCK]); counts={}; report={}
    def check(group,name,ok):
        assert ok,(group,name)
        counts[group]=counts.get(group,0)+1
        report.setdefault(group,[]).append(name)
    def deny_root(result):
        return (result["exit"]==2 and result["result"]==
                {"status":"HOLD_NOT_RUN","reason":"EXACT_REVIEWED_ROOT_LOCK",
                 "formalBindingCount":0,"dispatches":0} and
                result["opened"]==[LOCK] and not result["loaded"] and not result["intake"])
    a=invoke(old,public);b=invoke(new,public)
    check("exactPublicPositive","both inventory CLI results identical; nine originals; 20+8 edges",
          a==b and b["exit"]==0 and b["result"]["hostOriginals"]==9 and
          b["result"]["finalEdgesBound"]==b["result"]["actualHostAdmissions"]==0 and
          b["result"]["centralEdges"]==20 and b["result"]["selectedSdkEdges"]==8)
    check("exactPublicPositive","existing root blob and whole SHA unchanged",
          sha(public[LOCK])=="3257a3b3f8586535d71cb54878deba525f55d346427d0cc1f172f855e3b13bff")
    for s in trusted["hostOriginalSpecs"]:
        # Exact pinned helpers are actually loaded; original absence is not a pass.
        r=invoke(new,public,"intake",s["key"])
        check("unsuppliedHost","missing "+s["key"],r["exit"]==2 and
              r["result"]["reason"]=="ORIGINAL_FILE_REQUIRED" and
              r["loaded"]==list(HELPERS) and not r["intake"])
        arc=MemoryArchive(b"SYNTHETIC_NOT_THE_ORIGINAL",s["filename"])
        r=invoke(new,public,"intake",s["key"],arc)
        check("wrongHostBytes","same basename wrong raw "+s["key"],r["exit"]==2 and
              r["result"]["reason"]=="PINNED_EXPECTED_ARCHIVE_SIZE")

    postgres="pgsql/bin/postgres.exe";implib="pgsql/lib/postgres.lib"
    a={postgres:b"SYNTHETIC_POSTGRES_BYTES",implib:b"SYNTHETIC_IMPLIB_BYTES"}
    cases=[
        ("unrelated synthetic SDK byte identity",a,postgres,implib),
        ("unreviewed extra archive member",{**a,"pgsql/extra.bin":b"SYNTHETIC"},postgres,implib),
        ("missing original core member / substituted member path",
         {"pgsql/bin/substitute.exe":a[postgres],implib:a[implib]},"pgsql/bin/substitute.exe",implib),
        ("member bytes interchanged",{postgres:a[implib],implib:a[postgres]},postgres,implib)]
    for name,members,p,l in cases:
        raw,arc=alternate_19(trusted,members,p,l);f=public_with(public,raw)
        orig=invoke(old,f,"intake","sdk:19",arc)
        # Use a distinct file-like object for each execution.
        fixed=invoke(new,f,"intake","sdk:19",MemoryArchive(arc.raw,arc.name))
        check("oldFalseStaticAcceptance",name,orig["exit"]==0 and
              orig["result"]["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and
              orig["result"]["actual"]["archive"]["sha256"]==sha(arc.raw))
        check("correctedRootRejection",name,deny_root(fixed))

    # A harmless test-only module illustrates the trust-root issue. No code
    # from an unreviewed sender is executed; the test assignment has no I/O.
    helper="verify-winflex-local-original.py"
    sample=b"TEST_FIXTURE_MARKER = True\n"
    x=copy.deepcopy(trusted);x["existingExactInputs"][helper]={"bytes":len(sample),"sha256":sha(sample)}
    f=public_with({**public,helper:sample},js(x))
    r=invoke(old,f,"intake","winflex")
    check("oldUnreviewedHelperLoaded","subordinate helper self-repinned by root input",
          helper in r["loaded"] and r["result"]["reason"]=="ORIGINAL_FILE_REQUIRED")
    check("correctedRootRejection","helper self-repin rejected before load",
          deny_root(invoke(new,f,"intake","winflex")))
    r=invoke(new,{**public,helper:sample},"intake","winflex")
    check("subordinatePinRejection","altered helper with unchanged root",
          r["exit"]==2 and r["result"]["reason"]=="EXACT_REVIEWED_HELPER_OR_LOCK" and helper not in r["loaded"])
    r=invoke(new,{**public,BRIDGE:public[BRIDGE]+b"\n"},"inventory")
    check("subordinatePinRejection","altered bridge lock with unchanged root",
          r["exit"]==2 and r["result"]["reason"]=="EXACT_REVIEWED_HELPER_OR_LOCK" and not r["loaded"])

    # Equivalent JSON formatting is not the independently reviewed object.
    variants=[("whitespace only",public[LOCK]+b"\n"),
              ("duplicate JSON key",b'{"schema":"other",'+public[LOCK][1:]),
              ("same length key identity swap",public[LOCK].replace(b'"key": "sdk:19"',b'"key": "sdk:90"')),
              ("same length altered archive digest",public[LOCK].replace(
               b"f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80",b"0"*64))]
    for name,raw in variants:
        assert raw!=public[LOCK]
        f=public_with(public,raw)
        check("correctedRootRejection",name,deny_root(invoke(new,f)))

    count=0;paths=[]
    if historical_dir is not None:
        for h in trusted["historicalConsumerReceipts"]:
            matches=list(historical_dir.glob("*"+str(h["artifactId"])+"*.zip"))
            exact=[p for p in matches if p.is_file() and p.stat().st_size==h["outerBytes"]
                   and sha(p.read_bytes())==h["outerSha256"]]
            if not exact: continue
            p=exact[0];paths.append((h,p))
            orig=invoke(old,public,"historical",h["slot"],receipt=p)
            fix=invoke(new,public,"historical",h["slot"],receipt=p)
            check("actualHistoricalRegression",h["slot"],orig==fix and fix["exit"]==0 and
                  fix["result"]["status"]=="HISTORICAL_ONLY_NO_FINAL_JOIN" and
                  fix["result"]["actualReadbackSha256"]==sha(zipfile.ZipFile(io.BytesIO(p.read_bytes())).read("readback.json")) and
                  (h["expectedReadbackSha256"] is None or fix["result"]["actualReadbackSha256"]==h["expectedReadbackSha256"]) and
                  fix["result"]["actualFinalOutputProved"] is False and fix["result"]["formalBindingCount"]==0)
            count+=1
        for i,(h,p) in enumerate(paths):
            other=paths[(i+1)%len(paths)][0]
            if other["slot"]==h["slot"]: continue
            r=invoke(new,public,"historical",other["slot"],receipt=p)
            check("actualCrossSlotDenial",h["slot"]+" -> "+other["slot"],
                  r["exit"]==2 and r["result"]["reason"]=="ACTUAL_RECEIPT_ZIP_IDENTITY")
    return {"status":"OFFLINE_ROOT_LOCK_REGRESSION_ONLY","passed":sum(counts.values()),
            "counts":counts,"cases":report,"actualHistoricalRetainedReadbacks":count,
            "hostPositiveAdmissions":0,"actualFinalEdgesBound":0,"formalBindingCount":0,
            "dispatches":0,"actualWindowsHostObserved":False,"syntheticHostArchivesOnly":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for x in ("prior-composer","corrected-composer","reviewed-inputs"):
        p.add_argument("--"+x,type=pathlib.Path,required=True)
    p.add_argument("--retained-historical-dir",type=pathlib.Path)
    args=p.parse_args()
    public={n:(args.reviewed_inputs/n).read_bytes() for n in (LOCK,BRIDGE,*HELPERS)}
    print(json.dumps(run(args.prior_composer.read_bytes(),args.corrected_composer.read_bytes(),
              public,args.retained_historical_dir),indent=2,sort_keys=True))
if __name__=="__main__": main()
