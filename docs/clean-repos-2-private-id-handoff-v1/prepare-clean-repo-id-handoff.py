#!/usr/bin/env python3
"""Offline S2 repository ID handoff, using actual Muse-supplied response bytes only.
No GitHub API calls, repository operation, approval creation, publication or signing.
"""
import argparse, hashlib, json, pathlib, sys

INDEX_BLOB="ea0817cd1752e02d20327ed52db615bfb9a41be8"
ROLES={"build":"CLEAN-REPO-01-BUILD","catalog":"CLEAN-REPO-02-CATALOG"}

def need(ok, reason):
    if not ok:raise ValueError(reason)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()
def raw(path):
    with path.open("rb") as f:data=f.read(4*1024*1024+1)
    need(0<len(data)<=4*1024*1024,"BOUNDED_LOCAL_RESPONSE")
    return data
def parse(data):
    def pairs(p):
        out={}
        for k,v in p:
            need(k not in out,"DUPLICATE_RESPONSE_FIELD")
            out[k]=v
        return out
    return json.loads(data,object_pairs_hook=pairs)
def packet(obj):return (json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode("utf-8")
def put(path,data):
    with path.open("xb") as f:f.write(data)
    path.chmod(0o600)

def read_index(path):
    b=raw(path);need(blob(b)==INDEX_BLOB,"EXACT_841_REVIEWED_INPUT_BLOB")
    return parse(b)

def role(index,name):
    rows=[r for r in index["repositories"] if r["slotId"]==ROLES[name]]
    need(len(rows)==1,"EXACT_REVIEWED_CLEAN_ROLE");return rows[0]

def payload(index,name):
    row=role(index,name);s=row["repositorySettings"];n=row["naming"]
    # Same private-empty settings as #841 Phase 1; phase 2 stays separate.
    return {"name":n["initialPrivateTemporaryName"].split("/")[1],"private":True,
            "auto_init":False,"description":s["description"],"homepage":s["homepage"],
            "has_issues":s["features"]["has_issues"],"has_wiki":False,"has_projects":False}

def owner_create(raw_form,expected_sha):
    need(sha(raw_form)==expected_sha,"INDEPENDENT_OWNER_RAW_SHA")
    doc=parse(raw_form);f=doc.get("ownerDecisionInputForm",doc)
    need(f["selectedOption"] in ("A","B") and f["approvedByOwner"] is True
         and type(f["approvedAtJst"]) is str and bool(f["approvedAtJst"])
         and f["cleanReposApproval"]["createPrivateCandidates"] is True,
         "EXISTING_844_OWNER_PRIVATE_CREATE_PERMISSION")
    # This only binds the supplied decision's bytes and explicit create scope.
    # S1 technical and actual rollback proof remain external #844 requirements.
    return {"rawSha256":sha(raw_form),"selectedOption":f["selectedOption"],
            "approvedAtJst":f["approvedAtJst"],"createPrivateCandidates":True}

def identity(obj,expected,excluded):
    need(type(obj["id"]) is int and obj["id"]>0 and obj["id"] not in excluded,
         "NEW_NUMERIC_ID_NOT_OLD_OR_STAGING")
    need(type(obj["node_id"]) is str and bool(obj["node_id"]) and
         obj["full_name"]==expected and obj["name"]==expected.split("/")[1] and
         obj["owner"]["login"]=="pgextwin" and obj["private"] is True and
         obj["visibility"]=="private" and obj["fork"] is False and obj["archived"] is False,
         "EXACT_NEW_PRIVATE_REPOSITORY_IDENTITY")
    return {"id":obj["id"],"node_id":obj["node_id"],"full_name":obj["full_name"],
            "owner":obj["owner"]["login"],"visibility":obj["visibility"],
            "default_branch":obj["default_branch"],"created_at":obj["created_at"]}

def admit(index,name,folder):
    row=role(index,name);expected=row["naming"]["initialPrivateTemporaryName"]
    excluded=set(index["excludedExistingRepoIds"].values())
    c=raw(folder/"create-response.json");g=raw(folder/"readback.json")
    first=identity(parse(c),expected,excluded);second=identity(parse(g),expected,excluded)
    need(first==second,"CREATE_RESPONSE_AND_INDEPENDENT_READBACK_IDENTITY")
    # Actual clean-history and settings proof is still required before S3.
    # Identity can be recorded immediately even if those later readings are absent.
    extra={}
    for name0 in ("branches","tags","actions-permissions","topics"):
        p=folder/(name0+".json")
        if p.exists():
            b=raw(p);extra[name0]={"sha256":sha(b),"bytes":len(b)}
    return {**second,"role":name,"createResponse":{"sha256":sha(c),"bytes":len(c)},
            "readback":{"sha256":sha(g),"bytes":len(g)},
            "plannedMainObserved":second["default_branch"]==row["repositorySettings"]["defaultBranch"],
            "optionalSettingsAndHistoryReadbackPointers":extra,
            "cleanInitialCommitSha":None,"s3ProofCompletedByThisTool":False}

def assemble(index,owner,dirs):
    actual={name:admit(index,name,d) for name,d in dirs.items()}
    if len(actual)==2:
        need(actual["build"]["id"]!=actual["catalog"]["id"] and
             actual["build"]["node_id"]!=actual["catalog"]["node_id"],"DISTINCT_CLEAN_REPOSITORY_IDS")
    # Private independent ledger delta; reviewed #841 index remains immutable.
    # Muse reviews these exact paths/values and records them in the actual ledger.
    delta={"counts.actualCleanRepoIds":len(actual),"counts.actualCreated":len(actual),
           "governance.repoCreationExecuted":bool(actual)}
    for name,x in actual.items():
        pos=0 if name=="build" else 1
        prefix=f"repositories[{pos}].runtimeAndOwnerPendingFields."
        delta[prefix+"actualNewRepoId"]=x["id"]
        delta[prefix+"actualNewNodeId"]=x["node_id"]
    joined=parse(packet(index))
    joined["counts"]["actualCleanRepoIds"]=len(actual)
    joined["counts"]["actualCreated"]=len(actual)
    joined["governance"]["repoCreationExecuted"]=bool(actual)
    for name,x in actual.items():
        r=role(joined,name);r["runtimeAndOwnerPendingFields"]["actualNewRepoId"]=x["id"]
        r["runtimeAndOwnerPendingFields"]["actualNewNodeId"]=x["node_id"]
    joined["status"]="PRIVATE_ACTUAL_ID_HANDOFF_ONLY_NOT_FORMAL_READY"
    joined["actualIdentityHandoff"]={"sourceIndexGitBlob":INDEX_BLOB, "ownerPrivateCreateScopeEvidence":owner,
        "actualRepositories":actual,"formalBindingCount":0,"operationsExecutedByTool":False,
        "ownerFinalApprovalCountNotChangedByTool":True,"approvedInitialCommitAndSettingsNotCertified":True,
        "nextRoleBindings":{k:actual[k]["id"] if k in actual else None for k in ROLES},
        "ledgerDelta":delta}
    return joined

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--index",type=pathlib.Path,required=True)
    sub=ap.add_subparsers(dest="op",required=True)
    p=sub.add_parser("payload");p.add_argument("--role",choices=ROLES,required=True);p.add_argument("--out",type=pathlib.Path,required=True)
    p=sub.add_parser("ledger");p.add_argument("--owner-form",type=pathlib.Path,required=True)
    p.add_argument("--independent-owner-sha256",required=True);p.add_argument("--build-originals",type=pathlib.Path)
    p.add_argument("--catalog-originals",type=pathlib.Path);p.add_argument("--out",type=pathlib.Path,required=True)
    a=ap.parse_args()
    try:
        index=read_index(a.index)
        if a.op=="payload":
            put(a.out,packet(payload(index,a.role)));print("PREPARED_PRIVATE_EMPTY_CREATE_PAYLOAD_NO_OPERATION");return 0
        dirs={r:getattr(a,r+"_originals") for r in ROLES if getattr(a,r+"_originals") is not None}
        need(bool(dirs),"ACTUAL_ORIGINALS_REQUIRED")
        owner=owner_create(raw(a.owner_form),a.independent_owner_sha256)
        ledger=assemble(index,owner,dirs)
        put(a.out,packet(ledger))
        print(json.dumps({"actualCleanRepoIds":len(dirs),"total":2,"formalBindingCount":0,"repositoryOperationExecutedByTool":False}))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as e:
        print("HOLD_LOCAL_ID_HANDOFF",type(e).__name__,str(e) if type(e) is ValueError else "",file=sys.stderr)
        return 2
if __name__=="__main__":sys.exit(main())
