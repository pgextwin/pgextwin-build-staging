#!/usr/bin/env python3
"""Offline synthetic response/approval fixtures only; no GitHub calls."""
import copy, hashlib, importlib.util, json, pathlib, tempfile, argparse
BASE=pathlib.Path(__file__).resolve().parent;s=importlib.util.spec_from_file_location("handoff",BASE/"prepare-clean-repo-id-handoff.py");h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError("expected existing identity/authorization refusal")
def fixture(name,num,node):
    return {"id":num,"node_id":node,"full_name":"pgextwin/"+name+"-clean-candidate","name":name+"-clean-candidate","owner":{"login":"pgextwin"},
            "private":True,"visibility":"private","fork":False,"archived":False,"default_branch":"main","created_at":"SYNTHETIC_FIXTURE_ONLY"}
def write(d,c,r):
    d.mkdir(exist_ok=True);(d/"create-response.json").write_bytes(h.packet(c));(d/"readback.json").write_bytes(h.packet(r))
def main():
    p=argparse.ArgumentParser();p.add_argument("--index",type=pathlib.Path,required=True);a=p.parse_args()
    index=h.read_index(a.index);n=1
    for role in h.ROLES:
        payload=h.payload(index,role);assert payload["private"] is True and payload["auto_init"] is False and payload["name"]==role+"-clean-candidate";n+=1
    form={"selectedOption":"A","approvedByOwner":True,"approvedAtJst":"SYNTHETIC_FIXTURE_ONLY","cleanReposApproval":{"createPrivateCandidates":True}}
    ar=h.packet(form);owner=h.owner_create(ar,h.sha(ar));n+=1
    reject(lambda:h.owner_create(ar,"0"*64));n+=1
    for f in ({**form,"selectedOption":"C"},{**form,"approvedByOwner":False},{**form,"cleanReposApproval":{"createPrivateCandidates":False}}):
        b=h.packet(f);reject(lambda:h.owner_create(b,h.sha(b)));n+=1
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td);b=p/"build";c=p/"catalog"
        bu=fixture("build",700000001,"FIXTURE-B");ca=fixture("catalog",700000002,"FIXTURE-C")
        write(b,bu,bu);write(c,ca,ca)
        one=h.assemble(index,owner,{"build":b});assert one["counts"]["actualCleanRepoIds"]==1 and one["repositories"][1]["runtimeAndOwnerPendingFields"]["actualNewRepoId"] is None;n+=1
        both=h.assemble(index,owner,{"build":b,"catalog":c});assert both["counts"]["actualCleanRepoIds"]==2 and both["counts"]["formalBindingCount"]==0
        assert both["actualIdentityHandoff"]["nextRoleBindings"]=={"build":bu["id"],"catalog":ca["id"]}
        assert both["repositories"][0]["runtimeAndOwnerPendingFields"]["actualInitialCleanCommitSha"] is None
        assert index["counts"]["actualCleanRepoIds"]==0 and both["counts"]["ownerFinalConfirmationActual"]==index["counts"]["ownerFinalConfirmationActual"]
        n+=1
        for i in index["excludedExistingRepoIds"].values():
            bad={**bu,"id":i};write(b,bad,bad);reject(lambda:h.assemble(index,owner,{"build":b}));n+=1
        for bad in ({**bu,"id":700000099},{**bu,"visibility":"public"},{**bu,"full_name":"other/build-clean-candidate"},{**bu,"node_id":"FIXTURE-WRONG"}):
            write(b,bu,bad);reject(lambda:h.assemble(index,owner,{"build":b}));n+=1
        write(b,bu,bu);same_id={**ca,"id":bu["id"]};write(c,same_id,same_id)
        reject(lambda:h.assemble(index,owner,{"build":b,"catalog":c}));n+=1
        write(c,ca,ca);(c/"branches.json").write_text("[]");ledger=h.assemble(index,owner,{"build":b,"catalog":c})
        assert ledger["actualIdentityHandoff"]["actualRepositories"]["catalog"]["optionalSettingsAndHistoryReadbackPointers"]["branches"]["sha256"]==h.sha(b"[]")
        assert ledger["actualIdentityHandoff"]["actualRepositories"]["catalog"]["s3ProofCompletedByThisTool"] is False;n+=1
    print(f"{n}/{n} offline exact #841 source, synthetic owner/API identity and private ledger cases; no real IDs, operations or approvals")
if __name__=="__main__":main()
