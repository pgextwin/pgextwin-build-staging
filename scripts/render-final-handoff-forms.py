#!/usr/bin/env python3
"""Render unfilled handoff worksheets from the existing exact #592/#598 plans.

stdout only: never produces a real receipt, approval, live preflight, ready
dispatch values, or authorization. Existing verifier/preparer remain authoritative.
"""
import argparse
import hashlib
import json
from pathlib import Path

PLAN_BLOB="829a4e2331f26d4f00a71cef145713c5495e11e5"
LOCK_BLOB="780f28400f4ae306792a58fb8d53039edc85aeb8"

def need(ok,reason):
    if not ok: raise ValueError(reason)

def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def exact_json(raw,expected_blob):
    need(blob(raw)==expected_blob,"EXACT_EXISTING_PLAN_OR_LOCK_REQUIRED")
    return json.loads(raw)

def nulls(*keys):
    return dict.fromkeys(keys)

def originals(lock):
    specs=lock["hostOriginalSpecs"]
    need(len(specs)==len({x["key"] for x in specs})==9,"EXISTING_9_OBJECT_ROSTER")
    rows=[]
    for s in specs:
        expected={k:s[k] for k in ("filename","bytes","sha256")}
        if s["kind"]=="sdk":
            expected.update(entryCount=s["entryCount"],postgresMember=s["postgresMember"],
                            importMember=s["importMember"],selectedMemberCount=s["selectedMemberCount"])
        else:
            expected["requiredMembers"]=s["requiredMembers"]
        # This is a tracking worksheet, NOT a #598 intake receipt.
        rows.append({"key":s["key"],"status":"HOLD_UNSUPPLIED_TEMPLATE",
                     "expectedFrom598Lock":expected,
                     "actual":nulls("trustedLocalOriginalLocator","intakeReceiptPrivateLocator",
                                    "intakeReceiptRawBytes","intakeReceiptRawSha256","observedPlatform",
                                    "actualStatus","actualHostAclIsolationReceipt","ownedCopyPostUseReceipt")})
    return {"schema":"pgextwin.host-intake-tracking-worksheet/v1",
            "status":"UNFILLED_NOT_A_RECEIPT_NOT_HOST_ADMISSION",
            "actualHostAdmissions":0,"rows":rows,"formalBindingCount":0}

def slot_forms(plan,slot,followup):
    rows=plan["actions"]
    need(len(rows)==len({r["slot_key"] for r in rows})==45,"EXISTING_45_ACTION_ROSTER")
    row=next(r for r in rows if r["slot_key"]==slot)
    need(not followup or row["kind"]=="BUILD_COMPARE","FOLLOWUP_ONLY_FOR_EXISTING_BUILD_COMPARE")
    mode="BOUNDED_RUNTIME_WITNESS" if followup else row["kind"]
    scope=row["planned_runtime_scope"] if followup else row["planned_scope"]
    runtime=mode!="BUILD_COMPARE"
    need(mode in ("BUILD_COMPARE","BRIDGE_WITNESS","BOUNDED_RUNTIME_WITNESS"),"EXISTING_MODE")
    sdk=row["sdk_expected"]
    sdk_actual=nulls("sha256","bytes","entry_count","actual_intake_receipt_sha256","source")
    sdk_expected={"key":"sdk:"+str(row["pg_major"]),"filename":sdk["filename"],
                  "sha256":sdk["sha256"],"bytes":sdk["bytes"],"entry_count":sdk["entryCount"]}
    if row["selected_SDK_edge"]:
        sdk_actual.update(nulls("selected_member_roster_sha256","selected_member_count"))
        sdk_expected.update(selected_member_roster_sha256=sdk["selectedPgfrMemberRosterSha256"],
                            selected_member_count=sdk["selectedPgfrMemberCount"])
    host=nulls("windows_x64","private_transport_receipt_sha256","approved_isolation_preflight_sha256",
               "host_local_winflex_positive","winflex_host_intake_receipt_sha256",
               "winflex_archive_sha256","winflex_archive_bytes","winflex_exe_sha256","winflex_exe_bytes")
    if row["extension"]=="pg_tle":
        host["pg_tle_local_intake_wired"]=None
    if row["extension"]=="pg_hint_plan":
        host.update(nulls("hint_separate_local_intake_wired","hint_flex_version_expected"))
    provider_keys=row["depends_on_provider_slots"]
    provider_inputs=[{"provider_slot_key":k,**nulls("actual_final_inner_sha256","actual_final_install_roster_sha256",
                     "producer_readback_sha256","true_producer_approval_rehash","privately_preserved",
                     "producer_normal_cleanup")} for k in provider_keys]
    actual_package=nulls("actual_inner_sha256","actual_install_roster_sha256",
                         "actual_producer_readback_sha256","true_producer_approval_rehash","privately_preserved") if runtime else None
    frame={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":slot,"scope":scope,"mode":mode,
           **nulls("candidate_source_head","effective_recipe_sha256"),
           "extension_upstream_commit":row["candidate_source"]["upstreamCommit"],
           "sdk":sdk_actual,
           **nulls("actual_source_archive_or_checkout_receipt_sha256","actual_toolchain_receipt_sha256",
                   "actual_notice_input_roster_sha256"),
           "host":host,
           "workflow":nulls("repository_visibility","repository_id","repository","path","ref","head",
                            "reviewed_workflow_git_blob","reviewed_workflow_raw_sha256","verified_dispatch_input_names",
                            "one_slot_no_matrix","guards_independently_reviewed","private_output_only",
                            "no_formal_finalize_sign_release"),
           "provider_inputs":provider_inputs,"actual_final_package":actual_package,
           "live_preflight_record":nulls("branch_head","branch_ref","active_or_queued_runs","branch_prior_runs",
                                        "secrets","variables","environments","draft_not_merged","attempt",
                                        "guard_expected","observed_epoch")}
    if row["extension"]=="http" and not runtime:
        frame["curl_source"]=nulls("sha256","bytes","copying_sha256","trusted_local_intake_wired","receipt_sha256")
    approval={"schema":"pgextwin.final-candidate-private-approval/v1","scope":scope,"slot_key":slot,"mode":mode,
              **nulls("workflow_head","workflow_ref","repository_id","candidate_input_manifest_sha256",
                      "recorded_epoch","approved","attempt","local_private_inputs_only",
                      "private_diagnostic_output_only","no_external_get_or_public_output","no_formal_actions")}
    inp=plan["workflowContract"]["requiredInputs"]
    policy={"allow_local_private_inputs":True,"allow_exact_declared_recipe":True,
            "allow_build_only":not runtime,"allow_runtime_witness":runtime,"allow_private_diagnostic_output":True,
            "allow_edb_get":False,"allow_source_get":False,"allow_winflex_get":False,
            "allow_prior_artifact":False,"allow_public_output":False}
    dispatcher={"expectedOnly":{"extension":scope,"pg_slot":"pg"+row["pg_version"].replace(".","-"),**policy},
                "mustDeriveFromActual592Preparer":nulls("expected_commit","candidate_input_manifest_sha256","sdk_preflight"),
                "actualInputValues":dict.fromkeys(inp),"status":"NO_ACTUAL_INPUTS_DO_NOT_DISPATCH"}
    # Raw metadata locator for #598 review-final reads sole bounded readback.
    # Actual artifact identifier/expiry are kept in separate custody handoff.
    identity=nulls("run","head","attempt","outerBytes","outerSha256","expectedReadbackSha256")
    result_handoff=nulls("actualPrOrPrivateRef","actualHead","actualRun","actualAttempt","actualArtifactId",
                         "actualArtifactExpiresAt","actualArtifactPrivateLocator","actualOuterBytes",
                         "actualOuterSha256","actualReadbackSha256","actualApprovalFileRawSha256",
                         "actualFinalInnerSha256","actualFinalInstallRosterSha256","actualEffectiveRecipeSha256",
                         "actualNormalStopAndCleanup","actualIndependentReviewDisposition","nextEligibleSlotOrHold")
    notes={"actualScopeIfUsed":scope,"actualPrivateWorkflowPlannedPath":plan["workflowContract"]["workflowPath"],
           "plannedRefIfUsed":"refs/heads/rehearsal/"+scope,
           "expectedSdkFrom592":sdk_expected,"expectedProviderSlots":provider_keys,
           "runtimePolicy":row["runtime_policy"],"expectedBuildComparison":row["build_acceptance"],
           "expectedRuntimeComparison":row["witness_acceptance"],
           "runtimeRequiresActualOwnPackage":runtime,
           "bridgeOwnPackageAbsentDisposition":"HOLD; separately approved private materialization first, not bridge-as-build" if row["kind"]=="BRIDGE_WITNESS" else None}
    return {"schema":"pgextwin.single-slot-handoff-worksheet/v1","status":"HOLD_UNFILLED_NOT_APPROVAL",
            "sequence":row["sequence"],"expected":notes,"unfilledFrame":frame,
            "unissuedApprovalForm":approval,"dispatchWorksheet":dispatcher,
            "unfilledRuntimeOuterIdentity598":identity,"unfilledPrivateResultHandoff":result_handoff,
            "actualDispatchPrepared":False,"actualDispatchPerformed":False,"formalBindingCount":0}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",type=Path,required=True)
    p.add_argument("--lock",type=Path,required=True)
    p.add_argument("--slot")
    p.add_argument("--followup-runtime-witness",action="store_true")
    a=p.parse_args()
    try:
        plan=exact_json(a.plan.read_bytes(),PLAN_BLOB)
        lock=exact_json(a.lock.read_bytes(),LOCK_BLOB)
        need(not a.followup_runtime_witness or a.slot is not None,"SELECT_EXISTING_SLOT")
        out=slot_forms(plan,a.slot,a.followup_runtime_witness) if a.slot else originals(lock)
        print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
        return 0
    except (OSError,ValueError,KeyError,TypeError,StopIteration):
        print(json.dumps({"status":"HOLD_NOT_RUN_EXACT_INPUT_OR_SLOT_UNAVAILABLE","actualDispatchPerformed":False,"formalBindingCount":0}))
        return 2

if __name__=="__main__":
    raise SystemExit(main())
