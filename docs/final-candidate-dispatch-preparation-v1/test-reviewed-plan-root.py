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
        return {"exit":2,"error":str(e),"reads":reads}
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
    for p in directory.glob("*"+str(artifact_id)+"*.zip"):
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

OLD_BLOB="b9c929b9e535e51f2d10bccafa51b24d6048685c"
ROOT_BLOB="829a4e2331f26d4f00a71cef145713c5495e11e5"
def synthetic_frame(plan,row,mode="BUILD_COMPARE"):
    # Synthetic test worksheet and owner record, never actual authorization.
    h="a"*64;c="a"*40;t=1700000000
    scope=row["planned_scope"] if mode=="BUILD_COMPARE" or row["kind"]=="BRIDGE_WITNESS" else row["planned_runtime_scope"]
    e=row["sdk_expected"];w=plan["sourceExtras"]["winflex"]
    f={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":row["slot_key"],
       "scope":scope,"mode":mode,"candidate_source_head":c,"effective_recipe_sha256":h,
       "extension_upstream_commit":row["candidate_source"]["upstreamCommit"],
       "sdk":{"sha256":e["sha256"],"bytes":e["bytes"],"entry_count":e["entryCount"],
              "actual_intake_receipt_sha256":h,"source":"AUTHORIZED_PRIVATE_LOCAL_ORIGINAL",
              "selected_member_roster_sha256":e["selectedPgfrMemberRosterSha256"],
              "selected_member_count":e["selectedPgfrMemberCount"]},
       "actual_source_archive_or_checkout_receipt_sha256":h,"actual_toolchain_receipt_sha256":h,"actual_notice_input_roster_sha256":h,
       "host":{"windows_x64":True,"private_transport_receipt_sha256":h,"approved_isolation_preflight_sha256":h,
               "host_local_winflex_positive":True,"winflex_host_intake_receipt_sha256":h,
               "winflex_archive_sha256":w["sha256"],"winflex_archive_bytes":w["bytes"],
               "winflex_exe_sha256":w["exeSha256"],"winflex_exe_bytes":w["exeBytes"],"pg_tle_local_intake_wired":True},
       "workflow":{"repository_visibility":"private","repository_id":12345,"repository":"fixture/never-dispatch",
                   "path":plan["workflowContract"]["workflowPath"],"ref":"refs/heads/rehearsal/"+scope,
                   "head":c,"reviewed_workflow_git_blob":c,"reviewed_workflow_raw_sha256":h,
                   "verified_dispatch_input_names":plan["workflowContract"]["requiredInputs"],
                   "one_slot_no_matrix":True,"guards_independently_reviewed":True,"private_output_only":True,"no_formal_finalize_sign_release":True},
       "provider_inputs":[],
       "live_preflight_record":{"branch_head":c,"branch_ref":"refs/heads/rehearsal/"+scope,
          "active_or_queued_runs":0,"branch_prior_runs":0,"secrets":0,"variables":0,"environments":0,
          "draft_not_merged":True,"attempt":1,"guard_expected":True,"observed_epoch":t}}
    fb=js(f)
    a={"schema":"pgextwin.final-candidate-private-approval/v1","scope":scope,"slot_key":row["slot_key"],
       "mode":mode,"workflow_head":c,"workflow_ref":f["workflow"]["ref"],"repository_id":12345,
       "candidate_input_manifest_sha256":sha(fb),"approved":True,"attempt":1,"recorded_epoch":t,
       "local_private_inputs_only":True,"private_diagnostic_output_only":True,
       "no_external_get_or_public_output":True,"no_formal_actions":True}
    return fb,js(a)
def run(old,new,root,actual_dir=None):
    assert blob(old)==OLD_BLOB and blob(root)==ROOT_BLOB
    p=json.loads(root);g={}
    def check(kind,name,ok):
        assert ok,(kind,name);g.setdefault(kind,[]).append(name)
    def call(code,r,plan=None):
        f={"root":r};a=["--plan","root"]
        if plan is not None:
            row=plan["actions"][0];fb,ab=synthetic_frame(plan,row)
            f.update(frame=fb,approval=ab)
            a+=["--slot",row["slot_key"],"--private-frame","frame","--genuine-approval-file","approval"]
        return invoke(code,f,a)
    old0=call(old,root);new0=call(new,root)
    check("positive","exact root inventory unchanged",old0==new0 and new0["exit"]==0 and new0["result"]["uniquePrioritySlots"]==45 and new0["result"]["currentlyHeld"]==45)
    for row in p["actions"]:
        r=invoke(new,{"root":root},["--plan","root","--slot",row["slot_key"]])
        check("unsupplied","no actual frame/approval for "+row["slot_key"],r["exit"]==2 and r["result"]["status"]=="HOLD_NO_DISPATCH_INPUTS")
    old0=call(old,root,p);new0=call(new,root,p)
    check("positive","synthetic exact-root future worksheet unchanged",old0==new0 and new0["exit"]==0 and
          new0["result"]["status"]=="PREPARED_FOR_MUSE_FINAL_LIVE_PREFLIGHT_ONLY_NOT_DISPATCHED" and new0["result"]["actualDispatchPerformed"] is False)
    variants=[]
    x=copy.deepcopy(p);x["actions"][0]["sdk_expected"]["sha256"]="b"*64;variants.append(("different SDK digest",x))
    x=copy.deepcopy(p);x["actions"][0]["candidate_source"]["upstreamCommit"]="b"*40;variants.append(("different source commit",x))
    x=copy.deepcopy(p);x["actions"][0]["planned_scope"]="synthetic-alternate-scope";variants.append(("different slot scope/ref",x))
    x=copy.deepcopy(p);x["actions"][0]["slot_key"],x["otherSlots"][0]["slot_key"]=x["otherSlots"][0]["slot_key"],x["actions"][0]["slot_key"];variants.append(("existing other-slot identity substituted",x))
    x=copy.deepcopy(p);x["workflowContract"]["workflowPath"]=".github/workflows/synthetic-fixture.yml";variants.append(("different reviewed workflow path",x))
    x=copy.deepcopy(p);x["sourceExtras"]["winflex"]["sha256"]="b"*64;variants.append(("different host WinFlex archive pin",x))
    for name,x in variants:
        r=js(x);orig=call(old,r,x);fix=call(new,r,x)
        check("oldFalsePreparation",name,orig["exit"]==0 and orig["result"]["status"]=="PREPARED_FOR_MUSE_FINAL_LIVE_PREFLIGHT_ONLY_NOT_DISPATCHED")
        check("rootDenied",name,root_denied(fix))
    for name,r in (("whitespace",root+b"\n"),("duplicate JSON",b'{"schema":"bad",'+root[1:]),
                   ("same-size changed SDK hash",root.replace(p["actions"][0]["sdk_expected"]["sha256"].encode(),b"b"*64))):
        assert r!=root;check("rootDenied",name,root_denied(call(new,r)))
    return {"status":"OFFLINE_ONLY","counts":{k:len(v) for k,v in g.items()},"cases":g,
            "passed":sum(map(len,g.values())),"syntheticFramesOnly":True,"actualDispatchPerformed":False,"formalBindingCount":0}
def main():
    q=argparse.ArgumentParser()
    for v in ("prior","corrected","root"):q.add_argument("--"+v,type=pathlib.Path,required=True)
    a=q.parse_args();print(json.dumps(run(a.prior.read_bytes(),a.corrected.read_bytes(),a.root.read_bytes()),sort_keys=True,indent=2))
if __name__=="__main__": main()
