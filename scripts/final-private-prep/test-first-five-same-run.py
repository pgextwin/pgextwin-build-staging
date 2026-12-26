#!/usr/bin/env python3
"""Local-only fixed seq1-10 route tests; no network, genuine approval or dispatch."""
import base64,copy,importlib.util,json,pathlib,time
BASE=pathlib.Path(__file__).resolve().parent
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake");w=module("single-slot-final")
def need(ok,label):
    if not ok:raise AssertionError(label)
def reject(fn,label):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(label)
VERS={15:("15.20",376090444,21876),16:("16.16",378074150,21980),17:("17.12",386261230,22222),18:("18.7",389514203,22285),19:("19.0",68540492,4527)}
def fixture(slot):
    rt=q.route(slot);ver,size,count=VERS[rt["major"]]
    now=int(time.time());head="a"*40;dg="b"*64;repo=123
    path=".github/workflows/single-slot-final.yml";ref="refs/heads/candidate/final-296-v1";scope="build-final-"+rt["extension"].replace("_","-")+"-pg"+ver.replace(".","-")+"-private-compare-v1"
    win={"sha256":q.WIN_SHA,"bytes":1042625,"exeBytes":569344,"exeSha256":"d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46"}
    p={"sourceExtras":{"winflex":win},"workflowContract":{"requiredInputs":["extension","pg_slot","expected_commit","candidate_input_manifest_sha256","allow_local_private_inputs","allow_exact_declared_recipe","allow_build_only","allow_runtime_witness","allow_private_diagnostic_output","allow_edb_get","allow_source_get","allow_winflex_get","allow_prior_artifact","allow_public_output","sdk_preflight"]}}
    r={"slot_key":slot,"extension":rt["extension"],"kind":"BUILD_COMPARE","planned_scope":scope,"pg_version":ver,"pg_major":rt["major"],"selected_SDK_edge":False,
       "candidate_source":{"upstreamCommit":rt["source_commit"]},"sdk_expected":{"sha256":rt["sdk_sha256"],"bytes":size,"entryCount":count},"depends_on_provider_slots":[]}
    f={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":slot,"scope":scope,"mode":"BUILD_COMPARE","source_intake_mode":rt["mode"],
       "candidate_source_head":head,"effective_recipe_sha256":dg,"extension_upstream_commit":rt["source_commit"],
       "sdk":{"sha256":rt["sdk_sha256"],"bytes":size,"entry_count":count,"actual_intake_receipt_sha256":dg,"source":"PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET"},
       "actual_source_archive_or_checkout_receipt_sha256":dg,"actual_toolchain_receipt_sha256":None,"toolchain_observation":"MEASURE_ACTUAL_SELECTED_MSVC_IN_RUN","actual_notice_input_roster_sha256":dg,
       "host":{"windows_x64":True,"private_transport_receipt_sha256":None,"input_transport_mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT","approved_isolation_preflight_sha256":dg},
       "workflow":{"repository_visibility":"private","repository_id":repo,"repository":"pgextwin/private-prep","path":path,"ref":ref,"head":head,
                   "reviewed_workflow_git_blob":"c"*40,"reviewed_workflow_raw_sha256":dg,"verified_dispatch_input_names":["expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"],
                   "one_slot_no_matrix":True,"guards_independently_reviewed":True,"private_output_only":True,"no_formal_finalize_sign_release":True},
       "provider_inputs":[],"live_preflight_record":{"branch_head":head,"branch_ref":ref,"active_or_queued_runs":0,"branch_prior_runs":5,"same_head_workflow_slot_prior_runs":0,
                    "same_head_workflow_slot":{"head":head,"workflow":path,"slot":slot},"secrets":0,"variables":0,"environments":0,
                    "candidate_not_merged_to_main":True,"attempt":1,"guard_expected":True,"observed_epoch":now}}
    a={"schema":"pgextwin.final-candidate-private-approval/v1","scope":scope,"slot_key":slot,"mode":"BUILD_COMPARE","workflow_head":head,"workflow_ref":ref,
       "repository_id":repo,"candidate_input_manifest_sha256":dg,"approved":True,"attempt":1,"private_diagnostic_output_only":True,
       "no_formal_actions":True,"no_other_external_get_or_public_output":True,"recorded_epoch":now,"source_intake_mode":rt["mode"],
       "private_dispatch_inputs_only":True,"allow_pinned_get":True,"sdk_url":rt["sdk_url"],"sdk_sha256":rt["sdk_sha256"],
       "allow_pinned_source_get":True,"source_git_url":rt["source_url"],"source_commit":rt["source_commit"],"allow_pinned_winflex_get":rt["needsWinflex"]}
    if rt["needsWinflex"]:
        f["host"].update({"host_local_winflex_positive":True,"winflex_host_intake_receipt_sha256":dg,"winflex_archive_sha256":q.WIN_SHA,
                           "winflex_archive_bytes":1042625,"winflex_exe_sha256":win["exeSha256"],"winflex_exe_bytes":569344,"pg_tle_local_intake_wired":True})
        a.update({"winflex_url":q.WIN_URL,"winflex_sha256":q.WIN_SHA})
    return p,r,f,a,dg,rt
def exercise(slots):
    attempts=0
    for slot in slots:
        p,r,f,a,d,rt=fixture(slot)
        v=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)
        need(v["input_values"]["allow_source_get"] is True and v["input_values"]["allow_winflex_get"] is rt["needsWinflex"],"exact slot permissions");attempts+=1
        raw={n:base64.b64encode(b"{}").decode() for n in q.fields_for(slot)}
        need(set(q.read_files(q.canonical(raw).decode(),slot))==q.fields_for(slot),"exact slot receipt roster");attempts+=1
        bad=copy.deepcopy(a);bad["sdk_sha256"]="0"*64
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,bad,d),"cross SDK approval");attempts+=1
        bad=copy.deepcopy(f);bad["live_preflight_record"]["same_head_workflow_slot_prior_runs"]=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",bad,d,a,d),"same scope prior");attempts+=1
        bad=copy.deepcopy(a);bad["allow_pinned_winflex_get"]=not rt["needsWinflex"]
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,bad,d),"unneeded or missing WinFlex grant");attempts+=1
        if not rt["needsWinflex"]:
            raw["receipts/winflex.json"]="e30="
            reject(lambda:q.read_files(q.canonical(raw).decode(),slot),"unneeded RUM WinFlex receipt");attempts+=1
    reject(lambda:q.route("pg_tle|14"),"not fixed final-ten slot");attempts+=1
    return attempts
def main():
    need(q.FIXED_SLOTS==("pg_tle|17","rum|16","pg_tle|19","rum|19","pg_tle|15","pg_tle|16","pg_tle|18","rum|15","rum|17","rum|18"),"exact #592 first-ten order")
    need(all(q.route(s)["sequence"]==i for i,s in enumerate(q.FIXED_SLOTS,1)),"exact per-slot sequence")
    first=exercise(q.FIRST_SLOTS);nxt=exercise(q.NEXT_SLOTS)
    print(str(first)+"/"+str(first)+" existing first-five and "+str(nxt)+"/"+str(nxt)+" next-five local fixed-slot route fixtures passed; no GET, actual approval or dispatch")
if __name__=="__main__":main()
