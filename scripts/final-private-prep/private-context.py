#!/usr/bin/env python3
"""Guard private candidate worktree; no network. No authorization is created here."""
import argparse, json, os, pathlib, re, subprocess, sys
class Hold(ValueError): pass
def need(ok,code):
    if not ok: raise Hold(code)
def context(head):
    need(re.fullmatch("[0-9a-f]{40}",head or "") is not None,"EXPECTED_COMMIT")
    env=os.environ
    need(os.name=="nt" and env.get("RUNNER_OS")=="Windows","WINDOWS_RUNNER_REQUIRED")
    need(env.get("GITHUB_REPOSITORY")=="pgextwin/private-prep" and
         env.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and env.get("GITHUB_RUN_ATTEMPT")=="1" and
         env.get("GITHUB_REF")=="refs/heads/candidate/final-296-v1" and env.get("GITHUB_SHA")==head,
         "EXACT_PRIVATE_CANDIDATE_REF_ATTEMPT")
    eid=env.get("GITHUB_RUN_ID","")
    need(re.fullmatch("[1-9][0-9]{5,19}",eid) is not None,"RUN_ID_REQUIRED")
    event=pathlib.Path(env["GITHUB_EVENT_PATH"])
    need(event.is_file() and event.stat().st_size<=2*1024*1024,"BOUNDED_EVENT")
    ev=json.loads(event.read_bytes())
    r=ev["repository"]
    need(r["full_name"]=="pgextwin/private-prep" and r["private"] is True and
         type(r["id"]) is int and str(r["id"])==env.get("GITHUB_REPOSITORY_ID"),"PRIVATE_REPOSITORY_REQUIRED")
    wk=pathlib.Path(env["GITHUB_WORKSPACE"]).resolve(strict=True)
    root=pathlib.Path(__file__).resolve().parents[2]
    need(wk==root,"EXACT_WORKTREE")
    got=subprocess.run(["git","--no-replace-objects","rev-parse","HEAD"],cwd=wk,capture_output=True,text=True,timeout=20)
    need(got.returncode==0 and got.stdout.strip()==head,"CHECKED_OUT_HEAD")
    temp=pathlib.Path(env["RUNNER_TEMP"]).resolve(strict=True)
    return {"root":wk,"temp":temp,"run":eid,"repo":r["full_name"],"id":r["id"],"ref":env["GITHUB_REF"],"head":head}
def main():
    a=argparse.ArgumentParser();a.add_argument("--expected-commit",required=True);q=a.parse_args()
    try:
        context(q.expected_commit);print("EXACT_PRIVATE_CANDIDATE_CONTEXT_OK");return 0
    except (ValueError,KeyError,OSError,subprocess.SubprocessError):
        print("HOLD_NOT_RUN: PRIVATE_CONTEXT");return 2
if __name__=="__main__":sys.exit(main())
