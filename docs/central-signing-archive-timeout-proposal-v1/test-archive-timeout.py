#!/usr/bin/env python3
"""Offline reproduction of the signer archive timeout; no network/signing.
Reads exact public helper bytes only, applies the proposal in memory, and
uses synthetic streams/intent. Never creates an actual Run or authorization.
"""
import argparse
import ast
import contextlib
import hashlib
import io
import json
import pathlib
import re
import ssl
import sys
import types
from urllib.error import HTTPError, URLError

PINS = {
    "auth": "35f7791e054ea46134abf32688eb2328b3b2621f",
    "upstream": "147c2d67534e5ec417a1d758d36648531ca713d3",
    "contents": "9fa28c7408552fdd57599bafd131b82be639fdfa",
    "package": "6c85c00d5ae879c0b7b33841d3126a5dd0839c31",
    "manifest": "c3c234c3305811dfa95b241e8e7be5098f716d92",
    "caller": "f9a2754a90e12269a428388f9c55ae3f319d357e",
}
def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def apply_exact(raw,patch):
    """Apply only the reviewed unified diff to the exact original in memory."""
    old=raw.decode().splitlines(keepends=True)
    lines=patch.decode().splitlines(keepends=True)
    assert lines[:2]==["--- a/scripts/central-signing-auth.py\n","+++ b/scripts/central-signing-auth.py\n"]
    i=2;cursor=0;out=[];hunks=0
    while i<len(lines):
        m=re.fullmatch(r"@@ -(\d+),(\d+) \+(\d+),(\d+) @@\n",lines[i])
        assert m
        start,count,new_start,new_count=map(int,m.groups())
        assert start>=1 and start-1>=cursor
        out.extend(old[cursor:start-1]);cursor=start-1
        assert len(out)==new_start-1
        a=b=0;i+=1;hunks+=1
        while i<len(lines) and not lines[i].startswith("@@"):
            line=lines[i];i+=1
            assert line and line[0] in " +-"
            if line[0] in " -":
                assert cursor<len(old) and old[cursor]==line[1:],"hunk context mismatch"
                cursor+=1;a+=1
            if line[0] in " +":
                out.append(line[1:]);b+=1
        assert (a,b)==(count,new_count)
    out.extend(old[cursor:]);assert hunks==3
    return "".join(out).encode()

def load(name,raw):
    m=types.ModuleType(name);sys.modules[name]=m
    exec(compile(raw,name+".py","exec"),m.__dict__)
    return m

def run(raw,patch):
    for key,digest in PINS.items():assert blob(raw[key])==digest,key
    fixed=apply_exact(raw["auth"],patch)
    def defs(b):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    prior,new=defs(raw["auth"]),defs(fixed)
    assert set(prior)==set(new)
    changed=[k for k in prior if prior[k]!=new[k]]
    assert changed==["upstream_digest"],changed
    load("github_contents",raw["contents"])
    upstream=load("upstream_source",raw["upstream"])
    load("central-package",raw["package"])
    old=load("original_auth_fixture",raw["auth"])
    fixed_auth=load("corrected_auth_fixture",fixed)
    # Exact public declaration/workflow identity, but body and event/intent
    # here are synthetic. Do not interpret any fixture as a genuine approval.
    manifest=json.loads(raw["manifest"])
    repo=manifest["upstream"]["repository"];commit=manifest["upstream"]["commit"]
    expected_url="https://codeload.github.com/"+repo+"/tar.gz/"+commit
    source="02aa6a94177b3236e425bbe93c53f13dca8a5221"
    packaging="a58cd085a5cce82def87c232a51aadd900b5d687"
    pin="01c62a8f2c4ef29354641733c11bea5a4072a805"
    good=b"FIXTURE COMPLETE ARCHIVE BYTES"
    digest=hashlib.sha256(good).hexdigest()
    class Caller:
        def __truediv__(self,p):
            assert p==old.CALLER
            return self
        def read_text(self,encoding):
            assert encoding=="utf-8"
            return raw["caller"].decode()
    root=Caller()
    intent={**old.FIXED_FIELDS,"reusable_pin_sha":pin,"authentic_event":"schedule",
            "actor_login":"fixture-actor","head_sha":packaging,"run_id":101,
            "run_attempt":1,"run_invocation_uri":old.run_uri(101,1),
            "extension_name":"pg_textsearch","extension_source_sha":source,
            "upstream_tarball_sha256":digest,"issue_comment_id":None,"publishing_allowed":False}
    env={"GITHUB_EVENT_NAME":"schedule","GITHUB_REPOSITORY":old.REPOSITORY,
         "GITHUB_REF":old.REF,"GITHUB_WORKFLOW_REF":f"{old.REPOSITORY}/{old.CALLER}@{old.REF}",
         "GITHUB_RUN_ATTEMPT":"1","GITHUB_SHA":packaging,"GITHUB_WORKFLOW_SHA":packaging,
         "GITHUB_RUN_ID":"101","GITHUB_ACTOR":"fixture-actor","GITHUB_EVENT_PATH":"/fixture/event.json",
         "M1_JOB_WORKFLOW_SHA":pin,"M1_JOB_WORKFLOW_REPOSITORY":old.REPOSITORY,
         "M1_SIGNER_URI":old.signer_uri(pin),"M1_BUILD_CONFIG_URI":old.CONFIG_URI,
         "M1_AUTH_ARTIFACT":old.ARTIFACT_NAME,"M1_MAJOR":"17",
         **{name:str(intent[key]) for name,key in old.RUNTIME_INPUTS.items()}}
    def fake_git(root,*args):
        if args==("rev-parse","HEAD"):return packaging
        if args[:6]==("log","--first-parent","-1","--format=%H","HEAD","--"):
            assert args[6]=="extensions/pg_textsearch";return source
        assert args==("cat-file","blob","HEAD:extensions/pg_textsearch/extension.json")
        return raw["manifest"].decode()
    event_reader=lambda path,code:{"schedule":old.CRON}
    for m in (old,fixed_auth):m.git=fake_git;m.read_json=event_reader
    class Partial:
        def __init__(self):self.reads=0;self.closed=False
        def __enter__(self):return self
        def __exit__(self,*a):self.closed=True;return False
        def readable(self):return True
        def readinto(self,buf):
            self.reads+=1
            if self.reads==1:buf[:3]=b"bad";return 3
            raise TimeoutError("timed out")
    checks=[]
    def execute(name,m,responses,fn,expect_code=None,attempts=1,delays=0,url=expected_url):
        calls=[];backoff=[];items=list(responses)
        def opener(req,timeout):
            assert req.full_url==url and timeout==60
            assert not any(k.lower()=="authorization" for k in dict(req.header_items()))
            calls.append(req.full_url)
            assert items,"unexpected extra fetch"
            item=items.pop(0)
            if isinstance(item,Exception):raise item
            return io.BytesIO(item) if isinstance(item,bytes) else item
        saved_open=upstream.urlopen;upstream.urlopen=opener
        saved_time=getattr(m,"time",None)
        if saved_time is not None:m.time=types.SimpleNamespace(sleep=lambda sec:backoff.append(sec))
        try:
            try:
                result=fn(m)
            except Exception as exc:
                if expect_code is None:raise
                actual_code=exc.code if isinstance(exc,m.Denied) else type(exc).__name__
                assert actual_code==expect_code,(name,type(exc),str(exc))
                result=None
            else:assert expect_code is None,(name,"accepted")
        finally:
            upstream.urlopen=saved_open
            if saved_time is not None:m.time=saved_time
        assert len(calls)==attempts and backoff==[2]*delays and not items,(name,calls,backoff)
        checks.append({"case":name,"requests":attempts,"backoffs":delays,"outcome":expect_code or "PASS"})
        return result
    timeout=lambda:URLError(TimeoutError("timed out"))
    result=execute("old timeout reproduces exit1 path",old,[timeout()],
                 lambda m:m.upstream_digest(repo,commit),expect_code="URLError")
    # Original error reporting genuinely used the generic invalid-intent code.
    sink=io.StringIO()
    with contextlib.redirect_stderr(sink):assert old.report_error(timeout(),old.INVALID_INTENT)==1
    assert json.loads(sink.getvalue())=={"error_code":"AUTH_INTENT_MISSING_OR_INVALID","detail":"<urlopen error timed out>"}
    def full(m):
        m.validate_intent(intent);m.verify_runtime(intent,env)
        return m.verify_build_source(root,intent,17)
    assert execute("first response complete",fixed_auth,[good],full)["upstream_commit"]==commit
    assert execute("timed out then exact archive",fixed_auth,[timeout(),good],full,attempts=2,delays=1)["upstream_commit"]==commit
    partial=Partial()
    assert execute("partial response timeout reopens whole archive",fixed_auth,[partial,good],full,attempts=2,delays=1)["upstream_commit"]==commit
    assert partial.closed
    execute("two timeouts fail closed",fixed_auth,[timeout(),timeout()],full,"AUTH_UPSTREAM_ARCHIVE_TIMEOUT",2,1)
    for status in (403,404,429,503):
        execute(f"HTTP {status} is not retried",fixed_auth,[HTTPError(expected_url,status,"fixture",{},None)],full,"HTTPError")
    execute("TLS rejection is not retried",fixed_auth,[URLError(ssl.SSLCertVerificationError("fixture"))],full,"URLError")
    execute("wrong archive SHA fails with no retry",fixed_auth,[b"WRONG"],full,old.BAD_SHA)
    execute("wrong archive SHA after timeout remains rejected",fixed_auth,[timeout(),b"WRONG"],full,old.BAD_SHA,2,1)
    execute("old invalid repository references missing AuthError",old,[],lambda m:m.upstream_digest("bad",commit), "NameError",0)
    execute("invalid repository retains BAD_TARGET without fetch",fixed_auth,[],lambda m:m.upstream_digest("bad",commit),old.BAD_TARGET,0)
    gitlab="dalibo/postgresql_anonymizer";gsha="af44448668924dbe4c9b952ef7cc4ccf8b7091b3"
    assert execute("existing GitLab archive URI remains exact",fixed_auth,[good],
      lambda m:m.upstream_digest(gitlab,gsha,host="gitlab.com"),
      url=f"https://gitlab.com/{gitlab}/-/archive/{gsha}/postgresql_anonymizer-{gsha}.tar.gz")==digest
    execute("attempt2 denied before archive fetch",fixed_auth,[],lambda m:m.verify_runtime(intent,{**env,"GITHUB_RUN_ATTEMPT":"2"}),"AUTH_RUN_ATTEMPT_MISMATCH",0)
    execute("different upstream intent SHA denied before archive fetch",fixed_auth,[],
      lambda m:m.verify_runtime(intent,{**env,"M1_UPSTREAM_TARBALL_SHA256":"f"*64}),old.BAD_SHA,0)
    execute("publishing flag still denied",fixed_auth,[],lambda m:m.validate_intent({**intent,"publishing_allowed":True}),"AUTH_PUBLISHING_FORBIDDEN",0)
    execute("caller source pin mismatch denied before archive fetch",fixed_auth,[],
      lambda m:m.verify_build_source(root,{**intent,"head_sha":"f"*40},17),old.BAD_SHA,0)
    return {"testsPassed":len(checks),"cases":checks,"changedFunction":changed,
            "unchangedFunctionsAndClasses":len(prior)-len(changed),"fixedAuthBlob":blob(fixed),
            "fixtureOnly":True,"networkRequests":0,"dispatches":0,"signaturesCreated":0}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in (*PINS,"patch"):p.add_argument("--"+n,required=True,type=pathlib.Path)
    q=p.parse_args()
    raw={name:getattr(q,name).read_bytes() for name in PINS}
    print(json.dumps(run(raw,q.patch.read_bytes()),indent=2,sort_keys=True))
if __name__=="__main__":main()
