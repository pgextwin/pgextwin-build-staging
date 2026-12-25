#!/usr/bin/env python3
"""Offline, explicitly synthetic wrapper cases; never emits an approval or a run.
Use reviewed helper bytes and an authorized retained local package as baseline.
Standalone CLI intentionally has no filesystem writes or side effects.
"""
import copy
import hashlib
import io
import json
import pathlib
import time
import zipfile

def raw(obj): return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
def archive(items):
    f=io.BytesIO()
    with zipfile.ZipFile(f,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for n,b in items: z.writestr(n,b)
    return f.getvalue()
def make_case(mod,c,row,package,now):
    plan=c[3];expected=row["sdk_expected"];host=c[6]
    def tag(name): return ("OFFLINE_SYNTHETIC_ONLY:"+name).encode()
    receipts={k:tag(k) for k in ("source","toolchain","transport","isolation","winflex","reviewed_workflow")}
    spec=next(x for x in host["hostOriginalSpecs"] if x["key"]=="sdk:"+str(row["pg_major"]))
    sr=raw({"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY",
            "key":spec["key"],"platformObserved":"Windows","formalBindingCount":0,
            "actual":{"archive":{"bytes":expected["bytes"],"sha256":expected["sha256"]},
                      "entryCount":expected["entryCount"],
                      "coreMembers":{x["path"]:[x["bytes"],x["sha256"]] for x in (spec["postgresMember"],spec["importMember"])},
                      "selectedMemberCount":expected["selectedPgfrMemberCount"],
                      "selectedMemberRosterSha256":expected["selectedPgfrMemberRosterSha256"]}})
    head="a"*40; scope=row["planned_scope"];ref="refs/heads/rehearsal/"+scope
    win=plan["sourceExtras"]["winflex"]
    frame={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":row["slot_key"],
           "scope":scope,"mode":"BUILD_COMPARE","candidate_source_head":"b"*40,
           "effective_recipe_sha256":mod.sha(tag("recipe")),"extension_upstream_commit":row["candidate_source"]["upstreamCommit"],
           "sdk":{"sha256":expected["sha256"],"bytes":expected["bytes"],"entry_count":expected["entryCount"],
                  "actual_intake_receipt_sha256":mod.sha(sr),"source":"AUTHORIZED_PRIVATE_LOCAL_ORIGINAL",
                  "selected_member_roster_sha256":expected["selectedPgfrMemberRosterSha256"],
                  "selected_member_count":expected["selectedPgfrMemberCount"]},
           "actual_source_archive_or_checkout_receipt_sha256":mod.sha(receipts["source"]),
           "actual_toolchain_receipt_sha256":mod.sha(receipts["toolchain"]),"actual_notice_input_roster_sha256":mod.sha(tag("notice")),
           "host":{"windows_x64":True,"private_transport_receipt_sha256":mod.sha(receipts["transport"]),
                   "approved_isolation_preflight_sha256":mod.sha(receipts["isolation"]),"host_local_winflex_positive":True,
                   "winflex_host_intake_receipt_sha256":mod.sha(receipts["winflex"]),"winflex_archive_sha256":win["sha256"],
                   "winflex_archive_bytes":win["bytes"],"winflex_exe_sha256":win["exeSha256"],"winflex_exe_bytes":win["exeBytes"],
                   "pg_tle_local_intake_wired":True,"hint_separate_local_intake_wired":True,"hint_flex_version_expected":"2.6.4"},
           "workflow":{"repository_visibility":"private","repository_id":99999999,"repository":"fixture/not-a-real-route",
                       "path":plan["workflowContract"]["workflowPath"],"ref":ref,"head":head,"reviewed_workflow_git_blob":hashlib.sha1(b"blob "+str(len(receipts["reviewed_workflow"])).encode()+b"\0"+receipts["reviewed_workflow"]).hexdigest(),
                       "reviewed_workflow_raw_sha256":mod.sha(receipts["reviewed_workflow"]),
                       "verified_dispatch_input_names":plan["workflowContract"]["requiredInputs"],
                       "one_slot_no_matrix":True,"guards_independently_reviewed":True,"private_output_only":True,
                       "no_formal_finalize_sign_release":True},"provider_inputs":[],
           "live_preflight_record":{"branch_head":head,"branch_ref":ref,"active_or_queued_runs":0,"branch_prior_runs":0,
                                    "secrets":0,"variables":0,"environments":0,"draft_not_merged":True,"attempt":1,
                                    "guard_expected":True,"observed_epoch":now}}
    providers={};observed={}
    for key in row["depends_on_provider_slots"]:
        # A fixture-only byte map, never an actual provider or retained proof.
        p=archive([("lib/fixture.dll",tag(key))])
        rb=tag(key+":producer readback");ap=tag(key+":producer approval")
        roster={"lib/fixture.dll":[len(tag(key)),mod.sha(tag(key))]}
        obs={"innerSha256":mod.sha(p),"installRosterSha256":mod.canon(roster),
             "producerReadbackSha256":mod.sha(rb),"trueProducerApprovalRehash":mod.sha(ap)}
        providers[key]=(p,rb,ap);observed[key]=obs
        frame["provider_inputs"].append({"provider_slot_key":key,"actual_final_inner_sha256":obs["innerSha256"],
                                         "actual_final_install_roster_sha256":obs["installRosterSha256"],
                                         "producer_readback_sha256":obs["producerReadbackSha256"],
                                         "true_producer_approval_rehash":obs["trueProducerApprovalRehash"],
                                         "privately_preserved":True,"producer_normal_cleanup":True})
    if row["extension"]=="http":
        curl=plan["sourceExtras"]["httpCurl"];receipts["curl"]=tag("curl")
        frame["curl_source"]={"sha256":curl["sha256"],"bytes":1,"copying_sha256":curl["licenseSha256"],
                              "trusted_local_intake_wired":True,"receipt_sha256":mod.sha(receipts["curl"])}
    f=raw(frame);fsha=mod.sha(f)
    approval={"schema":"pgextwin.final-candidate-private-approval/v1","scope":scope,"slot_key":row["slot_key"],"mode":"BUILD_COMPARE",
              "workflow_head":head,"workflow_ref":ref,"repository_id":99999999,"candidate_input_manifest_sha256":fsha,
              "recorded_epoch":now,"approved":True,"attempt":1,"local_private_inputs_only":True,
              "private_diagnostic_output_only":True,"no_external_get_or_public_output":True,"no_formal_actions":True}
    ar=raw(approval);ash=mod.sha(ar)
    cmp=mod.compare_output(package,row,c[4],c[5],c[1],c[2])
    stage={"preflight":{"approvalRecordSha256":ash,"issuedEpoch":now,"guardObservedEpoch":now,
                        "sdkPreflight":f"v1:{scope}:{head}:{now}:{ash}:{expected['sha256']}"},
           "candidateInputManifestSha256":fsha,"candidateSourceHead":"b"*40,
           "effectiveRecipeSha256":frame["effective_recipe_sha256"],"extensionUpstreamCommit":frame["extension_upstream_commit"],
           "sourceReceiptSha256":mod.sha(receipts["source"]),"toolchainReceiptSha256":mod.sha(receipts["toolchain"]),
           "noticeInputRosterSha256":frame["actual_notice_input_roster_sha256"],"sdkSha256":expected["sha256"],
           "sdkEntryCount":expected["entryCount"],"sdkIntakeReceiptSha256":mod.sha(sr),
           "reviewedWorkflowRawSha256":mod.sha(receipts["reviewed_workflow"]),
           "transportReceiptSha256":mod.sha(receipts["transport"]),"isolationPreflightSha256":mod.sha(receipts["isolation"]),
           "winflexHostIntakeReceiptSha256":mod.sha(receipts["winflex"]),"providerInputs":observed,
           "packageSha256":mod.sha(package),"packageBytes":len(package),
           "installedMemberRosterSha256":cmp["candidateInstallRosterSha256"],"installedMemberCount":cmp["candidateInstallMemberCount"]}
    if "curl" in receipts: stage["curlSourceReceiptSha256"]=mod.sha(receipts["curl"])
    d={"schema":"pgextwin.final-private-build-readback/v1","repo":frame["workflow"]["repository"],"run":"1","commit":head,
       "ref":ref,"attempt":1,"scope":scope,"slot":row["slot_key"],"mode":"BUILD_COMPARE","stage":stage,
       "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","buildExit":0,"runtimeExecuted":False,
                 "normalServerStopOrNotStarted":True,"cleanupSafe":True},
       "workspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,"formalBindingCount":0}
    outer=archive([("readback.json",raw(d))])
    rec={"schema":"pgextwin.private-single-slot-run-observation/v1","repository":d["repo"],"repositoryId":99999999,
         "repositoryVisibility":"private","workflowPath":frame["workflow"]["path"],"head":head,"ref":ref,
         "event":"workflow_dispatch","run":"1","artifactId":"1","attempt":1,"status":"completed","conclusion":"success",
         "runStartedEpoch":now,"artifactBytes":len(outer),"artifactSha256":mod.sha(outer)}
    return dict(row=row,frame_raw=f,approval_raw=ar,genuine_approval_sha=ash,record=rec,outer=outer,package=package,
                sdk_raw=sr,provider_inputs=providers,receipt_raws=receipts)
def replace_readback(case,fun):
    with zipfile.ZipFile(io.BytesIO(case["outer"])) as z: d=json.loads(z.read("readback.json"))
    fun(d)
    case["outer"]=archive([("readback.json",raw(d))]);case["record"]["artifactBytes"]=len(case["outer"])
    case["record"]["artifactSha256"]=hashlib.sha256(case["outer"]).hexdigest()
def replace_outer(case,items):
    case["outer"]=archive(items);case["record"]["artifactBytes"]=len(case["outer"])
    case["record"]["artifactSha256"]=hashlib.sha256(case["outer"]).hexdigest()
def tests(mod,c):
    res=mod.inventory(c[0],c[3],c[4],c[5],c[6]); assert res["buildComparisons"]==37
    rows=[r for r in c[3]["actions"] if r["kind"]=="BUILD_COMPARE"]
    testzip=archive([("lib/fixture.dll",b"not a real DLL"),("share/extension/fixture.control",b"synthetic"),("NOTICE",b"test")])
    now=int(time.time());n=0
    for row in rows:
        x=make_case(mod,c,row,testzip,now);result=mod.review(c,**x)
        assert result["status"]=="BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL"
        assert result["formalBindingCount"]==0 and result["runtimeCertified"] is False
        assert not result["comparison"]["sameInstallBytesOnly"] and result["comparison"]["changed"]>=0
        n+=1
    row=next(r for r in rows if r["extension"]=="pgfr_record")
    base=make_case(mod,c,row,testzip,now)
    mutations=[
      ("approval bytes",lambda x:x.update(approval_raw=x["approval_raw"]+b" ")),
      ("wrong start",lambda x:x["record"].update(runStartedEpoch=now+901)),
      ("stale actual guard",lambda x:replace_readback(x,lambda d:d["stage"]["preflight"].update(guardObservedEpoch=now-901))),
      ("wrong repo",lambda x:x["record"].update(repositoryId=1504524330)),
      ("wrong head",lambda x:x["record"].update(head="9"*40)),
      ("wrong attempt",lambda x:x["record"].update(attempt=2)),
      ("not success",lambda x:x["record"].update(conclusion="failure")),
      ("public route",lambda x:x["record"].update(repositoryVisibility="public")),
      ("wrong outer",lambda x:x["record"].update(artifactSha256="f"*64)),
      ("extra raw member",lambda x:replace_outer(x,[("readback.json",b"{}"),("regression.diffs",b"fixture")])),
      ("duplicate JSON key",lambda x:replace_outer(x,[("readback.json",b'{"attempt":1,"attempt":2}')])),
      ("altered workflow bytes",lambda x:x["receipt_raws"].update(reviewed_workflow=b"other")),
      ("missing input receipt",lambda x:x["receipt_raws"].pop("isolation")),
      ("altered SDK receipt",lambda x:x.update(sdk_raw=x["sdk_raw"]+b" ")),
      ("altered output ZIP",lambda x:x.update(package=archive([("lib/changed.dll",b"x")]))),
      ("altered provider bytes",lambda x:x["provider_inputs"].update({next(iter(x["provider_inputs"])):(testzip,b"fake",b"fake")})),
      ("wrong scope",lambda x:replace_readback(x,lambda d:d.update(scope="other"))),
      ("wrong mode",lambda x:replace_readback(x,lambda d:d.update(mode="BRIDGE_WITNESS"))),
      ("missing module cleanup",lambda x:replace_readback(x,lambda d:d.update(egressRulesRemoved=False))),
      ("runtime actual",lambda x:replace_readback(x,lambda d:d["result"].update(runtimeExecuted=True))),
      ("formal count",lambda x:replace_readback(x,lambda d:d.update(formalBindingCount=1))),
      ("wrong SDK stage",lambda x:replace_readback(x,lambda d:d["stage"].update(sdkEntryCount=1))),
      ("wrong material recipe",lambda x:replace_readback(x,lambda d:d["stage"].update(effectiveRecipeSha256="e"*64))),
      ("wrong package roster",lambda x:replace_readback(x,lambda d:d["stage"].update(installedMemberRosterSha256="e"*64))),
      ("wrong true capsule",lambda x:replace_readback(x,lambda d:d["stage"]["preflight"].update(approvalRecordSha256="e"*64))),
      ("wrong provider from stage",lambda x:replace_readback(x,lambda d:d["stage"].update(providerInputs={}))),
    ]
    neg=[]
    for name,fn in mutations:
        x=copy.deepcopy(base);fn(x)
        try:mod.review(c,**x)
        except (mod.Hold,ValueError,KeyError,TypeError):
            neg.append(name)
        else:raise AssertionError("negative accepted: "+name)
    # Real comparator route selection for additional witness rows is explicit.
    bridges=[r for r in c[3]["actions"] if r["kind"]=="BRIDGE_WITNESS"]
    for r in bridges:
        x=copy.deepcopy(base);x["row"]=r
        try:mod.review(c,**x)
        except mod.Hold as e:assert str(e)=="BRIDGE_WITNESS_USE_EXISTING_598"
        else:raise AssertionError("bridge-as-build accepted")
    return {"fixtureOnlyBuildReviews":n,"fixtureRejections":len(neg),"bridgeAsBuildRejected":len(bridges),
            "allFixtureResultsNotFormal":True,"actualFinalOutputs":0,"actualHostAdmissions":0,"dispatches":0}

def actual_retained_comparisons(mod,c,roots,overrides=None):
    """Look only at explicitly recorded original ZIP identities; never acquire files."""
    roots=[pathlib.Path(r) for r in roots];overrides=overrides or {}
    results=[];miss=[]
    for r in c[3]["actions"]:
        if r["kind"]!="BUILD_COMPARE":continue
        base=r["prior_baseline"];art=str(base["artifactId"])
        # Restrict discovery to records with the expected artifact ID in an
        # existing basename, not scans of unrelated private content.
        candidates=[]
        if r["slot_key"] in overrides:candidates.append(pathlib.Path(overrides[r["slot_key"]]))
        for root in roots:
            candidates.extend(root.glob("*"+art+"*.zip"))
            if r["extension"]=="pg_tle" and r["pg_major"] in (15,16,18):
                candidates.append(root/("pgtle"+str(r["pg_major"])+"-supply-final-ten.zip"))
        accepted=None
        for p in candidates:
            if not p.is_file() or p.is_symlink():continue
            p=p.absolute()
            b=mod.read(p,mod.MAX_PACKAGE)
            if mod.sha(b)!=base["outerSha256"]:continue
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                if base["innerName"] not in z.namelist():continue
                inner=z.read(base["innerName"])
            if mod.sha(inner)!=base["innerSha256"]:continue
            result=mod.compare_output(inner,r,c[4],c[5],c[1],c[2])
            assert result["sameInstallBytesOnly"]
            accepted={"slot":r["slot_key"],"retainedArtifactId":base["artifactId"],"installByteMatch":True,
                      "installMemberCount":result["candidateInstallMemberCount"],"actualFinalOutput":False}
            break
        if accepted:results.append(accepted)
        else:miss.append(r["slot_key"])
    return {"retainedActualCompared":len(results),"retainedNotLocated":len(miss),"retainedResults":results,
            "noNewAcquisition":True,"actualFinalOutputs":0}

def main():
    import argparse
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--reviewed-inputs",type=pathlib.Path,required=True)
    a.add_argument("--retained-dir",type=pathlib.Path,action="append",default=[])
    a.add_argument("--retained-override",action="append",default=[])
    q=a.parse_args()
    # Same reviewed entrypoint as the repository script; never executes a
    # build recipe, fixture content, retained ZIP or workflow.
    import types
    source=(pathlib.Path(__file__).parents[2]/"scripts"/"review-final-private-build-output.py").read_bytes()
    m=types.ModuleType("reviewed_local_entry")
    exec(compile(source,"review-final-private-build-output.py","exec"),m.__dict__)
    c=m.load_contract(q.reviewed_inputs)
    pairs=[x.split("=",1) for x in q.retained_override]
    overrides=dict(pairs)
    if len(overrides)!=len(pairs):raise ValueError("duplicate retained override")
    print(json.dumps({"fixture":tests(m,c),"retained":actual_retained_comparisons(m,c,q.retained_dir,overrides)},sort_keys=True))
if __name__=="__main__":main()
