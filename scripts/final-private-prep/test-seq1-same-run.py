#!/usr/bin/env python3
"""Local-only synthetic regression for the newly approved seq1 input path. No GET or CI."""
import argparse,base64,importlib.util,json,pathlib,time,types,copy
BASE=pathlib.Path(__file__).resolve().parent
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake");w=module("single-slot-final")
def check(cond,name):
    if not cond:raise AssertionError(name)
def reject(fn,name):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(name)
def main():
    dummy={n:base64.b64encode(b"{}").decode() for n in q.FIELDS}
    env=q.canonical(dummy).decode()
    check(set(q.read_files(env))==q.FIELDS,"private dispatch payload")
    reject(lambda:q.read_files("{}"),"missing payload")
    reject(lambda:q.read_files(q.canonical({**dummy,"raw-source.tar.gz":"eA=="}).decode()),"raw original excluded")
    reject(lambda:q.read_files("x"*(q.ENVELOPE_LIMIT+1)),"platform payload bound")
    approval={"source_intake_mode":q.MODE,"allow_pinned_source_get":True,"source_git_url":q.SOURCE,"source_commit":q.COMMIT,
       "allow_pinned_winflex_get":True,"winflex_url":q.WIN_URL,"winflex_sha256":q.WIN_SHA,"allow_pinned_get":True,
       "sdk_url":q.SDK_URL,"sdk_sha256":q.SDK_SHA,"private_dispatch_inputs_only":True,"no_other_external_get_or_public_output":True}
    check(q.approved(approval),"explicit approved fixed sources")
    check(not q.approved({**approval,"source_commit":"0"*40}),"wrong source commit")
    check(not q.approved({**approval,"allow_pinned_winflex_get":False}),"WinFlex permit")
    check(not q.approved({**approval,"source_git_url":"https://example.invalid/"}),"alternate URL")
    # A synthetic private worksheet, never saved or used for a real dispatch.
    now=int(time.time());head="a"*40;digest="b"*64;repo_id=999
    scope="build-final-pg-tle-pg17-12-private-compare-v1";wf=".github/workflows/single-slot-final.yml";ref="refs/heads/candidate/final-296-v1"
    p={"sourceExtras":{"winflex":{"sha256":q.WIN_SHA,"bytes":1042625,"exeSha256":"d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46","exeBytes":569344}},
       "workflowContract":{"requiredInputs":["extension","pg_slot","expected_commit","candidate_input_manifest_sha256","allow_local_private_inputs","allow_exact_declared_recipe","allow_build_only","allow_runtime_witness","allow_private_diagnostic_output","allow_edb_get","allow_source_get","allow_winflex_get","allow_prior_artifact","allow_public_output","sdk_preflight"]}}
    row={"slot_key":"pg_tle|17","extension":"pg_tle","kind":"BUILD_COMPARE","planned_scope":scope,"pg_version":"17.12","pg_major":17,"selected_SDK_edge":False,
         "candidate_source":{"upstreamCommit":q.COMMIT},"sdk_expected":{"sha256":q.SDK_SHA,"bytes":386261230,"entryCount":22222},"depends_on_provider_slots":[]}
    f={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":row["slot_key"],"scope":scope,"mode":"BUILD_COMPARE","source_intake_mode":q.MODE,
       "candidate_source_head":head,"effective_recipe_sha256":digest,"extension_upstream_commit":q.COMMIT,
       "sdk":{"sha256":q.SDK_SHA,"bytes":386261230,"entry_count":22222,"actual_intake_receipt_sha256":digest,"source":"PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET"},
       "actual_source_archive_or_checkout_receipt_sha256":digest,"actual_toolchain_receipt_sha256":None,"toolchain_observation":"MEASURE_ACTUAL_SELECTED_MSVC_IN_RUN","actual_notice_input_roster_sha256":digest,
       "host":{"windows_x64":True,"private_transport_receipt_sha256":None,"input_transport_mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT","approved_isolation_preflight_sha256":digest,
               "host_local_winflex_positive":True,"winflex_host_intake_receipt_sha256":digest,"winflex_archive_sha256":q.WIN_SHA,"winflex_archive_bytes":1042625,
               "winflex_exe_sha256":p["sourceExtras"]["winflex"]["exeSha256"],"winflex_exe_bytes":569344,"pg_tle_local_intake_wired":True},
       "workflow":{"repository_visibility":"private","repository_id":repo_id,"repository":"pgextwin/private-prep","path":wf,"ref":ref,"head":head,
                   "reviewed_workflow_git_blob":"c"*40,"reviewed_workflow_raw_sha256":digest,
                   "verified_dispatch_input_names":["expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"],
                   "one_slot_no_matrix":True,"guards_independently_reviewed":True,"private_output_only":True,"no_formal_finalize_sign_release":True},
       "provider_inputs":[],
       "live_preflight_record":{"branch_head":head,"branch_ref":ref,"active_or_queued_runs":0,"branch_prior_runs":4,"same_head_workflow_slot_prior_runs":0,
                                "same_head_workflow_slot":{"head":head,"workflow":wf,"slot":row["slot_key"]},"secrets":0,"variables":0,"environments":0,
                                "candidate_not_merged_to_main":True,"attempt":1,"guard_expected":True,"observed_epoch":now}}
    a={**approval,"schema":"pgextwin.final-candidate-private-approval/v1","scope":scope,"slot_key":row["slot_key"],"mode":"BUILD_COMPARE","workflow_head":head,
       "workflow_ref":ref,"repository_id":repo_id,"candidate_input_manifest_sha256":digest,"approved":True,"attempt":1,"private_diagnostic_output_only":True,
       "no_formal_actions":True,"recorded_epoch":now}
    v=w.validate_single_slot_frame(p,row,"BUILD_COMPARE",f,digest,a,digest)
    check(v["input_values"]["allow_source_get"] is True and v["input_values"]["allow_winflex_get"] is True,"branch prior 4 accepted only new exact slot")
    d=copy.deepcopy(f);d["live_preflight_record"]["same_head_workflow_slot_prior_runs"]=1
    reject(lambda:w.validate_single_slot_frame(p,row,"BUILD_COMPARE",d,digest,a,digest),"same exact slot prior")
    d=copy.deepcopy(f);d["live_preflight_record"]["same_head_workflow_slot"]["head"]="e"*40
    reject(lambda:w.validate_single_slot_frame(p,row,"BUILD_COMPARE",d,digest,a,digest),"wrong preflight tuple")
    d=copy.deepcopy(f);d["live_preflight_record"]["branch_prior_runs"]="4"
    reject(lambda:w.validate_single_slot_frame(p,row,"BUILD_COMPARE",d,digest,a,digest),"truthful numeric branch count")
    d=copy.deepcopy(a);d["allow_pinned_source_get"]=False
    reject(lambda:w.validate_single_slot_frame(p,row,"BUILD_COMPARE",f,digest,d,digest),"missing source scope")
    d=copy.deepcopy(a);d["recorded_epoch"]=now-901
    reject(lambda:w.validate_single_slot_frame(p,row,"BUILD_COMPARE",f,digest,d,digest),"stale genuine capsule")
    d=copy.deepcopy(f);d["actual_toolchain_receipt_sha256"]=digest
    reject(lambda:w.validate_single_slot_frame(p,row,"BUILD_COMPARE",d,digest,a,digest),"future toolchain cannot be invented")
    print("15/15 local synthetic seq1 route tests passed; no GET/run/approval/dispatch")
if __name__=="__main__":main()
