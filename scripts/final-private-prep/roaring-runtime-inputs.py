#!/usr/bin/env python3
"""Read only the exact new seq24-28 BUILD artifact for each bounded witness.
No source GET, old ZIP substitution, approval synthesis, or formal admission.
"""
import argparse,importlib.util,io,json,os,pathlib,re,subprocess,zipfile
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def mod(n):
    path=BASE/(n+".py");s=importlib.util.spec_from_file_location(n,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=mod("bridge-first-inputs");q=mod("seq1-same-run-intake")
need=b.need;local=b.local;sha=b.sha;pair=b.pair;fact=b.fact;parse=b.parse
REPO="pgextwin/private-prep";REF="refs/heads/candidate/final-296-v1"
BUILD_HEAD="078457158cbfb89ba5840632d6ee1dba8caf6d4d"
PAIRS={16:(51840268739,17869554212),15:(51840450218,17869403363),17:(51840623925,17870405834),18:(51840795676,17869901334),19:(51840979332,17869384217)}
SLOTS=tuple("roaringbitmap|"+str(n) for n in PAIRS)
LOCK="a4c0a0e9286458ffd9342951d711054285c62bebec205bed7135f309b4db6151"
def packet(d):return b.canon(d)+b"\n"
def lock(root):
    raw=local(root/"metadata/final-private-prep/roaring-runtime-fixed-inputs.json");need(sha(raw)==LOCK,"EXACT_REVIEWED_ROARING_RUNTIME_LOCK");return parse(raw)
def contract(root,slot):
    need(slot in SLOTS,"EXACT_FIVE_ROARING_RUNTIME_SLOTS");major=int(slot.split("|")[1]);l=lock(root);s=l["sdk"][str(major)]
    v=s["pgVersion"];need(s["sdk"]["sha256"]==b.PROVIDER_SDK_PINS[major][1],"EXACT_ROARING_SAME_MAJOR_SDK")
    return {"slot":slot,"major":major,"pgVersion":v,"serverVersionNum":s["serverVersionNum"],"regressPath":s["regressPath"],"sdk":s["sdk"],"scope":"witness-final-roaringbitmap-pg"+v.replace(".","-")+"-bounded-v1","intake":"SAME_RUN_PINNED_ROARING"+str(major)+"_ARTIFACT_RUNTIME","buildScope":"build-final-roaringbitmap-pg"+v.replace(".","-")+"-private-compare-v1","ids":PAIRS[major],"sourceCommit":l["upstream"]["commit"]}
def fixtures(root):
    l=lock(root);d=root/"scripts/final-private-prep/roaring-runtime"
    for n,x in l["suite"]["members"].items():
        raw=local(d/"fixtures"/n)
        need(fact(raw)=={"bytes":x["bytes"],"sha256":x["sha256"]} and q.blob(raw)==x["gitBlob"],"EXACT_MOUNTED_ROARING_SUITE_FILE")
    need(sha(local(d/"roaring-owned-module-witness.py"))==l["reviewedLoadedHookSha256"] and sha(local(d/"attest.ps1"))==l["reviewedAttestSha256"] and q.blob(local(d/"runner-v2.py"))==l["runnerLocaleFixPostimage"],"EXACT_EXISTING_REVIEWED_ROARING_WITNESS_HOOK")
    return d/"fixtures"
def output_reference(root,slot,outer,locator,fr,ar,true_rehash):
    c=contract(root,slot);run,art=c["ids"]
    need(locator["repository"]==REPO and locator["ref"]==REF and locator["slot"]==slot and locator["head"]==BUILD_HEAD and type(locator["run"]) is int and locator["run"]==run and type(locator["artifactId"]) is int and locator["artifactId"]==art and locator["attempt"]==1 and locator["status"]=="completed" and locator["conclusion"]=="success" and pair(outer)==[locator["outerBytes"],locator["outerSha256"]] and 0<len(outer)<=16*1024*1024,"EXACT_ROARING_NEW_BUILD_LOCATOR")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        need(len(z.infolist())==2 and set(z.namelist())=={"unsigned-inner.zip","readback.json"} and all(not i.is_dir() and not i.flag_bits&1 for i in z.infolist()) and sum(i.file_size for i in z.infolist())<=16*1024*1024 and z.testzip() is None,"EXACT_NEW_ROARING_BUILD_OUTER")
        inner=z.read("unsigned-inner.zip");rb=z.read("readback.json")
    d=parse(rb);f=parse(fr);a=parse(ar);s=d["stage"];pre=s["preflight"];res=d["result"]
    need(sha(rb)==locator["readbackSha256"] and d["repo"]==REPO and d["ref"]==REF and d["commit"]==BUILD_HEAD and d["run"]==str(run) and d["attempt"]==1 and d["slot"]==slot and d["schema"]=="pgextwin.final-private-build-readback/v1" and d["mode"]=="BUILD_COMPARE" and d["formalBindingCount"]==0 and res["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and res["runtimeExecuted"] is False and res["buildExit"]==0 and res["cleanupSafe"] is True and res["normalServerStopOrNotStarted"] is True and all(d[k] is True for k in ("workspaceRemoved","driverWorkspaceRemoved","taskRemoved","egressRulesRemoved")),"ACTUAL_ROARING_NEW_BUILD_SUCCEEDED")
    need(d["scope"]==f["scope"]==a["scope"]==c["buildScope"] and f["slot_key"]==a["slot_key"]==slot and f["mode"]==a["mode"]=="BUILD_COMPARE" and f["workflow"]["head"]==f["candidate_source_head"]==a["workflow_head"]==BUILD_HEAD and f["workflow"]["ref"]==a["workflow_ref"]==REF and f["workflow"]["repository"]==REPO and f["extension_upstream_commit"]==c["sourceCommit"] and f["sdk"]["sha256"]==s["sdkSha256"]==c["sdk"]["sha256"] and s["candidateInputManifestSha256"]==a["candidate_input_manifest_sha256"]==sha(fr) and s["effectiveRecipeSha256"]==f["effective_recipe_sha256"] and a["schema"]=="pgextwin.final-candidate-private-approval/v1" and a["approved"] is True and a["attempt"]==1 and a["no_formal_actions"] is True and pre["issuedEpoch"]==a["recorded_epoch"] and pre["approvalRecordSha256"]==sha(ar)==true_rehash,"ACTUAL_ROARING_PRODUCER_TRUE_APPROVAL")
    need(s["packageSha256"]==sha(inner) and s["packageBytes"]==len(inner),"ACTUAL_ROARING_NEW_INNER")
    cmp,gen=b.generation_comparator(root);comp=b.compare_roaring(root,slot,inner);installed=cmp.inspect_bytes(inner)["install_members"];obs=d["actualRoaringBuildObservation"];src=d["sameRunInputs"]["actualSourceCheckoutReceipt"];planned=b.planned_reference(root,slot)
    need(comp==d["generationBuildComparison"] and len(installed)==comp["candidate_install_member_count"]==12 and comp["missing_install_members"]==comp["added_install_members"]==comp["additional_unmodeled_runtime_paths"]==[] and s["installedMemberRosterSha256"]==comp["candidate_install_roster_sha256"],"ACTUAL_NEW_ROARING_INSTALL_ROSTER")
    dll="lib/roaringbitmap.dll";need(obs["status"]=="ACTUAL_SELECTED_ROARING_BUILD_OBSERVATION_NOT_RUNTIME" and obs["actualDll"]=={"path":dll,"bytes":installed[dll][0],"sha256":installed[dll][1]} and obs["candidateAdapter"]==planned["candidateAdapter"] and obs["candidatePatch"]==planned["candidatePatch"] and obs["requiredExportCount"]==272 and obs["runtimeExecuted"] is False and obs["samePackageLoadedModuleWitness"] is False and src["actualGitCheckoutVerified"] is True and src["actualCommit"]==c["sourceCommit"] and src["plannedSourceReferenceSha256"]==f["planned_source_descriptor_sha256"],"ACTUAL_NEW_ROARING_SELECTED_BUILD_AND_DLL")
    return {"schema":"pgextwin.roaring.actual-private-build-output/v1","status":"ACTUAL_NEW_BUILD_OUTPUT_NOT_RUNTIME_CERTIFIED","slot_key":slot,"producer_repository":REPO,"producer_head":BUILD_HEAD,"producer_run":run,"producer_attempt":1,"producer_artifact_id":art,"producer_outer_bytes":len(outer),"producer_outer_sha256":sha(outer),"actual_inner_bytes":len(inner),"actual_inner_sha256":sha(inner),"actual_install_member_count":12,"actual_install_roster_sha256":comp["candidate_install_roster_sha256"],"actual_producer_readback_sha256":sha(rb),"producer_frame_sha256":sha(fr),"true_producer_approval_rehash":true_rehash,"producer_effective_recipe_sha256":s["effectiveRecipeSha256"],"actual_dll":obs["actualDll"],"prior_source_checkout_receipt":src,"prior_source_checkout_receipt_sha256":sha(packet(src)),"notice_input_roster_sha256":f["actual_notice_input_roster_sha256"],"privately_preserved":True,"producer_normal_cleanup":True,"formalBindingCount":0,"actualRuntimeCertified":False}
def verify_descriptor(root,slot,d,fr,ar):
    c=contract(root,slot);f=parse(fr);a=parse(ar)
    need(d["schema"]=="pgextwin.roaring.actual-private-build-output/v1" and d["status"]=="ACTUAL_NEW_BUILD_OUTPUT_NOT_RUNTIME_CERTIFIED" and d["slot_key"]==slot and d["producer_repository"]==REPO and d["producer_head"]==BUILD_HEAD and (d["producer_run"],d["producer_artifact_id"])==c["ids"] and d["producer_attempt"]==1 and d["actual_install_member_count"]==12 and d["producer_frame_sha256"]==sha(fr) and d["true_producer_approval_rehash"]==sha(ar) and d["producer_effective_recipe_sha256"]==f["effective_recipe_sha256"] and d["prior_source_checkout_receipt_sha256"]==sha(packet(d["prior_source_checkout_receipt"])) and d["notice_input_roster_sha256"]==f["actual_notice_input_roster_sha256"] and d["privately_preserved"] is True and d["producer_normal_cleanup"] is True and d["formalBindingCount"]==0 and d["actualRuntimeCertified"] is False and f["slot_key"]==a["slot_key"]==slot and f["mode"]==a["mode"]=="BUILD_COMPARE" and f["scope"]==a["scope"]==c["buildScope"] and f["candidate_source_head"]==a["workflow_head"]==f["workflow"]["head"]==BUILD_HEAD and f["workflow"]["repository"]==REPO and a["candidate_input_manifest_sha256"]==sha(fr) and a["approved"] is True and a["no_formal_actions"] is True,"EXACT_ROARING_PRODUCER_DESCRIPTOR_AND_RECEIPTS")
    need(all(type(d[k]) is str and re.fullmatch("[a-f0-9]{64}",d[k]) for k in ("producer_outer_sha256","actual_inner_sha256","actual_install_roster_sha256","actual_producer_readback_sha256","producer_effective_recipe_sha256")) and all(type(d[k]) is int and d[k]>0 for k in ("producer_outer_bytes","actual_inner_bytes")),"EXACT_ROARING_DESCRIPTOR_DIGESTS")
    return d
def grant(d):
    return {"slot_key":d["slot_key"],"repository":REPO,"run":d["producer_run"],"artifact_id":d["producer_artifact_id"],"head":d["producer_head"],"outer_bytes":d["producer_outer_bytes"],"outer_sha256":d["producer_outer_sha256"],"descriptor_sha256":sha(packet(d))}
def approved(root,slot,a,d):
    c=contract(root,slot)
    return (a.get("slot_key")==slot and a.get("mode")=="BOUNDED_RUNTIME_WITNESS" and a.get("scope")==c["scope"] and a.get("source_intake_mode")==c["intake"] and a.get("allow_pinned_source_get") is False and a.get("source_git_url") is None and a.get("source_commit") is None and a.get("allow_pinned_winflex_get") is False and a.get("winflex_url") is None and a.get("allow_pinned_curl_get") in (None,False) and a.get("allow_pinned_get") is True and a.get("sdk_url")==c["sdk"]["url"] and a.get("sdk_sha256")==c["sdk"]["sha256"] and a.get("allow_pinned_roaring_artifact_get") is True and a.get("roaring_artifact_grant")==grant(d) and a.get("no_other_external_get_or_public_output") is True and a.get("no_formal_actions") is True and a.get("private_diagnostic_output_only") is True)
def acquire(root,slot,work,d,fr,ar,approval,token):
    need(approved(root,slot,approval,d) and os.environ.get("GITHUB_REPOSITORY")==REPO and os.environ.get("GITHUB_REF")==REF and os.environ.get("GITHUB_RUN_ATTEMPT")=="1","EXACT_ROARING_RUNTIME_ARTIFACT_APPROVAL")
    verify_descriptor(root,slot,d,fr,ar);need(type(token) is str and bool(token.strip()),"ROARING_ARTIFACT_READ_TOKEN_REQUIRED")
    run,art=contract(root,slot)["ids"];ghdir=work/"private-roaring-artifact-gh";ghdir.mkdir(exist_ok=False)
    e={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","CREDENTIAL","GH_","GITHUB_","ACTIONS_"))}
    e.update({"GH_TOKEN":token,"GH_HOST":"github.com","GH_CONFIG_DIR":str(ghdir),"GH_PROMPT_DISABLED":"1","GH_NO_UPDATE_NOTIFIER":"1","GH_NO_EXTENSION_UPDATE_NOTIFIER":"1"})
    def get(path):
        r=subprocess.run(["gh","api","--hostname","github.com","--method","GET",path],capture_output=True,env=e,timeout=120);need(r.returncode==0,"PINNED_ROARING_ARTIFACT_GET_FAILED");return r.stdout
    path=f"/repos/pgextwin/private-prep/actions/artifacts/{art}";meta=parse(get(path));actual=meta["workflow_run"]
    need(meta["id"]==art and meta["expired"] is False and actual["id"]==run and actual["head_sha"]==BUILD_HEAD and meta["name"]==f"single-slot-final-{run}-a1" and meta["size_in_bytes"]==d["producer_outer_bytes"],"EXACT_ROARING_NEW_ARTIFACT_METADATA")
    outer=get(path+"/zip");need(pair(outer)==[d["producer_outer_bytes"],d["producer_outer_sha256"]],"EXACT_ROARING_NEW_ARTIFACT_BYTES")
    loc={"repository":REPO,"ref":REF,"slot":slot,"head":BUILD_HEAD,"run":run,"artifactId":art,"attempt":1,"status":"completed","conclusion":"success","outerBytes":len(outer),"outerSha256":sha(outer),"readbackSha256":d["actual_producer_readback_sha256"]}
    need(output_reference(root,slot,outer,loc,fr,ar,d["true_producer_approval_rehash"])==d,"ACTUAL_NEW_ROARING_ARTIFACT_REJOIN")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:inner=z.read("unsigned-inner.zip")
    return inner,{"status":"ACTUAL_PINNED_ROARING_NEW_PACKAGE_BYTES","producerArtifactId":art,"producerRun":run,"actualOuterSha256":sha(outer),"actualInnerSha256":sha(inner),"descriptorSha256":sha(packet(d)),"outerInMemoryOnly":True,"formalBindingCount":0}
def install(root,pg,slot,inner,d):
    cmp,_=b.generation_comparator(root);actual=cmp.inspect_bytes(inner)["install_members"]
    need(pair(inner)==[d["actual_inner_bytes"],d["actual_inner_sha256"]] and cmp.canonical(actual)==d["actual_install_roster_sha256"] and len(actual)==12,"ACTUAL_NEW_ROARING_INSTALL_BYTES")
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        for n,x in actual.items():
            dst=pg/n;need(dst.resolve().is_relative_to(pg.resolve()) and not dst.exists() and not dst.is_symlink(),"FRESH_OWNED_ROARING_INSTALL_MEMBER")
            dst.parent.mkdir(exist_ok=True,parents=True);raw=z.read(n);need(pair(raw)==x,"ACTUAL_ROARING_INSTALL_MEMBER");
            with dst.open("xb") as f:f.write(raw)
    need(b.current_install_map(pg,actual)==actual,"ACTUAL_INSTALLED_ROARING_MEMBERS");return actual
def main():
    a=argparse.ArgumentParser();a.add_argument("op",choices=("output-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    for n in ("outer","locator","frame","approval","out"):a.add_argument("--"+n,type=pathlib.Path,required=True)
    a.add_argument("--true-approval-rehash",required=True);v=a.parse_args();d=output_reference(ROOT,v.slot,local(v.outer),parse(local(v.locator)),local(v.frame),local(v.approval),v.true_approval_rehash)
    with v.out.open("xb") as f:f.write(packet(d))
    print(json.dumps({"status":d["status"],"requiredArtifactGrant":grant(d),"formalBindingCount":0}))
if __name__=="__main__":main()
