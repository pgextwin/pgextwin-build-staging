#!/usr/bin/env python3
"""Independent negative/CLI/intent-emission replay of the #638 proposal.
All streams, event/intent records and local writes are synthetic memory fixtures.
No actual GitHub action, external GET, signature, or authorization is performed.
"""
import argparse
import contextlib
import hashlib
import http.client
import io
import json
import pathlib
import ssl
import sys
import types
from unittest.mock import patch as mock_patch
from urllib.error import HTTPError, URLError

PARENT_TEST_BLOB="30220dbd52fd160753f806a753c445461584776a"
PARENT_PATCH_BLOB="b0bdf80f788918d87784181aa28daa43ad2b95aa"

def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def run(raw,proposal,parent_source):
    assert blob(parent_source)==PARENT_TEST_BLOB and blob(proposal)==PARENT_PATCH_BLOB
    parent=types.ModuleType("parent638")
    exec(compile(parent_source,"parent638.py","exec"),parent.__dict__)
    prior=parent.run(raw,proposal)
    assert prior["testsPassed"]==19 and prior["fixedAuthBlob"]=="f170c16351e817449d6781621be9f69c7a414f92"
    # The exact parent runner loaded the actual pinned helpers in memory.
    upstream=sys.modules["upstream_source"]
    auth=parent.load("cross_auth638",parent.apply_exact(raw["auth"],proposal))
    manifest=json.loads(raw["manifest"]);repo=manifest["upstream"]["repository"];commit=manifest["upstream"]["commit"]
    url=upstream.archive_url(None,repo,commit)
    main="a58cd085a5cce82def87c232a51aadd900b5d687"
    pin="01c62a8f2c4ef29354641733c11bea5a4072a805"
    source="02aa6a94177b3236e425bbe93c53f13dca8a5221"
    fixture=b"CROSS-REVIEW COMPLETE ARCHIVE FIXTURE"
    digest=hashlib.sha256(fixture).hexdigest()
    intent={**auth.FIXED_FIELDS,"reusable_pin_sha":pin,"authentic_event":"schedule",
            "actor_login":"fixture-reviewer","head_sha":main,"run_id":202,
            "run_attempt":1,"run_invocation_uri":auth.run_uri(202,1),
            "extension_name":"pg_textsearch","extension_source_sha":source,
            "upstream_tarball_sha256":digest,"issue_comment_id":None,"publishing_allowed":False}
    env={"GITHUB_EVENT_NAME":"schedule","GITHUB_REPOSITORY":auth.REPOSITORY,
         "GITHUB_REF":auth.REF,"GITHUB_WORKFLOW_REF":f"{auth.REPOSITORY}/{auth.CALLER}@{auth.REF}",
         "GITHUB_RUN_ATTEMPT":"1","GITHUB_SHA":main,"GITHUB_WORKFLOW_SHA":main,
         "GITHUB_RUN_ID":"202","GITHUB_ACTOR":"fixture-reviewer","GITHUB_EVENT_PATH":"/fixture/event.json",
         "M1_JOB_WORKFLOW_SHA":pin,"M1_JOB_WORKFLOW_REPOSITORY":auth.REPOSITORY,
         "M1_SIGNER_URI":auth.signer_uri(pin),"M1_BUILD_CONFIG_URI":auth.CONFIG_URI,
         "M1_AUTH_ARTIFACT":auth.ARTIFACT_NAME,"M1_MAJOR":"17",
         **{name:str(intent[key]) for name,key in auth.RUNTIME_INPUTS.items()}}
    original_read_caller_pin=auth.read_caller_pin
    class Caller:
        def __init__(self,caller_text):self.caller_text=caller_text
        def __truediv__(self,name):
            assert name==auth.CALLER
            return self
        def read_text(self,encoding):
            assert encoding=="utf-8"
            return self.caller_text
    def git_fixture(source_head):
        def git(root,*args):
            if args==("rev-parse","HEAD"):return main
            if args[:6]==("log","--first-parent","-1","--format=%H","HEAD","--"):
                assert args[6]=="extensions/pg_textsearch";return source_head
            assert args==("cat-file","blob","HEAD:extensions/pg_textsearch/extension.json")
            return raw["manifest"].decode()
        return git
    checks=[]
    def exercise(label,responses,fn,expected_requests,delays,expected=None,uri=url):
        items=list(responses);calls=[];objects=[];backoff=[]
        def opener(req,timeout):
            assert req.full_url==uri and timeout==60
            assert all(k.lower()!="authorization" for k,v in req.header_items())
            # A response path cannot leak its modified Request object into
            # the next call. Each complete rehash starts a fresh Request.
            assert all(req is not x for x in objects)
            calls.append(req.full_url);objects.append(req)
            assert items,"unexpected extra URL request"
            entry=items.pop(0)
            if isinstance(entry,Exception):raise entry
            return entry(req) if callable(entry) else io.BytesIO(entry)
        old_open=upstream.urlopen;old_time=auth.time
        upstream.urlopen=opener;auth.time=types.SimpleNamespace(sleep=lambda s:backoff.append(s))
        try:
            try:result=fn()
            except Exception as exc:
                got=exc.code if isinstance(exc,auth.Denied) else type(exc).__name__
                assert expected==got,(label,got,expected)
                result={"raised":got}
            else:assert expected is None,(label,"unexpected accepted")
        finally:upstream.urlopen=old_open;auth.time=old_time
        assert len(calls)==expected_requests and len(items)==0 and backoff==[2]*delays,(label,calls,backoff,items)
        checks.append({"case":label,"fixtureRequests":expected_requests,"retryDelays":delays,
                       "result":result if isinstance(result,dict) else "PASS"})
        return result
    timeout=lambda:URLError(TimeoutError("timed out"))
    def cli(expected_code,env_changes=None,intent_changes=None,source_head=source,caller_text=None,event_payload=None):
        """Execute existing actual CLI entry and guards, intercept only local
        fixture I/O. No env of this test runner is read or modified."""
        e={**env,**(env_changes or {})};it={**intent,**(intent_changes or {})};outputs=[]
        def read_json(path,code):
            if str(path)=="/fixture/event.json":return event_payload if event_payload is not None else {"schedule":auth.CRON}
            assert str(path)=="/fixture/authorization.json"
            return it
        caller=Caller(caller_text if caller_text is not None else raw["caller"].decode())
        saved={k:getattr(auth,k) for k in ("os","git","read_json","read_caller_pin","outputs")}
        auth.os=types.SimpleNamespace(environ=e);auth.git=git_fixture(source_head);auth.read_json=read_json
        auth.read_caller_pin=lambda root:original_read_caller_pin(caller)
        auth.outputs=lambda _env,fields:outputs.append(dict(fields))
        err=io.StringIO();out=io.StringIO()
        try:
            with mock_patch.object(sys,"argv",["central-signing-auth.py","--verify-intent","--root","/fixture",
                     "--intent","/fixture/authorization.json","--postgresql-major","17"]),contextlib.redirect_stderr(err),contextlib.redirect_stdout(out):
                ret=auth.main()
        finally:
            for k,v in saved.items():setattr(auth,k,v)
        if expected_code:
            assert ret==1 and not outputs and not out.getvalue()
            assert json.loads(err.getvalue())["error_code"]==expected_code
        else:
            assert ret==0 and not err.getvalue() and outputs==[{"upstream_host":"github.com","upstream_repository":repo,"upstream_commit":commit}]
        return {"exit":ret,"errorCode":expected_code,"outputRecords":len(outputs)}
    # These follow a successful first retry decision. A non-timeout second
    # exception must not cause a third try or appear as timeout success.
    for status in (403,404,429,503):
        exercise(f"timeout then HTTP {status} with timeout-like text",
                 [timeout(),HTTPError(url,status,"timed out",{},None)],
                 lambda s=status:cli(s),2,1)
    exercise("timeout then TLS certificate error",[timeout(),URLError(ssl.SSLCertVerificationError("fixture"))],
             lambda:cli(auth.INVALID_INTENT),2,1)
    exercise("timeout then incomplete response exception (no third request)",[timeout(),http.client.IncompleteRead(b"fixture")],
             lambda:auth.upstream_digest(repo,commit),2,1,"IncompleteRead")
    exercise("text-only URL error is not a typed timeout",[URLError("timed out")],
             lambda:auth.upstream_digest(repo,commit),1,0,"URLError")
    exercise("connection reset is not a typed timeout",[URLError(ConnectionResetError("fixture"))],
             lambda:auth.upstream_digest(repo,commit),1,0,"URLError")
    exercise("two actual CLI timeouts suppress all binding outputs",[timeout(),TimeoutError("timed out")],
             lambda:cli(auth.UPSTREAM_TIMEOUT),2,1)
    exercise("timeout then short EOF SHA mismatch suppresses all binding outputs",[timeout(),fixture[:3]],
             lambda:cli(auth.BAD_SHA),2,1)
    def mutate_request(req):
        # In-memory only: mutate a discarded request to a different synthetic
        # hostname/commit before it times out. No actual redirect or GET.
        req.full_url="https://fixture.invalid/other-commit"
        raise timeout()
    exercise("discarded request URL mutation cannot change retry request",[mutate_request,fixture],
             lambda:cli(None),2,1)
    gitlab="dalibo/postgresql_anonymizer";gsha="af44448668924dbe4c9b952ef7cc4ccf8b7091b3"
    guri=upstream.archive_url("gitlab.com",gitlab,gsha)
    assert exercise("GitLab timeout retries same full commit URI",[timeout(),fixture],
                    lambda:auth.upstream_digest(gitlab,gsha,host="gitlab.com"),2,1,uri=guri)==digest
    exercise("malformed upstream commit denied without request",[],
             lambda:auth.upstream_digest(repo,commit+"/other"),0,0,auth.BAD_TARGET)
    exercise("unsupported upstream host denied without request",[],
             lambda:auth.upstream_digest(repo,commit,host="https://fixture.invalid"),0,0,auth.BAD_TARGET)
    exercise("different actual extension source commit denied before request",[],
             lambda:cli(auth.BAD_SHA,source_head="e"*40),0,0)
    exercise("different protected caller reusable pin denied before request",[],
             lambda:cli(auth.BAD_SHA,caller_text=raw["caller"].decode().replace(pin,"f"*40)),0,0)
    for label,changes,error in (
        ("actual signer pin substituted",{"M1_JOB_WORKFLOW_SHA":"f"*40},auth.BAD_SHA),
        ("actual signer URI substituted",{"M1_SIGNER_URI":auth.signer_uri("f"*40)},auth.INVALID_INTENT),
        ("caller workflow URI substituted",{"M1_BUILD_CONFIG_URI":"https://fixture.invalid/other"},auth.INVALID_INTENT),
        ("current intent artifact name substituted",{"M1_AUTH_ARTIFACT":"fixture-other"},auth.INVALID_INTENT),
        ("caller Run input substituted",{"M1_CALLER_RUN_ID":"303"},"AUTH_RUN_ID_MISMATCH"),
        ("caller attempt input substituted",{"M1_CALLER_RUN_ATTEMPT":"2"},"AUTH_RUN_ATTEMPT_MISMATCH"),
        ("unapproved dispatch event",{"GITHUB_EVENT_NAME":"workflow_dispatch"},"AUTH_EVENT_NOT_ALLOWED"),
        ("actual Run attempt2",{"GITHUB_RUN_ATTEMPT":"2"},"AUTH_RUN_ATTEMPT_MISMATCH"),
    ):
        exercise(label,[],lambda e=error,c=changes:cli(e,env_changes=c),0,0)
    exercise("publishing intent altered at actual CLI",[],
             lambda:cli("AUTH_PUBLISHING_FORBIDDEN",intent_changes={"publishing_allowed":True}),0,0)
    exercise("actual upstream intent SHA input substituted",[],
             lambda:cli(auth.BAD_SHA,env_changes={"M1_UPSTREAM_TARBALL_SHA256":"f"*64}),0,0)
    # Existing issue_comment route is not broadened by a transport retry.
    # These are explicitly synthetic payloads, not a real owner's action.
    comment_env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_ACTOR":auth.OWNER,
                 "GITHUB_ACTOR_ID":str(auth.OWNER_ID),"M1_CALLER_EVENT":"issue_comment"}
    comment_intent={"authentic_event":"issue_comment","actor_login":auth.OWNER,"issue_comment_id":77}
    comment_event={"action":"created","repository":{"full_name":auth.REPOSITORY},"issue":{"number":311},
        "comment":{"id":77,"author_association":"MEMBER","body":"/pgextwin sign-main pg_textsearch",
                   "user":{"login":auth.OWNER,"id":auth.OWNER_ID,"type":"User"}}}
    def comment_cli(error,changes=None,change_payload=None,change_intent=None):
        event=json.loads(json.dumps(comment_event))
        if change_payload:change_payload(event)
        return cli(error,{**comment_env,**(changes or {})},{**comment_intent,**(change_intent or {})},event_payload=event)
    exercise("existing exact owner comment fixture retains bounded timeout retry",[timeout(),fixture],
             lambda:comment_cli(None),2,1)
    exercise("wrong owner numeric identity denied",[],
             lambda:comment_cli("AUTH_ACTOR_NOT_OWNER",changes={"GITHUB_ACTOR_ID":"999"}),0,0)
    exercise("wrong owner payload identity denied",[],
             lambda:comment_cli("AUTH_ACTOR_NOT_OWNER",change_payload=lambda x:x["comment"]["user"].update(id=999)),0,0)
    exercise("other issue denied before source request",[],
             lambda:comment_cli("AUTH_ISSUE_NOT_CENTRAL_311",change_payload=lambda x:x["issue"].update(number=312)),0,0)
    exercise("other extension command cannot borrow approved intent",[],
             lambda:comment_cli(auth.BAD_TARGET,change_payload=lambda x:x["comment"].update(body="/pgextwin sign-main pg_bigm")),0,0)
    exercise("other comment ID cannot borrow approved intent",[],
             lambda:comment_cli("AUTH_EVENT_PAYLOAD_MISMATCH",change_intent={"issue_comment_id":78}),0,0)
    # Shared upstream_digest also serves emit-intent. Existing cache remains
    # one complete digest per source commit, not one retry per PG variant.
    class MemoryDirectory:
        def __init__(self,path="fixture"):self.path=path
        def __truediv__(self,p):return MemoryDirectory(self.path+"/"+str(p))
        def mkdir(self,parents=False):assert parents
    def emit(expected_error=None):
        writes=[]
        saved={k:getattr(auth,k) for k in ("git","read_json","read_caller_pin","declared_extensions","extension_dir","matrix_rows","write_json")}
        auth.git=git_fixture(source)
        auth.read_json=lambda path,code:{"schedule":auth.CRON} if str(path)=="/fixture/event.json" else manifest
        auth.read_caller_pin=lambda root:original_read_caller_pin(Caller(raw["caller"].decode()))
        auth.declared_extensions=lambda root:["pg_textsearch"]
        auth.extension_dir=lambda root,name:MemoryDirectory("fixture/extensions/"+name)
        auth.matrix_rows=lambda root,manifest_path:[{"major":p,"upstreamCommit":commit} for p in (17,18,19)]
        auth.write_json=lambda path,value:writes.append((path.path,dict(value)))
        try:
            if expected_error:
                try:auth.emit_intents(None,MemoryDirectory(),env)
                except auth.Denied as exc:assert exc.code==expected_error and not writes
                else:raise AssertionError("failed intent emission accepted")
                return {"errorCode":expected_error,"fixtureIntentWrites":0}
            emit_result=auth.emit_intents(None,MemoryDirectory(),env)
            matrix=json.loads(emit_result["matrix"])["include"]
            assert len(matrix)==len(writes)==3
            assert all(x["upstream_tarball_sha256"]==digest for x in matrix)
            assert all(x["upstream_tarball_sha256"]==digest and x["publishing_allowed"] is False and x["run_attempt"]==1 for _,x in writes)
            return {"fixtureIntentWrites":len(writes),"variantInputs":len(matrix),"allNonpublishing":True}
        finally:
            for k,v in saved.items():setattr(auth,k,v)
    exercise("emit-intents same commit three majors uses one retry total",[timeout(),fixture],emit,2,1)
    exercise("emit-intents timeout exhaustion writes no intent",[timeout(),timeout()],
             lambda:emit(auth.UPSTREAM_TIMEOUT),2,1)
    assert len(checks)==34
    return {"schema":"pgextwin.signing-timeout-cross-review/v1","parentPatchBlob":PARENT_PATCH_BLOB,
            "parentTestBlob":PARENT_TEST_BLOB,"parentCasesPassed":prior["testsPassed"],"additionalCasesPassed":len(checks),
            "cases":checks,"implementationDefectReproduced":False,"proposedPatchUnchanged":True,
            "actualNetworkRequests":0,"actualAuthorizations":0,"actualSignatures":0,"dispatches":0,"fixtureOnly":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("auth","upstream","contents","package","manifest","caller","patch","parent-test"):
        p.add_argument("--"+name,required=True,type=pathlib.Path)
    q=p.parse_args()
    raw={name:getattr(q,name).read_bytes() for name in ("auth","upstream","contents","package","manifest","caller")}
    print(json.dumps(run(raw,q.patch.read_bytes(),q.parent_test.read_bytes()),indent=2,sort_keys=True))
if __name__=="__main__":main()
