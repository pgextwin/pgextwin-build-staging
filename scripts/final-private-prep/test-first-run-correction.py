#!/usr/bin/env python3
"""Regression of the two observed first-Run setup failures; no GET or CI.
Uses exact own reviewed source bytes and memory-only synthetic receipt output.
"""
import argparse,contextlib,io,json,pathlib,sys,types
KEYS=("compose-host-and-bridge-receipts.py","compare-final-dependency-inputs.py",
      "verify-final-local-tar-original.py","verify-winflex-local-original.py",
      "host-original-lock.json","provider-sdk-lock.json")
OLD="scripts/final-private-prep/host-intake-9.py"
def invoke(code,data,flag="true",context_fails=False,collision=False,call_main=True):
    written={};opened=[];downloaded=[];created=[]
    m=types.ModuleType("host_fixture");m.__file__="/fixture/"+OLD
    exec(compile(code,m.__file__,"exec"),m.__dict__)
    class P:
        def __init__(self,n):self.n=n
        @property
        def name(self):return self.n.rsplit("/",1)[-1]
        def __truediv__(self,n):return P(self.n+"/"+n)
        def read_bytes(self):opened.append(self.name);return data[self.name]
        def mkdir(self,exist_ok=False):
            if collision:raise FileExistsError("synthetic existing receipt dir")
            created.append(self.n)
        def write_text(self,t,encoding):written[self.name]=json.loads(t)
    m.BASE=P("/fixture/scripts");m.REVIEWED=P("/fixture/reviewed");m.META=P("/fixture/meta")
    def load(p):
        if p.name=="private-context.py":
            def context(head):
                if context_fails:raise ValueError("PRIVATE_CONTEXT_REJECTED")
                return {"repo":"fixture/private-prep","ref":"refs/heads/candidate/final-296-v1",
                        "head":head,"run":"123456789","temp":P("/fixture/temp")}
            return types.SimpleNamespace(context=context)
        q=types.ModuleType(p.name);exec(compile(data[p.name],p.name,"exec"),q.__dict__);return q
    m.load_module=load
    def download(*args):
        downloaded.append(1);raise AssertionError("no GET permitted in regression")
    m.download=download
    if not call_main:
        try:_,_,_,s=m.contract();return {"status":"OK","keys":len(s)}
        except Exception as e:return {"status":"HOLD","reason":str(e)}
    save=sys.argv;out=io.StringIO()
    try:
        sys.argv=["host","--expected-commit","a"*40,"--allow-pinned-get",flag]
        with contextlib.redirect_stdout(out):rc=m.main()
    finally:sys.argv=save
    return {"exit":rc,"log":out.getvalue(),"written":written,"opened":opened,
            "created":created,"downloads":len(downloaded)}
def run(old,new,data):
    evidence={}
    def check(name,ok):
        assert ok,name;evidence[name]="PASS"
    exact=invoke(new,data,call_main=False);check("exact_reviewed_contract_9_keys",exact=={"status":"OK","keys":9})
    for n in KEYS:
        b=data[n];crlf=b.replace(b"\n",b"\r\n")
        assert crlf!=b
        modified={**data,n:crlf}
        a=invoke(old,modified);r=invoke(new,modified)
        check("prior_silent_precontext_"+n,a["exit"]==2 and a["written"]=={} and "HOST_PRECONTEXT" in a["log"] and a["downloads"]==0)
        hold=r["written"].get("precontext-hold.json",{})
        check("corrected_bounded_precontext_"+n,r["exit"]==2 and r["downloads"]==0 and
              hold.get("phase")=="EXACT_REVIEWED_INPUT_CONTRACT" and hold.get("downloadsStarted")==0 and
              hold.get("staticAdmissions")==0 and hold.get("status")=="HOLD_NOT_RUN")
    r=invoke(new,data,flag="false");h=r["written"]["precontext-hold.json"]
    check("explicit_false_no_get",r["exit"]==2 and r["downloads"]==0 and h["phase"]=="EXPLICIT_PINNED_GET" and r["opened"]==[])
    r=invoke(new,data,context_fails=True)
    check("rejected_private_context_no_write",r["exit"]==2 and r["created"]==[] and r["written"]=={} and r["downloads"]==0)
    r=invoke(new,data,collision=True)
    check("existing_observation_dir_never_overwritten",r["exit"]==2 and r["written"]=={} and r["downloads"]==0)
    return {"checks":evidence,"passed":len(evidence),"actualWindowsRunsPerformed":0,"actualDownloads":0,"actualHostAdmissions":0,"actualFormal":0}

def sdk_failure_run(code,host,data,flag="true"):
    sdk=types.ModuleType("sdk_fixture");sdk.__file__="/fixture/scripts/pgport-sdk-stage.py"
    exec(compile(code,sdk.__file__,"exec"),sdk.__dict__)
    h=types.ModuleType("host_fixture");h.__file__="/fixture/scripts/host-intake-9.py"
    exec(compile(host,h.__file__,"exec"),h.__dict__)
    downloaded=[]
    class P:
        def __init__(self,n):self.name=n
        def __truediv__(self,n):return P(n)
        def read_bytes(self):return data[self.name]
    h.REVIEWED=P("reviewed");h.META=P("meta")
    def load(p):
        q=types.ModuleType(p.name);exec(compile(data[p.name],p.name,"exec"),q.__dict__);return q
    h.load_module=load
    def no_get(*args):
        downloaded.append(1);raise AssertionError("no GET permitted")
    h.download=no_get
    sdk.module=lambda path:h
    old_argv=sys.argv;out=io.StringIO()
    try:
        sys.argv=["sdk-stage","--base","/fixture","--pg-major","16","--allow-pinned-get",flag]
        with contextlib.redirect_stdout(out):rc=sdk.main()
    finally:sys.argv=old_argv
    return rc,json.loads(out.getvalue()),len(downloaded)

def sdk_stage_regression(prior,corrected,host,data):
    results={}
    for n in KEYS:
        raw=data[n];converted={**data,n:raw.replace(b"\n",b"\r\n")}
        old=sdk_failure_run(prior,host,converted);new=sdk_failure_run(corrected,host,converted)
        assert old==(2,{"status":"HOLD_SAME_RUN_SDK_STAGE"},0)
        assert new[0]==2 and new[2]==0 and new[1]["status"]=="HOLD_SAME_RUN_SDK_STAGE"
        assert new[1]["phase"]=="EXACT_HOST_CONTRACT" and new[1]["reason"] in (
            "REVIEWED_COMPOSER_REQUIRED","EXACT_REVIEWED_ROOT_LOCK","EXACT_REVIEWED_HELPER_OR_LOCK")
        results[n]=new[1]["reason"]
    false=sdk_failure_run(corrected,host,data,"false")
    assert false[0]==2 and false[2]==0 and false[1]["phase"]=="EXPLICIT_PINNED_GET"
    results["explicit_false"]="NO_GET"
    return {"passed":len(results),"cases":results,"actualDownloads":0,"actualWindowsRunsPerformed":0}

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--prior-host",type=pathlib.Path,required=True)
    a.add_argument("--source-root",type=pathlib.Path,required=True)
    a.add_argument("--prior-sdk-stage",type=pathlib.Path)
    q=a.parse_args();root=q.source_root
    data={}
    for n in KEYS:
        p=root/("metadata/final-private-prep" if n.endswith(".json") else "scripts/final-private-prep/reviewed")/n
        data[n]=p.read_bytes()
    actual_host=(root/OLD).read_bytes()
    result=run(q.prior_host.read_bytes(),actual_host,data)
    if q.prior_sdk_stage:
        result["sdkStageRegression"]=sdk_stage_regression(q.prior_sdk_stage.read_bytes(),
            (root/"scripts/final-private-prep/pgport-sdk-stage.py").read_bytes(),actual_host,data)
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=="__main__":main()
