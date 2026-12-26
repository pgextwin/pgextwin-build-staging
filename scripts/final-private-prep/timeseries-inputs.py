#!/usr/bin/env python3
"""Fixed seq42–45 planned inputs for Policy A. Local descriptor creation only.
Actual provider bytes are not historical packages; runtime acquisition requires a
separate current slot approval and the exact private workflow context.
"""
import argparse,importlib.util,io,json,os,pathlib,re,subprocess,zipfile
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(name):
    p=BASE/(name+".py");s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=module("bridge-first-inputs");q=module("seq1-same-run-intake")
need=b.need;sha=b.sha;pair=b.pair;local=b.local;fact=b.fact;parse=b.parse
SLOTS=("timeseries|16","timeseries|15","timeseries|17","timeseries|18")
# Exact new producer pairs provided by Muse. No PG19 or old-package fallbacks.
PAIRS={16:((51828331539,17865103136),(51831527929,17865614605)),
       15:((51829857526,17865446994),(51831679227,17865772869)),
       17:((51830025571,17865559094),(51831836441,17866356524)),
       18:((51830167802,17865402497),(51832030131,17866961155))}
LOCK_SHA="3886632eb913fd46badde225725b03425226ec33635e01c53a9d604d507b3bcb"
REPO="pgextwin/private-prep";REF="refs/heads/candidate/final-296-v1"
def packet(d):return b.canon(d)+b"\n"
def inputs_lock(root):
    raw=local(root/"metadata/final-private-prep/timeseries-policy-a-inputs.json")
    need(sha(raw)==LOCK_SHA,"EXACT_RETAINED_POLICY_A_INPUT_LOCK");return parse(raw)
def contract(root,slot):
    need(slot in SLOTS,"FIXED_TIMESERIES_POLICY_A_SLOT");major=int(slot.split("|")[1]);lock=inputs_lock(root);sdk=lock["sdk"][str(major)]
    ver={16:"16.16",15:"15.20",17:"17.12",18:"18.7"}[major];v=ver.replace(".","-")
    need(sdk["sha256"]==b.PROVIDER_SDK_PINS[major][1],"EXACT_TIMESERIES_SAME_MAJOR_SDK")
    return {"slot":slot,"sequence":42+SLOTS.index(slot),"major":major,"version":ver,"scope":f"witness-final-timeseries-pg{v}-dependency-bridge-v1",
            "mode":"BRIDGE_WITNESS","intake":f"SAME_RUN_PINNED_TIMESERIES{major}_SOURCE_AND_CRON_PARTMAN_ARTIFACTS_RUNTIME",
            "source_url":"https://github.com/ChuckHend/pg_timeseries.git","source_commit":lock["source"]["commit"],"sdk_url":b.PROVIDER_SDK_PINS[major][0],"sdk":sdk,
            "providers":["pg_cron|"+str(major),"pg_partman|"+str(major)]}
def planned_reference(root,slot):
    c=contract(root,slot);l=inputs_lock(root);s=l["source"];x=root/"build/extensions/timeseries"
    mr=local(x/"extension.json");lic=local(x/"licenses/LICENSE");readme=local(x/"README.md");m=parse(mr)
    need(pair(mr)==s["manifest"] and pair(lic)==s["license"] and pair(readme)==s["readme"] and m["name"]=="timeseries" and
      m["upstream"]=={k:s[k] for k in ("repository","ref","version","commit")} and m["build"]=={"distribution":"sql-only"} and "adapter" not in m and m["license"]["verifyAgainstUpstream"] is True,"EXACT_SELECTED_TIMESERIES_SQL_RECIPE")
    return {"schema":"pgextwin.timeseries.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED","slot":slot,"sourceGitUrl":c["source_url"],"sourceCommit":c["source_commit"],
      "candidateManifest":fact(mr),"noticeInputRoster":{"licenses/LICENSE":{"origin":"upstream",**fact(lic)},"README.md":{"origin":"packaging",**fact(readme)}},
      "policyAInputLockSha256":LOCK_SHA,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,slot,planned):
    need(planned==planned_reference(root,slot),"EXACT_TIMESERIES_PLANNED_SOURCE_REFERENCE");return planned
def observe_source(root,slot,upstream,planned,git):
    c=contract(root,slot);l=inputs_lock(root);source_reference(root,slot,planned)
    tree,roster=b.verify_git_tree(upstream,c["source_commit"],git,timeseries_readme_pointer=True)
    need(all(roster.get(n)==v for n,v in l["suite"].items()),"EXACT_PRIOR_POLICY_A_SOURCE_FIXTURES")
    need(local(upstream/"LICENSE")==local(root/"build/extensions/timeseries/licenses/LICENSE"),"EXACT_UPSTREAM_TIMESERIES_LICENSE")
    required={"timeseries.control":"timeseries.control","timeseries--0.2.1.sql":"sql/timeseries.sql"}
    required.update({n.removeprefix("share/extension/"):"sql/"+n.removeprefix("share/extension/") for n in l["oldInstall"] if n.removeprefix("share/extension/") not in required})
    need(len(required)==11 and all(v in roster for v in required.values()),"EXACT_TIMESERIES_SOURCE_INSTALL_INPUTS")
    install={f"share/extension/{n}":{"bytes":roster[v]["bytes"],"sha256":roster[v]["sha256"]} for n,v in required.items()}
    return {"status":"ACTUAL_PINNED_GIT_TREE_CHECKOUT_MATCH","actualGitCheckoutVerified":True,"actualCommit":c["source_commit"],"actualTree":tree,"matchedSourceFiles":len(roster),"sourceRosterSha256":sha(b.canon(roster)),
       "plannedSourceReferenceSha256":sha(packet(planned)),"actualInstallSourceMembers":install,"policyAFixtureFacts":l["suite"],"upstreamReadme":fact(local(upstream/"doc/timeseries.md")) if "doc/timeseries.md" in roster else None,"formalBindingCount":0}
def compare_own(root,slot,inner,source):
    c=contract(root,slot);l=inputs_lock(root)
    need(source["actualCommit"]==c["source_commit"] and source["actualGitCheckoutVerified"] is True,"ACTUAL_TIMESERIES_SOURCE_JOIN")
    cmp,_=b.bridge_comparator(root);allfacts=cmp.closed_roster(inner,allow_dirs=True)
    runtime={n:{"bytes":v[0],"sha256":v[1]} for n,v in allfacts.items() if n.startswith(("lib/","bin/","share/","include/"))}
    need(runtime==source["actualInstallSourceMembers"] and set(runtime)==set(l["oldInstall"]),"NEW_TIMESERIES_SQL_ONLY_11_MEMBERS")
    notice={n:{"bytes":v[0],"sha256":v[1]} for n,v in allfacts.items() if n in ("LICENSE","PGEXTWIN-README.md","UPSTREAM-README.md")}
    need(notice["LICENSE"]=={"bytes":l["source"]["license"][0],"sha256":l["source"]["license"][1]} and notice["PGEXTWIN-README.md"]=={"bytes":l["source"]["readme"][0],"sha256":l["source"]["readme"][1]} and
        notice.get("UPSTREAM-README.md")==source.get("upstreamReadme") and set(allfacts)==set(runtime)|set(notice)|{"PACKAGE-INFO.json","PACKAGE-INFO.txt"},"ACTUAL_TIMESERIES_OWN_NOTICE_AND_ROSTER")
    changed=sorted(n for n in runtime if runtime[n]!=l["oldInstall"][n])
    return {"status":"ACTUAL_SQL_ONLY_OWN_PACKAGE_COMPARED_NOT_RUNTIME","actualInnerSha256":sha(inner),"actualInnerBytes":len(inner),"actualInstallMembers":runtime,"actualNoticeMembers":notice,
       "actualInstallRosterSha256":cmp.canon({n:[v["bytes"],v["sha256"]] for n,v in runtime.items()}),"historicalUnchanged":11-len(changed),"historicalChanged":changed,"historicalMissing":[],"historicalAdded":[],"formalBindingCount":0}
def fixed_provider(root,slot,provider):
    c=contract(root,slot);need(provider in c["providers"],"EXACT_SAME_PG_CRON_PARTMAN_PROVIDER");idx=c["providers"].index(provider)
    return c,idx,PAIRS[c["major"]][idx],(10 if idx==0 else 104)
def provider_reference(root,slot,provider,outer,locator,frame_raw,approval_raw,true_sha):
    c,idx,ids,count=fixed_provider(root,slot,provider)
    need(locator["repository"]==REPO and locator["slot"]==provider and locator["ref"]==REF and locator["attempt"]==1 and locator["status"]=="completed" and locator["conclusion"]=="success" and (locator["run"],locator["artifactId"])==ids and
       re.fullmatch("[a-f0-9]{40}",locator["head"]) is not None and pair(outer)==[locator["outerBytes"],locator["outerSha256"]] and 0<len(outer)<=16*1024*1024,"EXACT_TIMESERIES_NEW_PROVIDER_LOCATOR")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        need(len(z.infolist())==2 and {x.filename for x in z.infolist()}=={"unsigned-inner.zip","readback.json"} and all(not x.is_dir() and not x.flag_bits&1 for x in z.infolist()) and sum(x.file_size for x in z.infolist())<=16*1024*1024 and z.testzip() is None,"EXACT_NEW_TIMESERIES_PROVIDER_OUTER")
        inner=z.read("unsigned-inner.zip");rb=z.read("readback.json")
    d=parse(rb);f=parse(frame_raw);a=parse(approval_raw);r=d["result"];stage=d["stage"];pre=stage["preflight"]
    need(sha(rb)==locator["readbackSha256"] and d["repo"]==REPO and d["ref"]==REF and d["commit"]==locator["head"] and d["run"]==str(ids[0]) and d["attempt"]==1 and d["slot"]==provider and
       d["schema"]=="pgextwin.final-private-build-readback/v1" and d["mode"]=="BUILD_COMPARE" and d["formalBindingCount"]==0 and
       r["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and r["runtimeExecuted"] is False and r["buildExit"]==0 and r["normalServerStopOrNotStarted"] is True and r["cleanupSafe"] is True and
       all(d[k] is True for k in ("workspaceRemoved","driverWorkspaceRemoved","taskRemoved","egressRulesRemoved")),"ACTUAL_NEW_TIMESERIES_PROVIDER_SUCCESS")
    pin=b.PINS[provider];old_scope="build-final-"+pin["extension"].replace("_","-")+"-pg"+c["version"].replace(".","-")+"-private-compare-v1"
    need(d["scope"]==f["scope"]==a["scope"]==old_scope and f["slot_key"]==a["slot_key"]==provider and f["mode"]==a["mode"]=="BUILD_COMPARE" and f["workflow"]["head"]==a["workflow_head"]==f["candidate_source_head"]==locator["head"] and f["workflow"]["ref"]==a["workflow_ref"]==REF and f["workflow"]["repository"]==REPO and
       f["extension_upstream_commit"]==pin["source_commit"] and f["sdk"]["sha256"]==stage["sdkSha256"]==c["sdk"]["sha256"] and stage["candidateInputManifestSha256"]==a["candidate_input_manifest_sha256"]==sha(frame_raw) and stage["effectiveRecipeSha256"]==f["effective_recipe_sha256"] and a["schema"]=="pgextwin.final-candidate-private-approval/v1" and a["approved"] is True and a["attempt"]==1 and a["no_formal_actions"] is True and pre["issuedEpoch"]==a["recorded_epoch"] and pre["approvalRecordSha256"]==sha(approval_raw)==true_sha,"ACTUAL_TIMESERIES_PROVIDER_FRAME_TRUE_APPROVAL")
    need(stage["packageSha256"]==sha(inner) and stage["packageBytes"]==len(inner),"ACTUAL_TIMESERIES_PROVIDER_INNER")
    if idx==0:comp=b.compare_cron(root,inner,provider)
    else:
        generated,comp=b.compare_partman(root,provider,inner)
        need(generated==d["generationBuildComparison"],"ACTUAL_PARTMAN_GENERATION_COMPARISON")
    obs=d["sameRunInputs"]["actualSourceCheckoutReceipt"]
    need(comp==d["providerBuildComparison"] and comp["actualInstallMemberCount"]==count and comp["added"]==comp["removed"]==comp["extraRuntimePaths"]==[] and stage["installedMemberRosterSha256"]==comp["actualInstallRosterSha256"] and
       obs["actualGitCheckoutVerified"] is True and obs["actualCommit"]==pin["source_commit"] and obs["plannedSourceReferenceSha256"]==f["planned_source_descriptor_sha256"],"ACTUAL_TIMESERIES_PROVIDER_ROSTER_AND_SOURCE")
    return {"schema":"pgextwin.timeseries.actual-private-provider-input/v1","status":"ACTUAL_BUILD_PROVIDER_INPUT_NOT_RUNTIME_CERTIFIED","provider_slot_key":provider,"consumer_slot_key":slot,"provider_repository":REPO,"provider_head":locator["head"],"provider_run":ids[0],"provider_attempt":1,"provider_artifact_id":ids[1],"provider_outer_bytes":len(outer),"provider_outer_sha256":sha(outer),"actual_final_inner_bytes":len(inner),"actual_final_inner_sha256":sha(inner),"actual_final_install_roster_sha256":comp["actualInstallRosterSha256"],"provider_install_member_count":count,"producer_readback_sha256":sha(rb),"producer_frame_sha256":sha(frame_raw),"true_producer_approval_rehash":true_sha,"privately_preserved":True,"producer_normal_cleanup":True,"provider_runtime_certified":False,"actualFinalBridgeBinding":False,"formalBindingCount":0}
def verify_provider_descriptor(root,slot,descriptor,fr,ar):
    c,idx,ids,count=fixed_provider(root,slot,descriptor["provider_slot_key"])
    f=parse(fr);a=parse(ar);provider=descriptor["provider_slot_key"]
    need(descriptor["schema"]=="pgextwin.timeseries.actual-private-provider-input/v1" and descriptor["status"]=="ACTUAL_BUILD_PROVIDER_INPUT_NOT_RUNTIME_CERTIFIED" and descriptor["consumer_slot_key"]==slot and descriptor["provider_repository"]==REPO and
        (descriptor["provider_run"],descriptor["provider_artifact_id"])==ids and descriptor["provider_attempt"]==1 and descriptor["provider_install_member_count"]==count and descriptor["producer_frame_sha256"]==sha(fr) and descriptor["true_producer_approval_rehash"]==sha(ar) and
        descriptor["privately_preserved"] is True and descriptor["producer_normal_cleanup"] is True and descriptor["provider_runtime_certified"] is False and descriptor["actualFinalBridgeBinding"] is False and descriptor["formalBindingCount"]==0 and f["slot_key"]==a["slot_key"]==provider and f["mode"]==a["mode"]=="BUILD_COMPARE" and f["candidate_source_head"]==a["workflow_head"]==f["workflow"]["head"]==descriptor["provider_head"] and f["workflow"]["repository"]==REPO and a["candidate_input_manifest_sha256"]==sha(fr) and a["approved"] is True and a["no_formal_actions"] is True,"EXACT_TIMESERIES_PROVIDER_DESCRIPTOR_AND_ORIGINAL_RECEIPTS")
    need(all(type(descriptor[k]) is str and re.fullmatch("[a-f0-9]{64}",descriptor[k]) is not None for k in ("provider_outer_sha256","actual_final_inner_sha256","actual_final_install_roster_sha256","producer_readback_sha256","producer_frame_sha256","true_producer_approval_rehash")) and re.fullmatch("[a-f0-9]{40}",descriptor["provider_head"]) is not None and all(type(descriptor[k]) is int and descriptor[k]>0 for k in ("provider_outer_bytes","actual_final_inner_bytes")),"EXACT_NEW_PROVIDER_DIGESTS")
    return descriptor
def grant(d):
    return {"provider_slot_key":d["provider_slot_key"],"provider_repository":d["provider_repository"],"provider_run":d["provider_run"],"provider_artifact_id":d["provider_artifact_id"],"provider_head":d["provider_head"],"provider_outer_bytes":d["provider_outer_bytes"],"provider_outer_sha256":d["provider_outer_sha256"],"provider_descriptor_sha256":sha(packet(d))}
def approved(root,slot,a,providers):
    c=contract(root,slot)
    return ([v["provider_slot_key"] for v in providers]==c["providers"] and a.get("slot_key")==slot and a.get("mode")==c["mode"] and a.get("scope")==c["scope"] and
       a.get("source_intake_mode")==c["intake"] and a.get("allow_pinned_source_get") is True and a.get("source_git_url")==c["source_url"] and a.get("source_commit")==c["source_commit"] and
       a.get("allow_pinned_get") is True and a.get("sdk_url")==c["sdk_url"] and a.get("sdk_sha256")==c["sdk"]["sha256"] and
       a.get("allow_pinned_winflex_get") is False and a.get("winflex_url") is None and a.get("winflex_sha256") is None and a.get("allow_pinned_curl_get") in (None,False) and a.get("curl_url") is None and a.get("curl_sha256") is None and
       a.get("allow_pinned_timeseries_provider_artifact_get") is True and a.get("timeseries_provider_grants")==[grant(d) for d in providers] and a.get("no_formal_actions") is True and a.get("private_diagnostic_output_only") is True and a.get("no_other_external_get_or_public_output") is True)
def acquire_source(root,slot,work,planned,approval,providers):
    need(approved(root,slot,approval,providers),"EXACT_TIMESERIES_SOURCE_PROVIDER_SCOPE");c=contract(root,slot);source_reference(root,slot,planned)
    up=work/"upstream";up.mkdir(exist_ok=False)
    q.git(up,"init","--quiet");q.git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",c["source_url"],c["source_commit"],timeout=180)
    q.git(up,"config","core.symlinks","false")
    q.git(up,"checkout","--quiet","--detach",c["source_commit"])
    return up,observe_source(root,slot,up,planned,q.git)
def acquire_provider(root,slot,work,d,fr,ar,approval,providers,token):
    # Only after current-frame admission. One exact authorized pair, no fallback.
    need(approved(root,slot,approval,providers) and d in providers and os.environ.get("GITHUB_REPOSITORY")==REPO and os.environ.get("GITHUB_REF")==REF and os.environ.get("GITHUB_RUN_ATTEMPT")=="1","EXACT_TIMESERIES_CURRENT_ARTIFACT_APPROVAL")
    verify_provider_descriptor(root,slot,d,fr,ar);need(type(token) is str and bool(token.strip()),"TIMESERIES_ARTIFACT_READ_TOKEN_REQUIRED")
    c,idx,ids,count=fixed_provider(root,slot,d["provider_slot_key"])
    ghdir=work/("private-timeseries-provider-gh-"+str(idx));ghdir.mkdir(exist_ok=False)
    e={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","CREDENTIAL","GH_","GITHUB_","ACTIONS_"))}
    e.update({"GH_TOKEN":token,"GH_HOST":"github.com","GH_CONFIG_DIR":str(ghdir),"GH_PROMPT_DISABLED":"1","GH_NO_UPDATE_NOTIFIER":"1","GH_NO_EXTENSION_UPDATE_NOTIFIER":"1"})
    def get(path):
        r=subprocess.run(["gh","api","--hostname","github.com","--method","GET",path],capture_output=True,env=e,timeout=120)
        need(r.returncode==0,"PINNED_TIMESERIES_ARTIFACT_GET_FAILED");return r.stdout
    path=f"/repos/pgextwin/private-prep/actions/artifacts/{ids[1]}";meta=parse(get(path));run=meta["workflow_run"]
    need(meta["id"]==ids[1] and meta["expired"] is False and run["id"]==ids[0] and run["head_sha"]==d["provider_head"] and meta["name"]==f"single-slot-final-{ids[0]}-a1" and meta["size_in_bytes"]==d["provider_outer_bytes"],"PINNED_NEW_TIMESERIES_ARTIFACT_METADATA")
    outer=get(path+"/zip");need(pair(outer)==[d["provider_outer_bytes"],d["provider_outer_sha256"]],"PINNED_NEW_TIMESERIES_ARTIFACT_BYTES")
    loc={"repository":REPO,"slot":d["provider_slot_key"],"ref":REF,"attempt":1,"status":"completed","conclusion":"success","head":d["provider_head"],"run":ids[0],"artifactId":ids[1],"outerBytes":len(outer),"outerSha256":sha(outer),"readbackSha256":d["producer_readback_sha256"]}
    need(provider_reference(root,slot,d["provider_slot_key"],outer,loc,fr,ar,d["true_producer_approval_rehash"])==d,"ACTUAL_NEW_TIMESERIES_ARTIFACT_JOIN")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:inner=z.read("unsigned-inner.zip")
    receipt={"status":"ACTUAL_PINNED_TIMESERIES_PROVIDER_BYTES","providerSlot":d["provider_slot_key"],"actualOuterSha256":sha(outer),"actualInnerSha256":sha(inner),"descriptorSha256":sha(packet(d)),"outerInMemoryOnly":True,"providerRuntimeCertified":False,"formalBindingCount":0}
    return inner,receipt
def install_provider(root,slot,pg,inner,d):
    _,idx,_,count=fixed_provider(root,slot,d["provider_slot_key"]);p,data=b.bridge_comparator(root)
    comp=b.compare_cron(root,inner,d["provider_slot_key"]) if idx==0 else b.compare_partman(root,d["provider_slot_key"],inner)[1]
    need(comp["actualInstallMemberCount"]==count and comp["actualInstallRosterSha256"]==d["actual_final_install_roster_sha256"] and comp["actualInnerSha256"]==d["actual_final_inner_sha256"] and comp["added"]==comp["removed"]==comp["extraRuntimePaths"]==[],"ACTUAL_TIMESERIES_PROVIDER_PACKAGE_MEMBER_JOIN")
    names=next(x["install_paths"] for x in data["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==d["provider_slot_key"])
    facts={n:v for n,v in p.closed_roster(inner,allow_dirs=True).items() if n in names}
    need(len(facts)==count and p.canon(facts)==d["actual_final_install_roster_sha256"],"ACTUAL_TIMESERIES_PROVIDER_INSTALL_ROSTER")
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        for n,v in facts.items():
            f=pg/n;need(not f.exists() and f.parent.resolve().is_relative_to(pg.resolve()),"OWNED_FRESH_TIMESERIES_PROVIDER_PATH")
            with f.open("xb") as dst:
                raw=z.read(n);need(pair(raw)==v,"ACTUAL_TIMESERIES_PROVIDER_MEMBER");dst.write(raw)
    need(b.current_install_map(pg,facts)==facts,"ACTUAL_TIMESERIES_PROVIDER_INSTALL_READBACK");return facts
def main():
    ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest="op",required=True)
    p=sub.add_parser("source-reference");p.add_argument("--slot",choices=SLOTS,required=True);p.add_argument("--out",type=pathlib.Path,required=True)
    p=sub.add_parser("provider-reference");p.add_argument("--slot",choices=SLOTS,required=True);p.add_argument("--provider",required=True)
    for k in ("outer","locator","frame","approval","out"):p.add_argument("--"+k,type=pathlib.Path,required=True)
    p.add_argument("--true-approval-rehash",required=True)
    a=ap.parse_args()
    d=planned_reference(ROOT,a.slot) if a.op=="source-reference" else provider_reference(ROOT,a.slot,a.provider,local(a.outer),parse(local(a.locator)),local(a.frame),local(a.approval),a.true_approval_rehash)
    with a.out.open("xb") as f:f.write(packet(d))
    print(json.dumps({"bytes":len(packet(d)),"sha256":sha(packet(d)),"actualGetPerformed":False,"formalBindingCount":0}))
if __name__=="__main__":main()
