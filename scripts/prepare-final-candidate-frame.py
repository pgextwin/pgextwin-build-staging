#!/usr/bin/env python3
"""Offline single-slot preflight worksheet. No GitHub, network, process spawn or dispatch.
A future private candidate, genuine owner record and live-readback worksheet are
required before emitting proposed workflow inputs. Never generates approvals.
"""
import argparse, hashlib, json, math, pathlib, re, sys, time

SHA=re.compile(r"[0-9a-f]{64}\Z"); COMMIT=re.compile(r"[0-9a-f]{40}\Z")
def need(ok, reason):
    if not ok: raise ValueError(reason)
def hex64(x):return isinstance(x,str) and SHA.fullmatch(x) is not None
def hex40(x):return isinstance(x,str) and COMMIT.fullmatch(x) is not None
def exact_int(actual, expected):
    return type(actual) is int and type(expected) is int and actual==expected
def strict_private_json(raw):
    def pairs(values):
        obj={}
        for key,value in values:
            need(key not in obj,"duplicate private JSON key")
            obj[key]=value
        return obj
    def reject_constant(_):
        raise ValueError("nonfinite private JSON number")
    def finite_float(value):
        x=float(value)
        need(math.isfinite(x),"nonfinite private JSON number")
        return x
    result=json.loads(raw,object_pairs_hook=pairs,parse_constant=reject_constant,parse_float=finite_float)
    need(type(result) is dict,"private JSON object required")
    return result
def read_private_json(p):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=16*1024*1024,"private JSON unavailable")
    b=p.read_bytes();return strict_private_json(b),hashlib.sha256(b).hexdigest()
def validate_plan(p):
    need(p["schema"]=="pgextwin.final-candidate-dispatch-preparation/v1","plan schema")
    rows=p["actions"]; slots=[x["slot_key"] for x in rows]
    need(len(rows)==len(set(slots))==45 and [r["sequence"] for r in rows]==list(range(1,46)),"unique order")
    need(sum(x["kind"]=="BUILD_COMPARE" for x in rows)==37 and sum(x["kind"]=="BRIDGE_WITNESS" for x in rows)==8,"action cardinality")
    need(sum(x["generation_difference"] for x in rows)==29 and sum(x["additional_provider"] for x in rows)==8,"deduplicated build counts")
    need(sum(len(x["depends_on_provider_slots"]) for x in rows)==20 and sum(x["selected_SDK_edge"] for x in rows)==8,"edge counts")
    old={x["slot_key"]:x for x in rows}
    for x in rows:
        sdk=x["sdk_expected"]
        need(sdk["pgMajor"]==x["pg_major"] and sdk["version"]==x["pg_version"] and hex64(sdk["sha256"]) and
             type(sdk["bytes"]) is int and sdk["bytes"]>0 and type(sdk["entryCount"]) is int,"SDK row identity")
        for y in x["depends_on_provider_slots"]:
            need(y in old and old[y]["pg_major"]==x["pg_major"] and old[y]["sequence"]<x["sequence"],"same-major earlier provider")
        need(x["actual_workflow_head"] is None and x["actual_approval_sha256"] is None and
             x["dispatch_status"]=="HOLD_UNSUPPLIED","this frozen baseline must not claim actual readiness")
    need(len(p["otherSlots"])==251 and not(set(slots)&{r["slot_key"] for r in p["otherSlots"]})
         and len(set(slots)|{r["slot_key"] for r in p["otherSlots"]})==296,"central roster")
    need(p["actualDispatchPerformed"] is False and p["formal_binding_count"]==0,"no dispatch/formal binding")
    return {"uniquePrioritySlots":45,"buildComparison":37,"generationDifference":29,"extraProviders":8,
            "extraConsumerWitness":8,"ordinaryOther":251,"centralProviderEdges":20,"selectedSdkEdges":8,
            "readyCurrent":0,"currentlyHeld":45,"formalBindingCount":0}

def held(row, reason):
    return {"slot_key":row["slot_key"],"sequence":row["sequence"],"status":"HOLD_NO_DISPATCH_INPUTS",
            "reason":reason,"actualDispatchPerformed":False,"formalBindingCount":0}

def validate_future(p,row,mode,m,msha,approval,approval_sha):
    # This tool validates an explicit review worksheet; a final live GitHub/host
    # preflight is by Muse, not inferred from local JSON. Nothing is dispatched.
    scope=row["planned_scope"] if mode=="BUILD_COMPARE" or row["kind"]=="BRIDGE_WITNESS" else row["planned_runtime_scope"]
    runtime=(mode!="BUILD_COMPARE")
    need(m["schema"]=="pgextwin.final-candidate-private-frame/v1" and m["slot_key"]==row["slot_key"] and
         m["scope"]==scope and m["mode"]==mode,"explicit slot/scope/mode")
    need(hex40(m["candidate_source_head"]) and hex64(m["effective_recipe_sha256"]) and
         m["extension_upstream_commit"]==row["candidate_source"]["upstreamCommit"],"actual final private source/recipe")
    sdk=m["sdk"]
    e=row["sdk_expected"]
    need(sdk["sha256"]==e["sha256"] and exact_int(sdk["bytes"],e["bytes"]) and
         exact_int(sdk["entry_count"],e["entryCount"])
         and hex64(sdk["actual_intake_receipt_sha256"]) and sdk["source"]=="AUTHORIZED_PRIVATE_LOCAL_ORIGINAL",
         "actual same-major whole SDK verification")
    if row["selected_SDK_edge"]:
        need(sdk["selected_member_roster_sha256"]==e["selectedPgfrMemberRosterSha256"] and
             exact_int(sdk["selected_member_count"],e["selectedPgfrMemberCount"]),"selected SDK actual member roster")
    need(hex64(m["actual_source_archive_or_checkout_receipt_sha256"]) and
         hex64(m["actual_toolchain_receipt_sha256"]) and hex64(m["actual_notice_input_roster_sha256"]),
         "actual source/toolchain/notice inputs")
    host=m["host"];wf=m["workflow"]
    need(host["windows_x64"] is True and hex64(host["private_transport_receipt_sha256"]) and
         hex64(host["approved_isolation_preflight_sha256"]) and host["host_local_winflex_positive"] is True and
         hex64(host["winflex_host_intake_receipt_sha256"]),"WinFlex/Windows trust/transport still HOLD")
    win=p["sourceExtras"]["winflex"]
    need(host["winflex_archive_sha256"]==win["sha256"] and exact_int(host["winflex_archive_bytes"],win["bytes"]) and
         host["winflex_exe_sha256"]==win["exeSha256"] and exact_int(host["winflex_exe_bytes"],win["exeBytes"]),"actual host WinFlex identity")
    if row["extension"]=="pg_tle":
        need(host["pg_tle_local_intake_wired"] is True,"pg_tle local intake not wired")
    if row["extension"]=="pg_hint_plan":
        need(host["hint_separate_local_intake_wired"] is True and host["hint_flex_version_expected"]=="2.6.4","hint local intake not wired")
    if row["extension"]=="http" and not runtime:
        c=m["curl_source"];x=p["sourceExtras"]["httpCurl"]
        need(c["sha256"]==x["sha256"] and type(c["bytes"]) is int and c["bytes"]>0 and
             c["copying_sha256"]==x["licenseSha256"] and c["trusted_local_intake_wired"] is True
             and hex64(c["receipt_sha256"]), "curl exact source/local wiring absent")
    # The future private CI repository/workflow must be independently reviewed.
    # The current staging repo is public and contains no compatible final workflow.
    need(wf["repository_visibility"]=="private" and type(wf["repository_id"]) is int and
         wf["repository_id"]>0 and wf["repository_id"]!=1504524330 and
         isinstance(wf["repository"],str) and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",wf["repository"]) is not None,
         "approved private diagnostic execution repository required")
    names=wf["verified_dispatch_input_names"]
    need(type(names) is list and all(type(name) is str for name in names) and
         len(names)==len(set(names)) and set(names)==set(p["workflowContract"]["requiredInputs"]),
         "exact unique reviewed workflow input names")
    need(wf["path"]==p["workflowContract"]["workflowPath"] and wf["ref"]=="refs/heads/rehearsal/"+scope and
         hex40(wf["head"]) and hex40(wf["reviewed_workflow_git_blob"]) and
         hex64(wf["reviewed_workflow_raw_sha256"]) and
         wf["one_slot_no_matrix"] is True and wf["guards_independently_reviewed"] is True and
         wf["private_output_only"] is True and wf["no_formal_finalize_sign_release"] is True,
         "future workflow unavailable or wrong ref/head/contract")
    providers={k["provider_slot_key"]:k for k in m["provider_inputs"]}
    need(len(providers)==len(m["provider_inputs"]) and set(providers)==set(row["depends_on_provider_slots"]),"exact same-major provider dependencies")
    for name,x in providers.items():
        need(name.rsplit("|",1)[1]==str(row["pg_major"]) and hex64(x["actual_final_inner_sha256"]) and
             hex64(x["actual_final_install_roster_sha256"]) and hex64(x["producer_readback_sha256"]) and
             hex64(x["true_producer_approval_rehash"]) and x["privately_preserved"] is True and
             x["producer_normal_cleanup"] is True,"actual final provider output, approval and cleanup")
    if runtime:
        out=m["actual_final_package"]
        need(hex64(out["actual_inner_sha256"]) and hex64(out["actual_install_roster_sha256"]) and
             hex64(out["actual_producer_readback_sha256"]) and hex64(out["true_producer_approval_rehash"]) and
             out["privately_preserved"] is True,"final package producer/approval before runtime")
    pre=m["live_preflight_record"]
    need(pre["branch_head"]==wf["head"] and pre["branch_ref"]==wf["ref"] and
         all(exact_int(pre[k],0) for k in ("active_or_queued_runs","branch_prior_runs","secrets","variables","environments"))
         and pre["draft_not_merged"] is True and exact_int(pre["attempt"],1) and
         pre["guard_expected"] is True,"live preflight not confirmed")
    now=int(time.time());epoch=approval["recorded_epoch"]
    need(type(epoch) is int and -60<=now-epoch<=900 and
         type(pre["observed_epoch"]) is int and -60<=now-pre["observed_epoch"]<=900,"stale preflight/approval")
    need(approval["schema"]=="pgextwin.final-candidate-private-approval/v1" and
         approval["scope"]==scope and approval["slot_key"]==row["slot_key"] and approval["mode"]==mode and
         approval["workflow_head"]==wf["head"] and approval["workflow_ref"]==wf["ref"] and
         exact_int(approval["repository_id"],wf["repository_id"]) and approval["candidate_input_manifest_sha256"]==msha and
         approval["approved"] is True and exact_int(approval["attempt"],1) and
         approval["local_private_inputs_only"] is True and approval["private_diagnostic_output_only"] is True and
         approval["no_external_get_or_public_output"] is True and approval["no_formal_actions"] is True,
         "genuine fresh private owner approval absent/mismatched")
    x={"extension":scope,"pg_slot":"pg"+row["pg_version"].replace(".","-"),"expected_commit":wf["head"],
       "candidate_input_manifest_sha256":msha,"allow_local_private_inputs":True,"allow_exact_declared_recipe":True,
       "allow_build_only":not runtime,"allow_runtime_witness":runtime,"allow_private_diagnostic_output":True,
       "allow_edb_get":False,"allow_source_get":False,"allow_winflex_get":False,"allow_prior_artifact":False,
       "allow_public_output":False,"sdk_preflight":f"v1:{scope}:{wf['head']}:{epoch}:{approval_sha}:{sdk['sha256']}"}
    need(set(x)==set(p["workflowContract"]["requiredInputs"]),"typed exact workflow inputs")
    return {"status":"PREPARED_FOR_MUSE_FINAL_LIVE_PREFLIGHT_ONLY_NOT_DISPATCHED","slot_key":row["slot_key"],"workflow":wf["path"],
            "repository":wf["repository"],"ref":wf["ref"],"input_values":x,"genuine_local_approval_file_sha256":approval_sha,
            "actualDispatchPerformed":False,"formalBindingCount":0}

# Same previously reviewed public input as #622 (standalone CLI boundary only).
REVIEWED_ROOT_BYTES = 308663
REVIEWED_ROOT_SHA256 = "bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa"
REVIEWED_ROOT_BLOB = "829a4e2331f26d4f00a71cef145713c5495e11e5"
def reviewed_root(path):
    # The caller's lock/plan must not define its own trust anchor.
    need(path.is_file() and not path.is_symlink() and
         path.stat().st_size == REVIEWED_ROOT_BYTES,"EXACT_REVIEWED_ROOT_REQUIRED")
    raw=path.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    need(len(raw)==REVIEWED_ROOT_BYTES and hashlib.sha256(raw).hexdigest()==REVIEWED_ROOT_SHA256
         and blob==REVIEWED_ROOT_BLOB,"EXACT_REVIEWED_ROOT_REQUIRED")
    return json.loads(raw)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--plan",type=pathlib.Path,required=True)
    ap.add_argument("--slot")
    ap.add_argument("--followup-runtime-witness",action="store_true")
    ap.add_argument("--private-frame",type=pathlib.Path)
    ap.add_argument("--genuine-approval-file",type=pathlib.Path)
    a=ap.parse_args()
    try:
        p=reviewed_root(a.plan)
        status=validate_plan(p)
    except (ValueError, OSError, KeyError, TypeError):
        print(json.dumps({"status":"HOLD_NO_DISPATCH_INPUTS","reason":"EXACT_REVIEWED_ROOT_REQUIRED",
                          "actualDispatchPerformed":False,"formalBindingCount":0}))
        return 2
    if not a.slot:print(json.dumps(status,indent=2));return 0
    rows=[r for r in p["actions"] if r["slot_key"]==a.slot];need(len(rows)==1,"exact one priority slot")
    row=rows[0]
    if a.private_frame is None or a.genuine_approval_file is None:
        print(json.dumps(held(row,"No actual private final candidate/host/workflow/approval inputs supplied"),indent=2));return 2
    mode="BOUNDED_RUNTIME_WITNESS" if a.followup_runtime_witness and row["kind"]=="BUILD_COMPARE" else row["kind"]
    try:
        frame,msha=read_private_json(a.private_frame);approval,ash=read_private_json(a.genuine_approval_file)
        result=validate_future(p,row,mode,frame,msha,approval,ash)
    except (KeyError,TypeError,ValueError,OSError) as e:
        # No private contents or path in an exception report.
        print(json.dumps(held(row,"Future private input/approval worksheet not verified"),indent=2));return 2
    print(json.dumps(result,indent=2,sort_keys=True));return 0
if __name__=="__main__":
    raise SystemExit(main())
