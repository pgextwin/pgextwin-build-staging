#!/usr/bin/env python3
"""Verify exact Q3C compiler-checkpoint identity with offline prior fixtures.

The real existing #640 fixture generator reuses five exact retained old inputs.
All future-shaped control/frame/checkpoint/package observations are private
memory fixtures; standard route still unavailable. No new original, build,
actual compiler checkpoint, workflow, host, or formal operation is produced.
"""
import argparse,ast,contextlib,copy,hashlib,io,json,pathlib,types,zipfile

PARENT="70681759f254460fbff47a81523b7473d342c446"
HARNESS="6e46ebc722801ea7492ab947182d7b6a010f8a0a"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def module(name,raw):
    mod=types.ModuleType(name);exec(compile(raw,name+".py","exec"),mod.__dict__);return mod
class MemoryFile:
    def __init__(self,raw):self.raw=raw
    def read_bytes(self):return self.raw
class MemoryScripts:
    def __init__(self,raw):self.raw=raw
    def __truediv__(self,name):return MemoryFile(self.raw[name])

def run(parent,new,prior_harness,pr600,candidate_root,retained_root):
    assert blob(parent)==PARENT and blob(prior_harness)==HARNESS
    # Independently rerun the complete exact #640 harness with the corrected
    # helper, using its existing original byte checks and fixture generator.
    # Script bytes live only in memory; candidate/retained original paths are
    # actual prior local files. No test writes the private package.
    expected={
      "NOTICE.proposed.txt":"0656ec886ebbf578267873dc52417d77d3c987e3",
      "rehearsal-lock.json":"d232853b9cf3e296294adca7402aeb65a9f24383",
      "q3c-corresponding-source-v3.py":"cb91b973d8c36be031dffc67fb2063ef1597d603",
      "q3c-source-delivery-layout-rehearsal.py":"4fd66ad59af5a6c9f86fd868a9aeb8f23388ab81"}
    assert set(pr600)==set(expected) and all(blob(pr600[n])==x for n,x in expected.items())
    args=types.SimpleNamespace(candidate_root=pathlib.Path(candidate_root),retained_root=pathlib.Path(retained_root),
        pr600_scripts=MemoryScripts(pr600),pr600_lock=MemoryFile(pr600["rehearsal-lock.json"]),
        pr600_notice=MemoryFile(pr600["NOTICE.proposed.txt"]),join_helper=MemoryFile(new))
    original=argparse.ArgumentParser.parse_args
    out=io.StringIO();env={"__name__":"q3c_previous_fixture"}
    try:
        argparse.ArgumentParser.parse_args=lambda *a,**k:args
        with contextlib.redirect_stdout(out):
            exec(compile(prior_harness,"exact_prior640_fixture.py","exec"),env)
    finally:argparse.ArgumentParser.parse_args=original
    reports=[json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
    summary=reports[-1]["summary"]
    assert summary=={"cases":31,"positivesPassed":5,"negativesRejected":26,"falseAccepts":[],"falseRejects":[]},summary
    assert len(env["B"])==5 and not any(env["routes"].values())
    old=module("old640",parent);fix=module("corrected_checkpoint",new)
    manifest=env["manifest"];controls=env["actual"];date=env["date"];helper=env["h"]
    groups={};detail={}
    def check(group,label,ok):
        assert ok,(group,label);groups.setdefault(group,[]).append(label)
    check("prior640Regression","exact previous five positive and 26 negative",True)
    def context_and_inputs(pg):
        x=env["B"][pg]
        frame={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":"q3c|"+str(pg),
            "mode":"BUILD_COMPARE","extension_upstream_commit":old.VERSION,"candidate_source_head":"a"*40,
            "effective_recipe_sha256":"b"*64,"sdk":{"sha256":"c"*64}}
        lock={"candidateSourceHead":frame["candidate_source_head"]}
        fraw=old.canonical(frame);lraw=old.canonical(lock)
        ctx=old.validate_context(frame,lock)
        expected_ck=old.make_checkpoint(x["g"],x["up"],ctx,sha(fraw),sha(lraw))
        return x,fraw,lraw,expected_ck
    def invoke(m,pg,ckraw):
        # Exercise actual post-finalize argument flow. The privately reviewed
        # future profile/control route is *not* supplied: stub that external
        # fixture source profile and explicit reads with already verified
        # bytes. Actual prepare/checkpoint/join code runs; no writes.
        x,fraw,lraw,_=context_and_inputs(pg)
        root=pathlib.Path(retained_root).resolve(strict=True)
        generated=root/f"q3c-pg{pg}-samebyte-diagnostic-private"
        fake=root/"fixture-only-never-written"
        files={str(generated/n):raw for n,raw in x["g"].items()}
        files.update({str(fake/"checkpoint.json"):ckraw,str(fake/"source.zip"):x["source"],
            str(fake/"final.zip"):x["pack"],str(fake/"built.dll"):x["dll"],str(fake/"lib/q3c.dll"):x["dll"]})
        ctxargs=types.SimpleNamespace(mode="post-finalize",root=pathlib.Path(candidate_root)/"build",
            manifest=fake/"manifest.json",control_lock=MemoryFile(lraw),control_lock_sha=sha(lraw),
            private_frame=MemoryFile(fraw),private_frame_sha=sha(fraw),upstream=fake,
            owned_work=root,generated_dir=generated,checkpoint=fake/"checkpoint.json",
            source_zip=fake/"source.zip",final_zip=fake/"final.zip",built_dll=fake/"built.dll",pg_root=fake)
        fixture_helper=dict(helper)
        fixture_helper["profile"]=lambda *a: (manifest,controls,date)
        fixture_helper["read_map"]=lambda *a:x["up"]
        saved=(m.load_helper,m.read_owned,argparse.ArgumentParser.parse_args)
        out=io.StringIO()
        try:
            m.load_helper=lambda root:fixture_helper
            m.read_owned=lambda owned,path:files[str(path)]
            argparse.ArgumentParser.parse_args=lambda *a,**k:ctxargs
            with contextlib.redirect_stdout(out):
                m.main()
            parsed=json.loads(out.getvalue())
            assert parsed["status"]=="Q3C_SOURCE_AND_DLL_BYTE_JOIN_ONLY_NOT_FORMAL"
            assert parsed["actualCompileProvenByThisCheck"] is False and parsed["actualRuntimeProvenByThisCheck"] is False
            assert parsed["formalBindingCount"]==0
            return {"accepted":True,"reportedCheckpointSha256":parsed["checkpointSha256"],"actualCheckpointSha256":sha(ckraw),"formal":0}
        except (ValueError,KeyError,TypeError,zipfile.BadZipFile) as exc:
            assert not out.getvalue()
            return {"accepted":False,"reason":str(exc),"formal":0}
        finally:
            m.load_helper,m.read_owned,argparse.ArgumentParser.parse_args=saved
    for pg in sorted(env["B"]):
        _,_,_,ck=context_and_inputs(pg);raw=old.canonical(ck)
        a,b=invoke(old,pg,raw),invoke(fix,pg,raw)
        check("canonicalFiveFixtures","PG"+str(pg),a==b and b["accepted"] and b["reportedCheckpointSha256"]==sha(raw))
    _,_,_,ck=context_and_inputs(15);raw=old.canonical(ck)
    variants=[
       ("pretty replacement of emitted checkpoint",json.dumps(ck,indent=2,sort_keys=True).encode()+b"\n"),
       ("reordered top-level serialized members",json.dumps(dict(reversed(list(sorted(ck.items())))),separators=(",",":")).encode()+b"\n"),
       ("omitted emitter newline",raw.rstrip(b"\n")),
       ("prepended UTF-8 BOM",b"\xef\xbb\xbf"+raw),
       ("contradictory duplicate raw checkpoint key",b'{"privateFrameSha256":"not-the-bound-frame",'+raw[1:]),
       ("contradictory duplicate nested byte count",raw.replace(b'"bytes":',b'"bytes":0,"bytes":',1))]
    for label,modified in variants:
        assert modified!=raw and json.loads(modified)==ck
        a,b=invoke(old,15,modified),invoke(fix,15,modified)
        detail[label]={"priorAccepted":a["accepted"],"priorReportedActualByteIdentity":a.get("reportedCheckpointSha256")==a.get("actualCheckpointSha256"),
          "correctedReason":b.get("reason")}
        check("oldRawCheckpointMisidentified",label,a["accepted"] and a["reportedCheckpointSha256"]==sha(raw) and
              a["reportedCheckpointSha256"]!=sha(modified))
        check("correctedRawCheckpointRefusal",label,not b["accepted"] and b["reason"]=="COMPILER_INPUT_CHECKPOINT_EMITTED_BYTES_MISMATCH")
    for name in old.GENERATED:
        wrong=copy.deepcopy(ck);wrong["generated"][name]["bytes"]=float(wrong["generated"][name]["bytes"])
        modified=old.canonical(wrong);assert wrong==ck and modified!=raw
        a,b=invoke(old,15,modified),invoke(fix,15,modified)
        detail["noncanonical generated count "+name]={"priorAccepted":a["accepted"],"correctedReason":b.get("reason")}
        check("oldNoncanonicalCheckpointCountAccepted",name,a["accepted"])
        check("correctedCheckpointCountRefusal",name,not b["accepted"] and b["reason"]=="COMPILER_INPUT_CHECKPOINT_DRIFT")
    # Existing bounded semantic drift failures remain failures.
    for label,key,val in [("wrong frame SHA","privateFrameSha256","0"*64),
                          ("wrong reviewed control SHA","reviewedControlLockSha256","0"*64),
                          ("wrong upstream roster SHA","upstreamRosterSha256","0"*64)]:
        wrong=copy.deepcopy(ck);wrong[key]=val;data=old.canonical(wrong)
        a,b=invoke(old,15,data),invoke(fix,15,data)
        check("existingCheckpointDriftRefusal",label,not a["accepted"] and not b["accepted"])
    def functions(source):
        return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
    a,b=functions(parent),functions(new)
    check("unchangedContract","only checkpoint comparison, reader and post-finalize call modified",
          set(b)-set(a)=={"checkpoint_from_bytes"} and {k for k in a if a[k]!=b[k]}=={"compare_compiler_inputs","main"})
    check("unchangedContract","emitter canonical representation unchanged",old.canonical(ck)==fix.canonical(ck))
    return {"status":"PASS_OFFLINE_Q3C_CHECKPOINT_BYTE_IDENTITY_ONLY","passed":sum(map(len,groups.values())),
        "counts":{k:len(v) for k,v in groups.items()},"cases":groups,"counterexamples":detail,
        "prior640Regression":summary,"actualHeldOldOriginals":len(env["B"]),
        "actualStandardRouteAvailable":False,"actualNewCorrespondingSourceBindings":0,"formalBindingCount":0,"dispatches":0}
def main():
    p=argparse.ArgumentParser()
    for name in ("prior","corrected","prior-harness","pr600-scripts","pr600-lock","pr600-notice","candidate-root","retained-root"):
        p.add_argument("--"+name,type=pathlib.Path,required=True)
    a=p.parse_args()
    public={n:(a.pr600_scripts/n).read_bytes() for n in ("q3c-corresponding-source-v3.py","q3c-source-delivery-layout-rehearsal.py")}
    public["rehearsal-lock.json"]=a.pr600_lock.read_bytes();public["NOTICE.proposed.txt"]=a.pr600_notice.read_bytes()
    print(json.dumps(run(a.prior.read_bytes(),a.corrected.read_bytes(),a.prior_harness.read_bytes(),public,
        a.candidate_root,a.retained_root),sort_keys=True,indent=2))
if __name__=="__main__":main()
