#!/usr/bin/env python3
"""Owner-authorized same-Run seq1 acquisition, private dispatch receipt transport only.
Never emits raw inputs, gets a different source/tool, creates an approval, or dispatches.
"""
import base64, hashlib, json, os, pathlib, re, subprocess
SOURCE="https://github.com/aws/pg_tle.git"
COMMIT="6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b"
SOURCE_SHA="186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a"
WIN_URL="https://github.com/lexxmark/winflexbison/releases/download/v2.5.24/win_flex_bison-2.5.24.zip"
WIN_SHA="39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505"
SDK_URL="https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip"
SDK_SHA="a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08"
MODE="SAME_RUN_PINNED_PG_TLE17_SOURCE_AND_WINFLEX"
FIELDS={"private-frame.json","approval.json","receipts/source.json","receipts/notice.json",
        "receipts/isolation.json","receipts/winflex.json","receipts/sdk.json"}
ENVELOPE_LIMIT=48000
def need(ok,code):
    if not ok:raise ValueError(code)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def fact(raw):return {"bytes":len(raw),"sha256":sha(raw)}
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def parse(raw):
    def pairs(p):
        out={}
        for k,v in p:
            need(k not in out,"DUPLICATE_INPUT_FIELD");out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs)
def read_files(envelope):
    need(isinstance(envelope,str) and envelope.isascii() and 0<len(envelope)<=ENVELOPE_LIMIT,"PRIVATE_EVENT_ENVELOPE_SIZE")
    obj=parse(envelope)
    need(type(obj) is dict and set(obj)==FIELDS,"EXACT_PRIVATE_EVENT_RECEIPT_NAMES")
    result={}
    for n,s in obj.items():
        need(isinstance(s,str) and s.isascii(),"PRIVATE_EVENT_ENCODING")
        raw=base64.b64decode(s,validate=True);need(0<len(raw)<=36000 and base64.b64encode(raw).decode()==s,"PRIVATE_EVENT_FILE_BYTES")
        need(type(parse(raw)) is dict,"PRIVATE_EVENT_JSON_OBJECT")
        result[n]=raw
    return result
def extract_event(event_path,root):
    # Do not copy the dispatch payload through environment or command arguments.
    with pathlib.Path(event_path).open("rb") as f:event=parse(f.read(2*1024*1024+1))
    envelope=event["inputs"]["private_input_envelope"]
    files=read_files(envelope)
    root.mkdir(exist_ok=False)
    for n,raw in sorted(files.items()):
        p=root/n;p.parent.mkdir(exist_ok=True,parents=True)
        with p.open("xb") as f:f.write(raw)
    return {"mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT","actual_envelope_sha256":sha(envelope.encode("ascii")),
            "actual_receipt_bytes_by_file":{n:fact(b) for n,b in sorted(files.items())},"rawOriginalsInEnvelope":False}
def approved(a):
    # Explicit new scope only, in addition to existing capsule/auth checks.
    return (a.get("source_intake_mode")==MODE and a.get("allow_pinned_source_get") is True
        and a.get("source_git_url")==SOURCE and a.get("source_commit")==COMMIT
        and a.get("allow_pinned_winflex_get") is True and a.get("winflex_url")==WIN_URL and a.get("winflex_sha256")==WIN_SHA
        and a.get("allow_pinned_get") is True and a.get("sdk_url")==SDK_URL and a.get("sdk_sha256")==SDK_SHA
        and a.get("private_dispatch_inputs_only") is True and a.get("no_other_external_get_or_public_output") is True)
def source_lock(root):
    d=root/"build/extensions/pg_tle/final-ten-input-lock.json"
    lock=parse(d.read_bytes());need(lock["sourceCommit"]==COMMIT and len(lock["sourceFiles"])==104,"PG_TLE_FIXED_SOURCE_LOCK")
    return lock
def source_reference(root,obj):
    lock=source_lock(root)
    need(obj["schema"]=="pgextwin.seq1.retained-source-reference/v1" and obj["sourceCommit"]==COMMIT
         and obj["sourceArchive"]=={"bytes":161369,"sha256":SOURCE_SHA}
         and obj["sourceRoster"]==lock["sourceFiles"] and obj["actualGitCheckoutVerified"] is False,
         "EXACT_RETAINED_SOURCE_REFERENCE")
    return lock
def notice_reference(root,source,notice):
    # Six actual input identities from the retained source and actual candidate
    # bytes; no claim about a not-yet-built final package.
    lock=source_reference(root,source)
    ext=root/"build/extensions/pg_tle";d=parse((ext/"extension.json").read_bytes());obs={}
    for v in d["license"]["files"]:
        p=v["repositoryPath"];b=(ext/p).read_bytes()
        if "upstreamPath" in v:need(fact(b)==lock["sourceFiles"][v["upstreamPath"]],"PRESERVED_SOURCE_NOTICE_BYTES")
        else:need(sha(b)==v["sha256"],"PACKAGING_NOTICE_BYTES")
        obs[p]={"origin":v.get("origin","upstream"),**fact(b)}
    need(len(obs)==6 and notice["members"]==obs and notice["actualFinalZipClosure"] is False,"ACTUAL_NOTICE_INPUT_ROSTER")
    return obs
def prior_host_receipt(obj,key):
    need(obj["schema"]=="pgextwin.static-local-original-receipt/v1" and obj["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and obj["key"]==key
         and obj["platformObserved"]=="Windows" and obj["originalDeleted"] is True and obj["bytesUploaded"] is False
         and obj["formalBindingCount"]==0,"GENUINE_HOST_STATIC_RECEIPT")
    return obj
def observed_isolation(obj):
    need(obj["schema"]=="pgextwin.private-pgport-live/v1" and obj["status"]=="PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL"
         and obj["repo"]=="pgextwin/private-prep" and obj["port"]==15432 and obj["formalBindingCount"]==0
         and all(obj[k] is True for k in ("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe")),
         "POSITIVE_PRIOR_PGPORT_OBSERVATION_REQUIRED")
def git_env():
    e={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","CREDENTIAL","ASKPASS","GIT_CONFIG","GITHUB_","ACTIONS_"))}
    e.update({"GIT_TERMINAL_PROMPT":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":os.devnull,"GIT_LFS_SKIP_SMUDGE":"1"})
    return e
def git(where,*args,timeout=60):
    p=subprocess.run(["git","--no-replace-objects","-c","credential.helper=","-c","http.followRedirects=false",
         "-c","core.autocrlf=false","-c","core.eol=lf","-C",str(where),*args],env=git_env(),capture_output=True,timeout=timeout)
    need(p.returncode==0,"PINNED_GIT_OPERATION_FAILED")
    return p.stdout
def acquire_source(root,work,prior):
    lock=source_reference(root,prior)
    up=work/"upstream";up.mkdir(exist_ok=False)
    git(up,"init","--quiet")
    # The only authorized Git URL and hash. Never use a tag, branch, alternate
    # endpoint, credential, submodule or fallback source.
    git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",SOURCE,COMMIT,timeout=180)
    need(git(up,"cat-file","-t",COMMIT).strip()==b"commit","ACTUAL_UPSTREAM_COMMIT_OBJECT")
    git(up,"checkout","--quiet","--detach",COMMIT)
    need(git(up,"rev-parse","HEAD").strip().decode()==COMMIT,"ACTUAL_PINNED_GIT_HEAD")
    need(git(up,"status","--porcelain","--untracked-files=all")==b"","ACTUAL_CLEAN_SOURCE_CHECKOUT")
    verified={}
    for n,expected in sorted(lock["sourceFiles"].items()):
        p=up/n
        need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(up.resolve()),"ACTUAL_SOURCE_REGULAR_MEMBER")
        raw=p.read_bytes()
        need(fact(raw)==expected and git(up,"cat-file","blob",COMMIT+":"+n)==raw,"ACTUAL_GIT_SOURCE_BYTES")
        verified[n]=fact(raw)
    return up,{"status":"ACTUAL_PINNED_GIT_CHECKOUT_MATCH","gitOrigin":SOURCE,"actualCommit":COMMIT,
               "matchedSourceFiles":len(verified),"sourceRosterSha256":sha(canonical(verified)),
               "retainedSourceArchiveSha256":SOURCE_SHA,"actualGitCheckoutVerified":True,"formalBindingCount":0}
def acquire_winflex(host,work,prior):
    prior_host_receipt(prior,"winflex")
    composer,bridge,mods,specs=host.contract();spec=specs["winflex"]
    need(spec["officialOrigin"]==WIN_URL and spec["sha256"]==WIN_SHA,"FIXED_WINFLEX_ORIGIN")
    p=work/spec["filename"]
    info=host.download(spec,p)
    rec=composer.host_intake(spec,p,bridge,*mods)
    need(rec["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and rec["actual"]==prior["actual"]
         and rec["platformObserved"]==prior["platformObserved"]=="Windows","SAME_RUN_WINFLEX_STATIC_IDENTITY")
    return p,{"download":info,"actualStaticReceipt":rec,"rawFileOwnedByCurrentRun":True}
