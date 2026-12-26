#!/usr/bin/env python3
"""Private candidate's exact single-slot boundary; no automatic or formal operation.
The #592 seq1-10 and separately declared Q3C PG15-19 build_compare routes may
obtain their explicitly approved fixed Git source and SDK in the same Run.
WinFlex only for the locked pg_tle slots. Private raw receipt inputs arrive
through the dispatch event, never the candidate commit. Other slots retain the
existing local-only path.
"""
import argparse, hashlib, importlib.util, json, os, pathlib, re, shutil, stat, subprocess, sys, time, types, zipfile, io
BASE=pathlib.Path(__file__).resolve().parent; ROOT=BASE.parents[1]; META=ROOT/"metadata/final-private-prep"
SHA=re.compile(r"[0-9a-f]{64}\Z"); COMMIT=re.compile(r"[0-9a-f]{40}\Z")
class Hold(ValueError):pass
def need(ok,code):
    if not ok:raise Hold(code)
def hex64(x):return isinstance(x,str) and SHA.fullmatch(x) is not None
def hex40(x):return isinstance(x,str) and COMMIT.fullmatch(x) is not None
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def parse(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            need(k not in d,"DUPLICATE_JSON");d[k]=v
        return d
    def constant(_):raise Hold("NONFINITE_JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def local_read(p,limit=16*1024*1024):
    need(p.is_absolute(),"ABSOLUTE_LOCAL_INPUT_REQUIRED")
    for v in (p,*p.parents):
        s=v.lstat();need(not stat.S_ISLNK(s.st_mode) and not getattr(s,"st_file_attributes",0)&0x400,"LOCAL_REPARSE")
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and 0<a.st_size<=limit,"BOUNDED_LOCAL_FILE")
    def sig(v):return (v.st_dev,v.st_ino,v.st_mtime_ns,v.st_size)
    with p.open("rb") as b:
        need(sig(os.fstat(b.fileno()))==sig(a),"LOCAL_FILE_CHANGED");raw=b.read(limit+1)
        need(sig(os.fstat(b.fileno()))==sig(a),"LOCAL_FILE_CHANGED")
    need(len(raw)==a.st_size and sig(p.lstat())==sig(a),"LOCAL_FILE_CHANGED")
    return raw
def module(path):
    s=importlib.util.spec_from_file_location(path.stem,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
# Observational only: preserve the actual child's exit and the fixed marker
# from the private driver. Never copy arbitrary captured stdout or stderr.
def driver_failure_observation(done):
    out={"driverExitCode":done.returncode,"driverMarkerObserved":False}
    def marker(prefix):
        hits=[l[len(prefix):] for l in done.stdout.splitlines() if l.startswith(prefix)]
        if len(hits)!=1 or len(hits[0])>1024:return None
        try:return parse(hits[0])
        except (ValueError,TypeError,UnicodeError):return None
    def exitnum(x):return type(x) is int and -2147483648<=x<=4294967295 and x!=0
    d=marker(b"PGEXTWIN_DRIVER_FAILURE_V1 ")
    if (isinstance(d,dict) and set(d)=={"driverPhase","reason","exceptionType","errorId","scriptLine"} and
        type(d["driverPhase"]) is str and d["driverPhase"] in {"PRIVATE_CONTEXT","FRAME_AND_APPROVAL","OWNED_INPUTS","EXACT_SDK_VERSION","MATRIX_RESOLUTION","LICENSE_BYTES","LOCAL_TOOLCHAIN","Q3C_CONTROL","ADAPTER_PREPARATION","ADAPTER_EXECUTION","TOOL_STAGE_CLEANUP","PACKAGE_PLAN","PACKAGE_STAGE","UNSIGNED_ZIP","Q3C_SOURCE_JOIN","ADAPTER_REPORT","DRIVER_WORKSPACE_CLEANUP","DRIVER_READBACK"} and
        type(d["reason"]) is str and d["reason"] in {"PRIVATE_CONTEXT_REQUIRED","EXACT_HEAD_REQUIRED","SLOT_MODE_BINDING","APPROVAL_BINDING","SDK_OR_RECIPE_IDENTITY","HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE","SLOT_KEY","DEPENDENCY_RUNTIME_HOLD","OWNED_ONE_RUN_OUTPUT_REQUIRED","EXACT_LICENSE_REQUIRED","UPSTREAM_COMMIT","PGPORT_INTEGER","PGPORT_DYNAMIC_EXCLUSION","PG_SLOT_DECLARED_PORT","SDK_ACTUAL_VERSION","OWNED_FRESH_BUILD_ROOT","MATRIX_OUTPUT_REQUIRED","EXACT_MATRIX_ROW","HOLD_UNDECLARED_LOCAL_TOOLCHAIN_ROUTE","HOLD_WIN_FLEX_ORIGINAL_PROVISIONING","HOLD_REQUIRED_LOCAL_ORIGINAL_PROVISIONING","EXACT_PLLUA_LOCAL_LUA_REQUIRED","EXACT_PLPGSQL_CHECK_LOCAL_WHEELS_REQUIRED","Q3C_EXISTING_FRAME_CONTROL_LOCK_REQUIRED","CENTRAL_ADAPTER_FAILED","UNSIGNED_DIAGNOSTIC_ZIP_FAILED","Q3C_SAME_BUILD_SOURCE_JOIN_FAILED","ACTUAL_PG_TLE_RECIPE_REPORT_REQUIRED","ACTUAL_FIXED_SLOT_RECIPE_REPORT_REQUIRED","ACTUAL_HINT_BUILD_REPORT_REQUIRED","BUILD_WORKSPACE_CLEANUP_FAILED","UNCLASSIFIED_DRIVER_EXCEPTION"} and
        type(d["exceptionType"]) is str and d["exceptionType"] in {"RuntimeException","CmdletInvocationException","ActionPreferenceStopException","ParameterBindingException","CommandNotFoundException","ItemNotFoundException","IOException","UnauthorizedAccessException","InvalidOperationException","ArgumentException","FileNotFoundException","DirectoryNotFoundException","NativeCommandExitException","ParserError","ParseException","OTHER"} and
        type(d["errorId"]) is str and d["errorId"] in {"PRIVATE_CONTEXT_REQUIRED","EXACT_HEAD_REQUIRED","SLOT_MODE_BINDING","APPROVAL_BINDING","SDK_OR_RECIPE_IDENTITY","HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE","SLOT_KEY","DEPENDENCY_RUNTIME_HOLD","OWNED_ONE_RUN_OUTPUT_REQUIRED","EXACT_LICENSE_REQUIRED","UPSTREAM_COMMIT","PGPORT_INTEGER","PGPORT_DYNAMIC_EXCLUSION","PG_SLOT_DECLARED_PORT","SDK_ACTUAL_VERSION","OWNED_FRESH_BUILD_ROOT","MATRIX_OUTPUT_REQUIRED","EXACT_MATRIX_ROW","HOLD_UNDECLARED_LOCAL_TOOLCHAIN_ROUTE","HOLD_WIN_FLEX_ORIGINAL_PROVISIONING","HOLD_REQUIRED_LOCAL_ORIGINAL_PROVISIONING","EXACT_PLLUA_LOCAL_LUA_REQUIRED","EXACT_PLPGSQL_CHECK_LOCAL_WHEELS_REQUIRED","Q3C_EXISTING_FRAME_CONTROL_LOCK_REQUIRED","CENTRAL_ADAPTER_FAILED","UNSIGNED_DIAGNOSTIC_ZIP_FAILED","Q3C_SAME_BUILD_SOURCE_JOIN_FAILED","ACTUAL_PG_TLE_RECIPE_REPORT_REQUIRED","ACTUAL_FIXED_SLOT_RECIPE_REPORT_REQUIRED","ACTUAL_HINT_BUILD_REPORT_REQUIRED","BUILD_WORKSPACE_CLEANUP_FAILED","UNCLASSIFIED_DRIVER_EXCEPTION","PropertyNotFoundStrict","MethodNotFound","PropertyAssignmentException","ParameterBindingFailed","ParameterBindingValidationException","ParameterBindingException","CommandNotFoundException","NativeCommandExitException","RuntimeException","InvalidOperation","ItemNotFoundException","PathNotFound","PathNotFound,Microsoft.PowerShell.Commands.GetContentCommand","PathNotFound,Microsoft.PowerShell.Commands.ResolvePathCommand","PathNotFound,Microsoft.PowerShell.Commands.GetItemCommand","PathNotFound,Microsoft.PowerShell.Commands.RemoveItemCommand","OTHER"} and type(d["scriptLine"]) is int and 0<=d["scriptLine"]<=100000):
        out.update(d);out["driverMarkerObserved"]=True
    a=marker(b"PGEXTWIN_ADAPTER_FAILURE_V1 ")
    if isinstance(a,dict):
        keys=set(a)-{"pgTleAdapterDetailObserved","pgTleAdapterDetail","httpAdapterDetailObserved","httpAdapterDetail","httpAdapterParseObservation"}
        if keys=={"exceptionType"} and type(a["exceptionType"]) is str and a["exceptionType"] in {"ValueError","RuntimeError","FileNotFoundError","PermissionError","TimeoutExpired","OSError","UnicodeError","UnicodeDecodeError","OTHER"}:
            out["adapterFailure"]={"exceptionType":a["exceptionType"]}
        elif keys in ({"adapterExitCode"},{"adapterExitCode","nativeStage","nativeExitCode"}) and exitnum(a["adapterExitCode"]):
            if keys=={"adapterExitCode"}:
                out["adapterFailure"]={"adapterExitCode":a["adapterExitCode"]}
            elif type(a["nativeStage"]) is str and a["nativeStage"] in {"PG_VERSION","PATCH_EXACT","PATCH_SOURCE_VERIFY","WINFLEX_GENERATE","MSVC_COMPILE","MSVC_LINK","DLL_EXPORTS","DLL_HEADERS","DLL_IMPORTS","POSTGRES_EXPORTS"} and exitnum(a["nativeExitCode"]):
                out["adapterFailure"]={"adapterExitCode":a["adapterExitCode"],"nativeStage":a["nativeStage"],"nativeExitCode":a["nativeExitCode"]}
        if "adapterFailure" in out and "adapterExitCode" in out["adapterFailure"] and "pgTleAdapterDetailObserved" in a:
            out["adapterFailure"]["pgTleAdapterDetailObserved"]=False
            if a["pgTleAdapterDetailObserved"] is True:
                try:inner=module(ROOT/"build/scripts/pg-tle-failure-observation.py").detail(a.get("pgTleAdapterDetail"))
                except (ImportError,OSError,ValueError,TypeError):inner=None
                if inner is not None:
                    out["adapterFailure"].update(pgTleAdapterDetailObserved=True,pgTleAdapterDetail=inner)
        if "adapterFailure" in out and "adapterExitCode" in out["adapterFailure"] and "httpAdapterDetailObserved" in a:
            out["adapterFailure"]["httpAdapterDetailObserved"]=False
            try:
                h=module(ROOT/"build/scripts/http-failure-observation.py")
                parse_status=a.get("httpAdapterParseObservation")
                if type(parse_status) is str and parse_status in h.PARSE_STATUS:
                    out["adapterFailure"]["httpAdapterParseObservation"]=parse_status
                if a["httpAdapterDetailObserved"] is True:
                    inner=h.detail(a.get("httpAdapterDetail"))
                    if inner is not None:
                        out["adapterFailure"].update(httpAdapterDetailObserved=True,httpAdapterDetail=inner)
            except (ImportError,OSError,ValueError,TypeError):pass
    return out

def fixed_plan():
    raw=(META/"slot-plan.json").read_bytes()
    need(len(raw)==308663 and sha(raw)=="bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa"
         and blob(raw)=="829a4e2331f26d4f00a71cef145713c5495e11e5","EXACT_REVIEWED_592_PLAN")
    h=BASE/"reviewed/prepare-final-candidate-frame.py"
    need(blob(h.read_bytes())=="b9c929b9e535e51f2d10bccafa51b24d6048685c","EXACT_REVIEWED_592_HELPER")
    p=parse(raw);module(h).validate_plan(p);return p

# Existing #592 frame semantics, with ONLY the owner-directed private candidate
# route/ref and new four workflow-input names changed. No virtual approval or
# workflow/ref rewrite; compare the actual private frame and actual raw approval.
def validate_single_slot_frame(p,row,mode,m,msha,approval,approval_sha):
    # This tool validates an explicit review worksheet; a final live GitHub/host
    # preflight is by Muse, not inferred from local JSON. Nothing is dispatched.
    scope=row["planned_scope"] if mode=="BUILD_COMPARE" or row["kind"]=="BRIDGE_WITNESS" else row["planned_runtime_scope"]
    runtime=(mode!="BUILD_COMPARE")
    q1_mod=module(BASE/"seq1-same-run-intake.py")
    fixed_same_run=(row["slot_key"] in q1_mod.SAME_RUN_SLOTS and not runtime)
    q3c_same_run=(row["extension"]=="q3c" and not runtime)
    record_runtime=(row["slot_key"] in ("pgfr_record|16","pgfr_record|15","pgfr_record|17","pgfr_record|18") and mode=="BOUNDED_RUNTIME_WITNESS")
    analyze_runtime=(row["slot_key"] in ("pgfr_analyze|16","pgfr_analyze|15","pgfr_analyze|17","pgfr_analyze|18") and mode=="BRIDGE_WITNESS")
    timeseries_runtime=(row["slot_key"] in ("timeseries|16","timeseries|15","timeseries|17","timeseries|18") and mode=="BRIDGE_WITNESS")
    roaring_runtime=(row["slot_key"] in ("roaringbitmap|16","roaringbitmap|15","roaringbitmap|17","roaringbitmap|18","roaringbitmap|19") and mode=="BOUNDED_RUNTIME_WITNESS")
    plpgsql_http_runtime=(row["slot_key"] in ("plpgsql_check|15","plpgsql_check|16","plpgsql_check|17","plpgsql_check|18","plpgsql_check|19","http|15","http|17","http|18","http|19") and mode=="BOUNDED_RUNTIME_WITNESS")
    ph_rt=module(BASE/"plpgsql-http-runtime-inputs.py") if plpgsql_http_runtime else None
    roaring=module(BASE/"roaring-runtime-inputs.py") if roaring_runtime else None
    ts=module(BASE/"timeseries-inputs.py") if timeseries_runtime else None
    same_run=(fixed_same_run or q3c_same_run or record_runtime or analyze_runtime or timeseries_runtime or roaring_runtime or plpgsql_http_runtime)
    q1=q1_mod if fixed_same_run or record_runtime or analyze_runtime else None
    q3=module(BASE/"q3c-same-run-intake.py") if q3c_same_run else None
    if roaring_runtime:need(m.get("source_intake_mode")==roaring.contract(ROOT,row["slot_key"])["intake"] and roaring.approved(ROOT,row["slot_key"],approval,m["actual_final_package"]),"EXACT_ROARING_RUNTIME_ARTIFACT_SCOPE")
    if plpgsql_http_runtime:need(m.get("source_intake_mode")==ph_rt.contract(ROOT,row["slot_key"])["intake"] and ph_rt.approved(ROOT,row["slot_key"],approval,m["actual_final_package"]),"EXACT_PLPGSQL_HTTP_RUNTIME_ARTIFACT_SCOPE")
    if timeseries_runtime:
        need(m.get("source_intake_mode")==ts.contract(ROOT,row["slot_key"])["intake"] and ts.approved(ROOT,row["slot_key"],approval,m["provider_inputs"]),"EXACT_TIMESERIES_SOURCE_AND_PROVIDER_SCOPE")
    if fixed_same_run:need(m.get("source_intake_mode")==q1.route(row["slot_key"])["mode"] and q1.approved(approval,row["slot_key"]),"EXPLICIT_FIXED_SLOT_SOURCE_TOOL_SCOPE")
    if record_runtime:need(m.get("source_intake_mode")==f"SAME_RUN_PINNED_RECORD{row['pg_major']}_AND_CRON_ARTIFACTS_RUNTIME" and approval.get("source_intake_mode")==m.get("source_intake_mode") and approval.get("allow_pinned_source_get") is False and approval.get("allow_pinned_winflex_get") is False and approval.get("source_git_url") is None and approval.get("winflex_url") is None,"EXPLICIT_RECORD_RUNTIME_NO_SOURCE_OR_WINFLEX_GET")
    if analyze_runtime:
        rt=q1.bridge_helper().route(row["slot_key"])
        need(m.get("source_intake_mode")==rt["mode"]==approval.get("source_intake_mode") and approval.get("allow_pinned_source_get") is True and approval.get("source_git_url")==rt["source_url"] and approval.get("source_commit")==rt["source_commit"] and approval.get("allow_pinned_winflex_get") is False and approval.get("winflex_url") is None,"EXACT_ANALYZE_SOURCE_SCOPE")
    if q3c_same_run:need(m.get("source_intake_mode")==q3.MODE and q3.approved(approval,row["pg_major"],row["sdk_expected"]["sha256"]) and hex64(m.get("q3c_control_lock_sha256")),"EXPLICIT_Q3C_SOURCE_CONTROL_SCOPE")
    need(m["schema"]=="pgextwin.final-candidate-private-frame/v1" and m["slot_key"]==row["slot_key"] and
         m["scope"]==scope and m["mode"]==mode,"explicit slot/scope/mode")
    need(hex40(m["candidate_source_head"]) and hex64(m["effective_recipe_sha256"]) and
         m["extension_upstream_commit"]==row["candidate_source"]["upstreamCommit"],"actual final private source/recipe")
    sdk=m["sdk"]
    e=row["sdk_expected"]
    need(sdk["sha256"]==e["sha256"] and sdk["bytes"]==e["bytes"] and sdk["entry_count"]==e["entryCount"]
         and hex64(sdk["actual_intake_receipt_sha256"]) and sdk["source"]==("PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET" if same_run else "AUTHORIZED_PRIVATE_LOCAL_ORIGINAL"),
         "actual same-major whole SDK verification")
    if row["selected_SDK_edge"]:
        need(sdk["selected_member_roster_sha256"]==e["selectedPgfrMemberRosterSha256"] and
             sdk["selected_member_count"]==e["selectedPgfrMemberCount"],"selected SDK actual member roster")
    # Seq11 has no retained source archive or earlier actual checkout. Its
    # separately named planned descriptor is bound here; real Git tree bytes
    # are observed by the explicitly approved same-Run acquisition below.
    bridge_planned=analyze_runtime or timeseries_runtime or (fixed_same_run and row["slot_key"] in q1.BRIDGE_SOURCE_SLOTS)
    source_binding=(m["actual_source_archive_or_checkout_receipt_sha256"] is None and hex64(m.get("planned_source_descriptor_sha256"))) if bridge_planned else hex64(m["actual_source_archive_or_checkout_receipt_sha256"])
    need(source_binding and
         (m["actual_toolchain_receipt_sha256"] is None and m.get("toolchain_observation")==("NO_COMPILER_RUNTIME_WITNESS" if record_runtime or analyze_runtime or timeseries_runtime or roaring_runtime or plpgsql_http_runtime else "MEASURE_ACTUAL_SELECTED_MSVC_IN_RUN") if same_run else hex64(m["actual_toolchain_receipt_sha256"])) and hex64(m["actual_notice_input_roster_sha256"]),
         "actual source/toolchain/notice inputs")
    host=m["host"];wf=m["workflow"]
    need(host["windows_x64"] is True and (host["private_transport_receipt_sha256"] is None and host.get("input_transport_mode")=="PRIVATE_WORKFLOW_DISPATCH_EVENT" if same_run else hex64(host["private_transport_receipt_sha256"])) and
         hex64(host["approved_isolation_preflight_sha256"]),"Windows trust/transport still HOLD")
    if q3c_same_run:
        need(host.get("winflex_required") is False and host.get("q3c_corresponding_source_wired") is True,"q3c corresponding-source wiring required")
    elif not record_runtime and not analyze_runtime and not timeseries_runtime and not roaring_runtime and not plpgsql_http_runtime and (not fixed_same_run or q1.route(row["slot_key"])["needsWinflex"]):
        need(host["host_local_winflex_positive"] is True and hex64(host["winflex_host_intake_receipt_sha256"]),"actual host WinFlex receipt")
        win=p["sourceExtras"]["winflex"]
        need(host["winflex_archive_sha256"]==win["sha256"] and host["winflex_archive_bytes"]==win["bytes"] and
             host["winflex_exe_sha256"]==win["exeSha256"] and host["winflex_exe_bytes"]==win["exeBytes"],"actual host WinFlex identity")
    if fixed_same_run and row["slot_key"] in q1.PLLUA_SLOTS:q1.pllua_helper().frame_lua(m,row["slot_key"])
    if row["extension"]=="pg_tle":
        need(host["pg_tle_local_intake_wired"] is True,"pg_tle local intake not wired")
    if row["extension"]=="pg_hint_plan":
        if fixed_same_run and row["slot_key"] in q1.HINT_EARLY_SLOTS:q1.hint_early_helper().frame_core(m,row["slot_key"])
        else:need(host["hint_separate_local_intake_wired"] is True and host["hint_flex_version_expected"]=="2.6.4","hint local intake not wired")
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
    need(wf["path"]==".github/workflows/single-slot-final.yml" and wf["ref"]=="refs/heads/candidate/final-296-v1" and
         hex40(wf["head"]) and hex40(wf["reviewed_workflow_git_blob"]) and
         hex64(wf["reviewed_workflow_raw_sha256"]) and set(wf["verified_dispatch_input_names"])=={"expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"} and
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
    record_build=fixed_same_run and row["slot_key"] in q1.RECORD_SLOTS
    if record_build or record_runtime:
        provider=providers["pg_cron|"+str(row["pg_major"])]
        need(hex64(m.get("actual_provider_descriptor_sha256")) and m["actual_provider_descriptor_sha256"]==q1.sha(q1.canonical(provider)+b"\n") and q1.bridge_helper().approved_provider_get(approval,provider),"EXPLICIT_FIXED_CRON_PROVIDER_ARTIFACT_SCOPE")
    if analyze_runtime:
        provider=providers["pg_cron|"+str(row["pg_major"])];record=m["actual_record_output"]
        h=q1.bridge_helper()
        need(providers["pgfr_record|"+str(row["pg_major"])]==h.analyze_record_provider_projection(record,row["slot_key"]) and m.get("actual_provider_descriptor_sha256")==q1.sha(q1.canonical(provider)+b"\n") and m.get("actual_record_output_descriptor_sha256")==q1.sha(q1.canonical(record)+b"\n") and h.approved_provider_get(approval,provider) and h.approved_record_get(approval,record) and m.get("actual_final_package") is None,"EXACT_ANALYZE_PROVIDER_ARTIFACT_SCOPES_AND_OWN_PLAN")
    elif timeseries_runtime:
        need(m.get("actual_final_package") is None and m.get("timeseries_provider_descriptor_sha256")==[ts.sha(ts.packet(d)) for d in m["provider_inputs"]],"EXACT_TIMESERIES_PROVIDER_DESCRIPTORS_AND_OWN_PLAN")
    elif runtime:
        out=m["actual_final_package"]
        need(hex64(out["actual_inner_sha256"]) and hex64(out["actual_install_roster_sha256"]) and
             hex64(out["actual_producer_readback_sha256"]) and hex64(out["true_producer_approval_rehash"]) and
             out["privately_preserved"] is True,"final package producer/approval before runtime")
        if roaring_runtime:need(m.get("actual_roaring_output_descriptor_sha256")==roaring.sha(roaring.packet(out)) and roaring.approved(ROOT,row["slot_key"],approval,out),"EXPLICIT_ROARING_OWN_ARTIFACT_RUNTIME_SCOPE")
        if plpgsql_http_runtime:need(m.get("actual_package_output_descriptor_sha256")==ph_rt.sha(ph_rt.packet(out)) and ph_rt.approved(ROOT,row["slot_key"],approval,out),"EXPLICIT_PLPGSQL_HTTP_OWN_ARTIFACT_RUNTIME_SCOPE")
        if record_runtime:
            need(hex64(m.get("actual_record_output_descriptor_sha256")) and m["actual_record_output_descriptor_sha256"]==q1.sha(q1.canonical(out)+b"\n") and q1.bridge_helper().approved_record_get(approval,out),"EXPLICIT_RECORD_OWN_ARTIFACT_RUNTIME_SCOPE")
    pre=m["live_preflight_record"]
    slot_run_count=(type(pre["same_head_workflow_slot_prior_runs"]) is int and pre["same_head_workflow_slot_prior_runs"]>=0 and type(pre.get("same_head_workflow_slot_mode_prior_runs")) is int and pre["same_head_workflow_slot_mode_prior_runs"]==0 and pre.get("same_head_workflow_slot_mode")=={"head":wf["head"],"workflow":wf["path"],"slot":row["slot_key"],"mode":"runtime_witness"} and (out["producer_head"]!=wf["head"] or pre["same_head_workflow_slot_prior_runs"]>=1)) if record_runtime else (type(pre["same_head_workflow_slot_prior_runs"]) is int and pre["same_head_workflow_slot_prior_runs"]==0)
    need(pre["branch_head"]==wf["head"] and pre["branch_ref"]==wf["ref"] and
         pre["active_or_queued_runs"]==0 and type(pre["branch_prior_runs"]) is int and pre["branch_prior_runs"]>=0 and slot_run_count and
         pre["same_head_workflow_slot"]=={"head":wf["head"],"workflow":wf["path"],"slot":row["slot_key"]} and
         pre["secrets"]==pre["variables"]==pre["environments"]==0 and pre["candidate_not_merged_to_main"] is True and
         pre["attempt"]==1 and pre["guard_expected"] is True,"live preflight not confirmed")
    now=int(time.time());epoch=approval["recorded_epoch"]
    need(type(epoch) is int and -60<=now-epoch<=900 and
         type(pre["observed_epoch"]) is int and -60<=now-pre["observed_epoch"]<=900,"stale preflight/approval")
    need(approval["schema"]=="pgextwin.final-candidate-private-approval/v1" and
         approval["scope"]==scope and approval["slot_key"]==row["slot_key"] and approval["mode"]==mode and
         approval["workflow_head"]==wf["head"] and approval["workflow_ref"]==wf["ref"] and
         approval["repository_id"]==wf["repository_id"] and approval["candidate_input_manifest_sha256"]==msha and
         approval["approved"] is True and approval["attempt"]==1 and
         (q1.approved(approval,row["slot_key"]) if fixed_same_run else (q3.approved(approval,row["pg_major"],e["sha256"]) if q3c_same_run else (approval.get("private_dispatch_inputs_only") is True if record_runtime or analyze_runtime or timeseries_runtime or roaring_runtime or plpgsql_http_runtime else approval["local_private_inputs_only"] is True))) and approval["private_diagnostic_output_only"] is True and
         approval["allow_pinned_get"] is True and approval["no_other_external_get_or_public_output"] is True and approval["no_formal_actions"] is True,
         "genuine fresh private owner approval absent/mismatched")
    x={"extension":scope,"pg_slot":"pg"+row["pg_version"].replace(".","-"),"expected_commit":wf["head"],
       "candidate_input_manifest_sha256":msha,"allow_local_private_inputs":True,"allow_exact_declared_recipe":True,
       "allow_build_only":not runtime,"allow_runtime_witness":runtime,"allow_private_diagnostic_output":True,
       "allow_edb_get":True,"allow_source_get":same_run and not record_runtime and not roaring_runtime and not plpgsql_http_runtime,"allow_winflex_get":fixed_same_run and q1.route(row["slot_key"])["needsWinflex"],"allow_prior_artifact":record_build or record_runtime or analyze_runtime or timeseries_runtime or roaring_runtime or plpgsql_http_runtime,
       "allow_public_output":False,"sdk_preflight":f"v1:{scope}:{wf['head']}:{epoch}:{approval_sha}:{sdk['sha256']}"}
    need(set(x)==set(p["workflowContract"]["requiredInputs"]),"existing semantic input vocabulary")
    return {"status":"APPROVAL_BOUND_PRIVATE_SINGLE_SLOT_WORKSHEET_NOT_EXECUTED","slot_key":row["slot_key"],"workflow":wf["path"],
            "repository":wf["repository"],"ref":wf["ref"],"input_values":x,"genuine_local_approval_file_sha256":approval_sha,
            "actualDispatchPerformed":False,"formalBindingCount":0}


def exact_numeric_frame(frame,approval,row,c):
    e=row["sdk_expected"];s=frame["sdk"];pre=frame["live_preflight_record"];w=frame["workflow"]
    for v,x in [(s["bytes"],e["bytes"]),(s["entry_count"],e["entryCount"]),(w["repository_id"],c["id"]),
                (approval["repository_id"],c["id"]),(approval["attempt"],1),(pre["attempt"],1)]:
        need(type(v) is int and v==x,"EXACT_INTEGER_IDENTITY")
    need(type(pre["branch_prior_runs"]) is int and pre["branch_prior_runs"]>=0,"ACTUAL_BRANCH_RUN_COUNT")
    record_runtime=frame["slot_key"] in ("pgfr_record|16","pgfr_record|15","pgfr_record|17","pgfr_record|18") and frame["mode"]=="BOUNDED_RUNTIME_WITNESS"
    counters=("active_or_queued_runs","same_head_workflow_slot_mode_prior_runs","secrets","variables","environments") if record_runtime else ("active_or_queued_runs","same_head_workflow_slot_prior_runs","secrets","variables","environments")
    for n in counters:need(type(pre[n]) is int and pre[n]==0,"EXACT_LIVE_ZERO_COUNT")
    if row["selected_SDK_edge"]:
        need(type(s["selected_member_count"]) is int and s["selected_member_count"]==e["selectedPgfrMemberCount"],"EXACT_SELECTED_MEMBERS")
def frame_inputs(c,row,mode,plan,args,input_dir):
    frame_path=input_dir/"private-frame.json";approval_path=input_dir/"approval.json"
    fr=local_read(frame_path);ar=local_read(approval_path);m=parse(fr);a=parse(ar)
    h=module(BASE/"host-intake-9.py");_,_,_,specs=h.contract();sdk_spec=specs["sdk:"+str(row["pg_major"])]
    need(args.allow_pinned_get=="true" and a["allow_pinned_get"] is True and a["sdk_url"]==h.SDK_ORIGINS[row["pg_major"]] and
         a["sdk_sha256"]==sdk_spec["sha256"] and a["no_other_external_get_or_public_output"] is True,"EXACT_OWNER_APPROVED_SDK_GET_ONLY")
    q1_mod=module(BASE/"seq1-same-run-intake.py")
    fixed_same_run=(row["slot_key"] in q1_mod.SAME_RUN_SLOTS and mode=="BUILD_COMPARE")
    q3c_same_run=(row["extension"]=="q3c" and mode=="BUILD_COMPARE")
    same_run=(fixed_same_run or q3c_same_run)
    q1=q1_mod if fixed_same_run else None
    q3=module(BASE/"q3c-same-run-intake.py") if q3c_same_run else None
    if fixed_same_run:need(q1.approved(a,row["slot_key"]),"EXPLICIT_FIXED_SLOT_SOURCE_TOOL_SCOPE")
    if q3c_same_run:need(q3.approved(a,row["pg_major"],sdk_spec["sha256"]),"EXPLICIT_Q3C_SOURCE_CONTROL_SCOPE")
    wf=m["workflow"];need(wf["repository"]==c["repo"] and wf["repository_id"]==c["id"] and
                         wf["ref"]==c["ref"] and wf["head"]==c["head"],"REAL_CANDIDATE_WORKFLOW_IDENTITY")
    exact_numeric_frame(m,a,row,c)
    workflow=ROOT/".github/workflows/single-slot-final.yml";wr=workflow.read_bytes()
    need(blob(wr)==wf["reviewed_workflow_git_blob"] and sha(wr)==wf["reviewed_workflow_raw_sha256"],"ACTUAL_REVIEWED_WORKFLOW_BYTES")
    q=validate_single_slot_frame(plan,row,mode,m,sha(fr),a,sha(ar))
    need(q["input_values"]["sdk_preflight"]==args.sdk_preflight,"EXACT_GENUINE_SINGLE_SLOT_CAPSULE")
    # Every bound raw receipt must be supplied; a pointer alone is not an original.
    hs=m["host"];refs={"source":m["planned_source_descriptor_sha256"] if fixed_same_run and row["slot_key"] in q1.BRIDGE_SOURCE_SLOTS else m["actual_source_archive_or_checkout_receipt_sha256"],
       "toolchain":m["actual_toolchain_receipt_sha256"],"transport":hs["private_transport_receipt_sha256"],
       "isolation":hs["approved_isolation_preflight_sha256"],"sdk":m["sdk"]["actual_intake_receipt_sha256"]}
    if not q3c_same_run and (not fixed_same_run or q1.route(row["slot_key"])["needsWinflex"]):refs["winflex"]=hs["winflex_host_intake_receipt_sha256"]
    if same_run:
        refs.pop("toolchain");refs.pop("transport") # future observations, never invented before dispatch
        refs["notice"]=m["actual_notice_input_roster_sha256"]
    if fixed_same_run and row["slot_key"] in q1.RECORD_SLOTS:
        provider=m["provider_inputs"][0]
        refs.update(provider=m["actual_provider_descriptor_sha256"],**{"producer-frame":provider["producer_frame_sha256"],"producer-approval":provider["true_producer_approval_rehash"]})
    if row["extension"]=="http" and mode=="BUILD_COMPARE":refs["curl"]=m["curl_source"]["receipt_sha256"]
    if fixed_same_run and row["slot_key"] in q1.HINT_EARLY_SLOTS:refs["pg-core"]=m["pg_core_source"]["receipt_sha256"]
    for n,d in refs.items():
        raw=local_read(input_dir/"receipts"/(n+".json"));need(sha(raw)==d,"ACTUAL_BOUND_INPUT_RECEIPT_BYTES")
        if n=="isolation":
            try:o=parse(raw)
            except (ValueError,TypeError,UnicodeError):o={}
            if isinstance(o,dict):
                need(o.get("rehearsalOnly") is not True and o.get("schema") not in
                      ("pgextwin.pgport-smoke-guard-validator-summary/v1","pgextwin.pgport-smoke-guard-validator-details/v1") and
                      o.get("verdict") not in ("PASS_STATIC_CANDIDATE","REJECT_DYNAMIC_EXCLUSION_RANGE","INVALID_PORT_RANGE") and
                      o.get("status") not in ("REHEARSAL_CANDIDATE_ONLY_NOT_RESERVED","HOLD_NO_ELIGIBLE_DECLARED_PG_PORT"),
                      "STATIC_REHEARSAL_IS_NOT_ACTUAL_ISOLATION")
    if fixed_same_run:
        q1.source_reference(ROOT,parse(local_read(input_dir/"receipts/source.json")),row["slot_key"])
        q1.notice_reference(ROOT,parse(local_read(input_dir/"receipts/source.json")),parse(local_read(input_dir/"receipts/notice.json")),row["slot_key"])
        q1.observed_isolation(parse(local_read(input_dir/"receipts/isolation.json")))
        q1.prior_host_receipt(parse(local_read(input_dir/"receipts/sdk.json")),"sdk:"+str(row["pg_major"]))
        if row["slot_key"] in q1.RECORD_SLOTS:
            raw_provider=local_read(input_dir/"receipts/provider.json")
            need(parse(raw_provider)==m["provider_inputs"][0] and raw_provider==q1.canonical(m["provider_inputs"][0])+b"\n","ACTUAL_PROVIDER_DESCRIPTOR_BINDING")
            q1.bridge_helper().verify_provider_descriptor_inputs(parse(raw_provider),local_read(input_dir/"receipts/producer-frame.json"),local_read(input_dir/"receipts/producer-approval.json"),row["slot_key"])
        if row["slot_key"] in q1.HINT_EARLY_SLOTS:q1.hint_early_helper().prior_core_receipt(parse(local_read(input_dir/"receipts/pg-core.json")),row["slot_key"])
        if row["slot_key"] in q1.HTTP_SLOTS:
            q1.curl_receipt(parse(local_read(input_dir/"receipts/curl.json")))
            need(m["curl_source"]["bytes"]==q1.bridge_helper().CURL_BYTES,"EXACT_CURL_ARCHIVE_FRAME_SIZE")
        if q1.route(row["slot_key"])["needsWinflex"]:q1.prior_host_receipt(parse(local_read(input_dir/"receipts/winflex.json")),"winflex")
    if q3c_same_run:
        lock_raw=local_read(input_dir/"q3c-control-lock.json")
        need(sha(lock_raw)==m["q3c_control_lock_sha256"],"Q3C_CONTROL_LOCK_SHA_MISMATCH")
        q3.verify_control_lock(ROOT,lock_raw,c["head"])
        src_obj=parse(local_read(input_dir/"receipts/source.json"))
        q3.source_reference(ROOT,src_obj)
        q3.notice_reference(ROOT,src_obj,parse(local_read(input_dir/"receipts/notice.json")),row["slot_key"],c["head"])
        q3.observed_isolation(parse(local_read(input_dir/"receipts/isolation.json")))
        q3.prior_host_receipt(parse(local_read(input_dir/"receipts/sdk.json")),"sdk:"+str(row["pg_major"]))
    return frame_path,approval_path,q,m,sha(fr),sha(ar),parse(local_read(input_dir/"receipts/sdk.json"))

def recipe_row(row,m):
    p=META/"effective-recipes.json";data=parse(local_read(p))
    need(data["schema"]=="pgextwin.private-prep-candidate-effective-recipe/v1" and len(data["slots"])==296 and
         len({r["slot_key"] for r in data["slots"]})==296,"EXACT_CANDIDATE_RECIPE_ROSTER")
    x=next(r for r in data["slots"] if r["slot_key"]==row["slot_key"])
    need(x["pg_major"]==row["pg_major"] and x["pg_version"]==row["pg_version"] and x["extension"]==row["extension"] and
         x["upstream_commit"]==row["candidate_source"]["upstreamCommit"] and
         x["expected_sdk_sha256"]==row["sdk_expected"]["sha256"] and x["expected_sdk_bytes"]==row["sdk_expected"]["bytes"] and
         x["effective_recipe_sha256"]==m["effective_recipe_sha256"] and hex64(x["effective_recipe_sha256"]),
         "ACTUAL_CANDIDATE_RECIPE_IDENTITY")
    return x

def verify_driver_output(c,row,mode,m,fh,ah,driver_out,internal_analyze=False,internal_timeseries=False):
    # One bounded actual diagnostic receipt and one unsigned inner package only.
    need({p.name for p in driver_out.iterdir()}=={"readback.json","unsigned-inner.zip"},"EXACT_DIAGNOSTIC_OUTPUT_ROSTER")
    rb=local_read(driver_out/"readback.json",4*1024*1024);d=parse(rb)
    need(d["repo"]==c["repo"] and d["ref"]==c["ref"] and d["commit"]==c["head"] and d["run"]==c["run"] and
         type(d["attempt"]) is int and d["attempt"]==1 and d["slot"]==row["slot_key"] and d["mode"]==mode and
         d["scope"]==(row["planned_scope"] if mode=="BUILD_COMPARE" or row["kind"]=="BRIDGE_WITNESS" else row["planned_runtime_scope"]) and
         type(d["formalBindingCount"]) is int and d["formalBindingCount"]==0 and
         d["driverWorkspaceRemoved"] is True and d["workspaceRemoved"] is False and all(d[k] is True for k in ("taskRemoved","egressRulesRemoved")),"ACTUAL_DIAGNOSTIC_READBACK_IDENTITY")
    s=d["stage"];r=d["result"];p=s["preflight"]
    need(s["candidateInputManifestSha256"]==fh and p["approvalRecordSha256"]==ah and
         s["effectiveRecipeSha256"]==m["effective_recipe_sha256"] and
         s["sdkSha256"]==m["sdk"]["sha256"] and r["cleanupSafe"] is True and
         r["normalServerStopOrNotStarted"] is True,"ACTUAL_READBACK_SCOPE_PROVENANCE")
    if internal_analyze:need(mode=="BRIDGE_WITNESS" and row["slot_key"] in ("pgfr_analyze|16","pgfr_analyze|15","pgfr_analyze|17","pgfr_analyze|18"),"EXACT_INTERNAL_ANALYZE_MATERIALIZATION")
    if internal_timeseries:need(mode=="BRIDGE_WITNESS" and row["slot_key"] in ("timeseries|16","timeseries|15","timeseries|17","timeseries|18"),"EXACT_INTERNAL_TIMESERIES_MATERIALIZATION")
    if mode=="BUILD_COMPARE" or internal_analyze or internal_timeseries:
        need(d["schema"]=="pgextwin.final-private-build-readback/v1" and
             r["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and r["runtimeExecuted"] is False and
             type(r["buildExit"]) is int and r["buildExit"]==0,"BUILD_ONLY_RESULT")
    else:
        need(r["runtimeExecuted"] is True and isinstance(r["status"],str) and r["status"].startswith("PASS_"),"ACTUAL_RUNTIME_WITNESS_REQUIRED")
    raw=local_read(driver_out/"unsigned-inner.zip",512*1024*1024)
    need(s["packageSha256"]==sha(raw) and type(s["packageBytes"]) is int and s["packageBytes"]==len(raw),"ACTUAL_UNSIGNED_PACKAGE_BYTES")
    # Reject known source/SDK original basenames and any unexpected transport
    # archive. Deliberate Q3C corresponding source is a declared package member,
    # not a raw host original; actual declaration/NOTICE checks belong to driver.
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries=z.infolist();names=[]
        need(0<len(entries)<=32768 and sum(x.file_size for x in entries)<=1024*1024*1024,"BOUNDED_INNER_PACKAGE")
        for e in entries:
            n=e.filename.rstrip("/");parts=n.split("/")
            need(n and all(v and v not in (".","..") and not v.endswith(("."," ")) for v in parts) and
                 not any(v in n for v in '\\:*?"<>|\0') and not e.flag_bits&1,"INNER_PACKAGE_MEMBER_PATH")
            need(not re.search(r"(?:postgresql-[0-9.]+-4-windows-x64-binaries\.zip|win_flex_bison-2\.5\.24\.zip|postgresql-[0-9.]+\.tar\.bz2|curl-8\.24\.0\.tar\.gz)$",n,re.I),"HOST_ORIGINAL_NOT_ARTIFACT_MEMBER")
            names.append(n.casefold())
        need(len(names)==len(set(names)) and z.testzip() is None,"INNER_PACKAGE_ROSTER_CRC")
    return rb,raw

def main():
    a=argparse.ArgumentParser()
    for n in ("expected-commit","slot","mode","sdk-preflight","allow-pinned-get"):a.add_argument("--"+n,required=True)
    args=a.parse_args()
    out=None;work=None;context=None;driver_started=False;driver_failure=None;outer_cleanup={};phase="PRIVATE_CONTEXT";fixed_same_run=False;q3c_same_run=False;win=None
    try:
        context=module(BASE/"private-context.py").context(args.expected_commit)
        c=context;out=c["temp"]/("pgextwin-single-slot-final-"+c["run"]);out.mkdir(exist_ok=False)
        plan=fixed_plan();rows=[r for r in plan["actions"] if r["slot_key"]==args.slot]
        q3=module(BASE/"q3c-same-run-intake.py")
        n61=module(BASE/"notice-61-inputs.py")
        if len(rows)==1:
            row=rows[0]
        elif args.slot in q3.SLOTS:
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=q3.slot_row(plan,host_specs,args.slot)
        elif args.slot in ("plpgsql_check|15","plpgsql_check|16","plpgsql_check|17","plpgsql_check|18","plpgsql_check|19"):
            need(args.mode in ("build_compare","runtime_witness"),"EXACT_PLPGSQL_CHECK_DIAGNOSTIC_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"plpgsql-http-runtime-inputs.py").slot_row(plan,host_specs,args.slot) if args.mode=="runtime_witness" else module(BASE/"plpgsql-check-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"statviz-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_STATVIZ_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"statviz-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"dbms-metadata-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_DBMS_METADATA_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"dbms-metadata-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"permissions-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PERMISSIONS_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"permissions-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"track-settings-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_TRACK_SETTINGS_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"track-settings-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"faceting-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_FACETING_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"faceting-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"index-advisor-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_INDEX_ADVISOR_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"index-advisor-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"jobmon-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_JOBMON_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"jobmon-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"plan-filter-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PLAN_FILTER_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"plan-filter-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"failover-slots-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_FAILOVER_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"failover-slots-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"bigm-ordinary-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_BIGM_ORDINARY_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"bigm-ordinary-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"variables-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_VARIABLES_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"variables-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"textsearch-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_TEXTSEARCH_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"textsearch-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"store-plans-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_STORE_PLANS_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"store-plans-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"safeupdate-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_SAFEUPDATE_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"safeupdate-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"wal2json-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_WAL2JSON_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"wal2json-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"tdigest-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_TDIGEST_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"tdigest-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"background-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PG_BACKGROUND_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"background-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pgtt-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PGTT_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pgtt-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"wait-sampling-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PG_WAIT_SAMPLING_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"wait-sampling-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"vector-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_VECTOR_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"vector-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pg-qualstats-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PG_QUALSTATS_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pg-qualstats-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"ip4r-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_IP4R_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"ip4r-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"incremental-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PG_INCREMENTAL_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"incremental-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"credcheck-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_CREDCHECK_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"credcheck-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"system-stats-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_SYSTEM_STATS_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"system-stats-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pgsentinel-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PGSENTINEL_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pgsentinel-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pllua-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PLLUA_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pllua-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"hint-early-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_HINT_EARLY_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"hint-early-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pgsentinel-pg15-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PGSENTINEL_PG15_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pgsentinel-pg15-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pguint-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PGUINT_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pguint-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pgbouncer-fdw-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PGBOUNCER_FDW_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pgbouncer-fdw-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pgtap-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PGTAP_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pgtap-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in module(BASE/"pgaudit-build-inputs.py").SLOTS:
            need(args.mode=="build_compare","EXACT_PGAUDIT_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=module(BASE/"pgaudit-build-inputs.py").slot_row(plan,host_specs,args.slot)
        elif args.slot in n61.SLOTS:
            need(args.mode=="build_compare","EXACT_NOTICE_61_BUILD_ONLY_MODE")
            host_mod=module(BASE/"host-intake-9.py");_,_,_,host_specs=host_mod.contract()
            row=n61.slot_row(plan,host_specs,args.slot)
        else:
            raise Hold("EXACT_ONE_REVIEWED_PRIORITY_SLOT")
        need(args.mode in ("build_compare","runtime_witness"),"EXACT_DIAGNOSTIC_MODE")
        if args.mode=="build_compare":
            need(row["kind"]=="BUILD_COMPARE","BRIDGE_SLOT_REQUIRES_EXISTING_WITNESS")
            mode="BUILD_COMPARE"
        else:mode="BRIDGE_WITNESS" if row["kind"]=="BRIDGE_WITNESS" else "BOUNDED_RUNTIME_WITNESS"
        q1_mod=module(BASE/"seq1-same-run-intake.py")
        fixed_same_run=(row["slot_key"] in q1_mod.SAME_RUN_SLOTS and mode=="BUILD_COMPARE")
        q3c_same_run=(row["extension"]=="q3c" and mode=="BUILD_COMPARE")
        work=c["temp"]/("pgextwin-single-slot-work-"+c["run"]);work.mkdir(exist_ok=False)
        actual_transport=None;actual_source=None;actual_winflex=None;actual_provider=None;provider_before=None;sdk_before=None
        provider_token=os.environ.pop("PGEXTWIN_PROVIDER_READ_TOKEN",None)
        record_build=fixed_same_run and row["slot_key"] in ("pgfr_record|16","pgfr_record|15","pgfr_record|17","pgfr_record|18")
        need(provider_token is None or provider_token=="" or record_build,"PROVIDER_TOKEN_NOT_DECLARED_FOR_SLOT")
        phase="PRIVATE_INPUT_RECEIPTS"
        if fixed_same_run:
            q1=module(BASE/"seq1-same-run-intake.py")
            input_dir=work/"private-event-inputs"
            actual_transport=q1.extract_event(os.environ["GITHUB_EVENT_PATH"],input_dir,row["slot_key"])
        elif q3c_same_run:
            input_dir=work/"private-event-inputs"
            actual_transport=q3.extract_event(os.environ["GITHUB_EVENT_PATH"],input_dir)
        else:
            input_dir=c["temp"]/"pgextwin-private-inputs"
        fr,ar,q,m,fh,ah,prior_sdk=frame_inputs(c,row,mode,plan,args,input_dir)
        # Actual current Run guard event after exact frame/approval/capsule and
        # bound PGPORT receipt validation. Not the historical PGPORT bind time.
        guard_epoch=int(time.time())
        source_manifest=recipe_row(row,m)
        # Exact same-Run SDK original GET only. The previous intake receipt is
        # a genuine historical static reference, not transferred SDK bytes.
        phase="ACTUAL_SDK_GET_AND_STAGE"
        stage=module(BASE/"pgport-sdk-stage.py").download_and_stage(work,row["pg_major"],args.allow_pinned_get=="true")
        actual=stage["actualStaticReceipt"]
        need(stage["originalDeleted"] is True and stage["sdkSha256"]==row["sdk_expected"]["sha256"] and
             prior_sdk["schema"]=="pgextwin.static-local-original-receipt/v1" and prior_sdk["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and
             prior_sdk["key"]==actual["key"] and prior_sdk["actual"]==actual["actual"] and
             prior_sdk["platformObserved"]==actual["platformObserved"]=="Windows","SAME_RUN_SDK_STATIC_IDENTITY")
        phase="EXACT_UPSTREAM_SOURCE"
        if fixed_same_run:
            upstream,actual_source=q1.acquire_source(ROOT,work,parse(local_read(input_dir/"receipts/source.json")),row["slot_key"])
        elif q3c_same_run:
            upstream,actual_source=q3.acquire_source(ROOT,work,parse(local_read(input_dir/"receipts/source.json")))
        else:
            upstream=input_dir/"upstream"
        need(upstream.is_dir() and not upstream.is_symlink(),"EXACT_LOCAL_UPSTREAM_CHECKOUT_REQUIRED")
        g=subprocess.run(["git","--no-replace-objects","-C",str(upstream),"rev-parse","HEAD"],capture_output=True,text=True,timeout=20)
        need(g.returncode==0 and g.stdout.strip()==row["candidate_source"]["upstreamCommit"],"EXACT_LOCAL_UPSTREAM_COMMIT")
        st=subprocess.run(["git","--no-replace-objects","-C",str(upstream),"status","--porcelain","--untracked-files=all"],capture_output=True,text=True,timeout=20)
        need(st.returncode==0 and st.stdout=="","CLEAN_LOCAL_UPSTREAM_REQUIRED")
        md=parse((ROOT/"build/metadata/postgresql.json").read_bytes())
        ports=[x["testPort"] for x in md["postgresql"] if x["major"]==row["pg_major"]]
        need(len(ports)==1 and type(ports[0]) is int and 1024<=ports[0]<49152,"DECLARED_PORT_REQUIRED")
        host=module(BASE/"host-intake-9.py");composer,b,mods,specs=host.contract()
        def extra(key,needed):
            if not needed:return None
            spec=specs[key];path=input_dir/"host-originals"/spec["filename"]
            rec=composer.host_intake(spec,path,b,*mods)
            need(rec["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY","LOCAL_TOOL_OR_SOURCE_NOT_VERIFIED")
            return str(path)
        ext=row["extension"]
        phase="ACTUAL_WINFLEX_INPUT"
        if fixed_same_run:
            win=None
            if q1.route(row["slot_key"])["needsWinflex"]:
                win,actual_winflex=q1.acquire_winflex(host,work,parse(local_read(input_dir/"receipts/winflex.json")),row["slot_key"])
                win=str(win)
        elif q3c_same_run:
            win=None
        else:
            win=extra("winflex",ext=="pg_tle" or (ext=="pg_hint_plan" and row["pg_major"]>=17))
        actual_core=None
        if fixed_same_run and row["slot_key"] in q1.HINT_EARLY_SLOTS:
            phase="ACTUAL_FIXED_HINT_CORE_SOURCE"
            core,actual_core=q1.hint_early_helper().acquire_core(host,work,parse(local_read(input_dir/"receipts/pg-core.json")),row["slot_key"])
            core=str(core)
        else:core=extra("pg-core:"+row["pg_version"],ext=="pg_hint_plan" and row["pg_major"] in (15,16))
        actual_curl=None
        if fixed_same_run and row["slot_key"] in q1.HTTP_SLOTS:
            phase="ACTUAL_FIXED_CURL_INPUT"
            curl,actual_curl=q1.acquire_curl(host,work,parse(local_read(input_dir/"receipts/curl.json")),row["slot_key"])
            curl=str(curl)
        else:
            curl=extra("curl",ext=="http")
        if record_build:
            # Current genuine frame/approval and actual SDK/source have already
            # passed. Only this exact private producer artifact can be read.
            phase="ACTUAL_FIXED_CRON_PROVIDER"
            b=q1.bridge_helper();descriptor=m["provider_inputs"][0]
            owned_inner,actual_provider=b.fetch_provider_after_consumer_admission(ROOT,work,descriptor,parse(local_read(ar)),local_read(input_dir/"receipts/producer-frame.json"),local_read(input_dir/"receipts/producer-approval.json"),provider_token)
            provider_token=None
            sdk_before=b.selected_sdk_map(ROOT,work/"pgsql",row["slot_key"])
            provider_before=b.install_cron_owned(ROOT,work/"pgsql",local_read(owned_inner),descriptor,row["slot_key"])
            owned_inner.unlink();need(not owned_inner.exists(),"OWNED_PROVIDER_RAW_DELETE")
            actual_provider["innerOwnedOriginalDeleted"]=True
        wheel_inputs=None;notice_external_inputs=None;pllua_lua_original=None
        if fixed_same_run and row["slot_key"] in q1.PLLUA_SLOTS:
            phase="ACTUAL_FIXED_PLLUA_LUA_ORIGINAL"
            pllua_lua_original=q1.pllua_helper().acquire_lua(ROOT,host,work,parse(local_read(ar)),row["slot_key"])
        if fixed_same_run and row["slot_key"] in q1.NOTICE_61_SLOTS:
            n61_external=module(BASE/"notice-61-external-inputs.py")
            if row["slot_key"] in n61_external.SLOTS:
                phase="ACTUAL_FIXED_NOTICE61_EXTERNAL_ORIGINALS"
                notice_external_inputs=n61_external.acquire(ROOT,host,work,row["slot_key"],parse(local_read(ar)))
        if fixed_same_run and row["slot_key"] in q1.PLPGSQL_CHECK_SLOTS:
            phase="ACTUAL_FIXED_PLPGSQL_CHECK_WHEELS"
            wheel_inputs=q1.plpgsql_helper().acquire_wheels(host,work,row["slot_key"],parse(local_read(ar)))
        q3c=input_dir/"q3c-control-lock.json"
        prepared=work/"prepared-inputs.json"
        prepared.write_text(json.dumps({"semanticInputs":q["input_values"],"actualFrameSha256":fh,
          "actualGuardObservedEpoch":guard_epoch,"actualSdkPreflight":q["input_values"]["sdk_preflight"],
          "actualApprovalSha256":ah,"slot":row["slot_key"],"mode":mode,"buildMode":mode,
          "sdkRoot":str(work/"pgsql"),"sdkArchiveSha256":stage["sdkSha256"],
          "actualSdkStaticReceipt":actual,"sdkOriginalDeleted":True,
          "upstreamDir":str(upstream),"ownedWorkRoot":str(work),"pgPort":ports[0],
          "effectiveRecipeSha256":source_manifest["effective_recipe_sha256"],
          "q3cControlLock":str(q3c) if q3c.is_file() else None,
          "q3cControlLockSha256":sha(q3c.read_bytes()) if q3c.is_file() else None,
          "winflexArchive":win,"pgCoreArchive":core,"curlArchive":curl,
          "actualPlpgsqlCheckToolWheels":wheel_inputs,
          "actualPlluaLuaOriginal":pllua_lua_original,
          "actualNotice61ExternalInputs":notice_external_inputs,
          "actualRecordBridgeBuildInputs":None if not record_build else {"provider":actual_provider,"providerDescriptorSha256":m["actual_provider_descriptor_sha256"],"providerInstalledMembers":provider_before,"selectedSdkMembers":sdk_before},
          "actualFormalBindingCount":0},sort_keys=True),encoding="utf-8")
        driver=ROOT/"build/scripts/invoke-final-private-diagnostic.ps1"
        need(driver.is_file() and not driver.is_symlink(),"DEDICATED_PRIVATE_DIAGNOSTIC_DRIVER_REQUIRED")
        diag=work/"diagnostic-output";diag.mkdir()
        plan_filter_sdk_before=q1.plan_filter_helper().sdk_before(work/"pgsql",row["slot_key"]) if fixed_same_run and row["slot_key"] in q1.PLAN_FILTER_SLOTS else None
        failover_sdk_before=q1.failover_slots_helper().sdk_before(work/"pgsql",row["slot_key"]) if fixed_same_run and row["slot_key"] in q1.FAILOVER_SLOTS else None
        bigm_ordinary_sdk_before=q1.bigm_ordinary_helper().sdk_before(work/"pgsql",row["slot_key"]) if fixed_same_run and row["slot_key"] in q1.BIGM_ORDINARY_SLOTS else None
        variables_sdk_before=q1.variables_helper().sdk_before(work/"pgsql",row["slot_key"]) if fixed_same_run and row["slot_key"] in q1.VARIABLES_SLOTS else None
        textsearch_sdk_before=q1.textsearch_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.TEXTSEARCH_SLOTS else None
        store_plans_sdk_before=q1.store_plans_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.STORE_PLANS_SLOTS else None
        safeupdate_sdk_before=q1.safeupdate_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.SAFEUPDATE_SLOTS else None
        wal2json_sdk_before=q1.wal2json_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.WAL2JSON_SLOTS else None
        tdigest_sdk_before=q1.tdigest_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.TDIGEST_SLOTS else None
        pg_background_sdk_before=q1.pg_background_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PG_BACKGROUND_SLOTS else None
        pgtt_sdk_before=q1.pgtt_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PGTT_SLOTS else None
        pg_wait_sampling_sdk_before=q1.pg_wait_sampling_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PG_WAIT_SAMPLING_SLOTS else None
        vector_sdk_before=q1.vector_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.VECTOR_SLOTS else None
        pg_qualstats_sdk_before=q1.pg_qualstats_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PG_QUALSTATS_SLOTS else None
        ip4r_sdk_before=q1.ip4r_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.IP4R_SLOTS else None
        pg_incremental_sdk_before=q1.pg_incremental_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PG_INCREMENTAL_SLOTS else None
        credcheck_sdk_before=q1.credcheck_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.CREDCHECK_SLOTS else None
        system_stats_sdk_before=q1.system_stats_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.SYSTEM_STATS_SLOTS else None
        pgsentinel_sdk_before=q1.pgsentinel_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PGSENTINEL_SLOTS else None
        pgsentinel15_sdk_before=q1.pgsentinel15_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PGSENTINEL_PG15_SLOTS else None
        pguint_sdk_before=q1.pguint_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PGUINT_SLOTS else None
        pgaudit_sdk_before=q1.pgaudit_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PGAUDIT_SLOTS else None
        # No prior formal driver/finalizer, no GET/no publish. The dedicated
        # driver must validate exact source/recipe/license/host and owned runtime.
        phase="ACTUAL_UNSIGNED_DIAGNOSTIC_BUILD";driver_started=True
        driver_env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","SIGNING","PUBLISH"))}
        if fixed_same_run and row["slot_key"] in q1.PLLUA_SLOTS:
            pllua_temp=work/"pllua-owned-scratch";pllua_temp.mkdir(exist_ok=False)
            driver_env.update({k:str(pllua_temp) for k in ("TEMP","TMP","TMPDIR","RUNNER_TEMP")})
        if fixed_same_run and row["slot_key"] in q1.HINT_EARLY_SLOTS:
            hint_temp=work/"hint-owned-scratch";hint_temp.mkdir(exist_ok=False)
            driver_env.update({k:str(hint_temp) for k in ("TEMP","TMP","TMPDIR","RUNNER_TEMP")})
        pllua_sdk_before=q1.pllua_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.PLLUA_SLOTS else None
        hint_early_sdk_before=q1.hint_early_helper().sdk_before(work/"pgsql",row["slot_key"],actual_source) if fixed_same_run and row["slot_key"] in q1.HINT_EARLY_SLOTS else None
        done=subprocess.run(["pwsh","-NoLogo","-NoProfile","-NonInteractive","-File",str(driver),
          "-SlotKey",row["slot_key"],"-Mode",mode,"-FramePath",str(fr),"-ApprovalPath",str(ar),
          "-PreparedInputsPath",str(prepared),"-OutputDir",str(diag)],cwd=ROOT,
          env=driver_env,
          capture_output=True,timeout=1800)
        if done.returncode!=0:driver_failure=driver_failure_observation(done)
        need(done.returncode==0,"DEDICATED_DIAGNOSTIC_NOT_COMPLETE")
        rb,raw=verify_driver_output(c,row,mode,m,fh,ah,diag)
        result=parse(rb)
        if mode=="BUILD_COMPARE":
            observed=result["stage"]["preflight"]
            need(type(observed["guardObservedEpoch"]) is int and observed["guardObservedEpoch"]==guard_epoch and
                 observed["sdkPreflight"]==args.sdk_preflight==q["input_values"]["sdk_preflight"] and
                 observed["issuedEpoch"]==parse(local_read(ar))["recorded_epoch"],"ACTUAL_BUILD_PREFLIGHT_READBACK_BINDING")
        if fixed_same_run:
            # Actual adapter facts are captured before its owned workspace is deleted.
            if row["slot_key"] in q1.FIXED_SLOTS:
                need(result.get("actualAdapterRecipeReport",{}).get("extension")==row["extension"] and result["actualAdapterRecipeReport"].get("pgMajor")==row["pg_major"],"ACTUAL_FIXED_SLOT_BUILD_REPORT_REQUIRED")
            elif row["slot_key"] in q1.BRIDGE_SOURCE_SLOTS:
                need(actual_source["plannedSourceReferenceSha256"]==m["planned_source_descriptor_sha256"] and actual_source["actualGitCheckoutVerified"] is True,"ACTUAL_CRON_SOURCE_DESCRIPTOR_JOIN")
                # #590 comparison of this actual new private unsigned package,
                # not a historical provider substitution or runtime certification.
                if row["slot_key"] in q1.ROARING_SLOTS:
                    roaring=q1.bridge_helper();generated=roaring.compare_roaring(ROOT,row["slot_key"],raw)
                    result["generationBuildComparison"]=generated
                    result["actualRoaringBuildObservation"]=roaring.roaring_build_observation(ROOT,row["slot_key"],upstream,actual_source,raw,q1.git)
                    result["stage"]["installedMemberRosterSha256"]=generated["candidate_install_roster_sha256"]
                elif row["slot_key"] in q1.BIGM_SLOTS:
                    generated,obs=q1.bridge_helper().compare_bigm(ROOT,row["slot_key"],raw,actual_source)
                    result["generationBuildComparison"]=generated
                    result["actualBigmBuildObservation"]=obs
                    result["stage"]["installedMemberRosterSha256"]=generated["candidate_install_roster_sha256"]
                elif row["slot_key"] in q1.PLLUA_SLOTS:
                    result["actualPlluaBuildObservation"]=q1.pllua_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pllua_sdk_before,upstream)
                    result["actualPlluaLuaOriginal"]=q1.pllua_helper().finish_lua(ROOT,row["slot_key"],pllua_lua_original)
                elif row["slot_key"] in q1.HINT_EARLY_SLOTS:
                    result["actualHintEarlyBuildObservation"]=q1.hint_early_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",hint_early_sdk_before,upstream,actual_core)
                elif row["slot_key"] in q1.HINT_SLOTS:
                    generated=q1.bridge_helper().compare_hint(ROOT,row["slot_key"],raw,actual_source,result["actualHintBuildObservation"])
                    result["generationBuildComparison"]=generated
                    result["stage"]["installedMemberRosterSha256"]=generated["candidate_install_roster_sha256"]
                elif row["slot_key"] in q1.HTTP_SLOTS:
                    generated=q1.bridge_helper().compare_http(ROOT,row["slot_key"],raw,result["actualHttpBuildObservation"])
                    result["generationBuildComparison"]=generated
                    result["stage"]["installedMemberRosterSha256"]=generated["candidate_install_roster_sha256"]
                elif row["slot_key"] in q1.PLPGSQL_CHECK_SLOTS:
                    result["actualPlpgsqlCheckDiagnosticMetadataComparison"]=q1.plpgsql_helper().compare_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                    result["actualPlpgsqlCheckToolWheels"]=q1.plpgsql_helper().remove_wheels(wheel_inputs)
                elif row["slot_key"] in q1.STATVIZ_SLOTS:
                    result["actualStatvizBuildObservation"]=q1.statviz_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.DBMS_METADATA_SLOTS:
                    result["actualDbmsMetadataBuildObservation"]=q1.dbms_metadata_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.PERMISSIONS_SLOTS:
                    result["actualPermissionsBuildObservation"]=q1.permissions_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.TRACK_SETTINGS_SLOTS:
                    result["actualTrackSettingsBuildObservation"]=q1.track_settings_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.FACETING_SLOTS:
                    result["actualFacetingBuildObservation"]=q1.faceting_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.INDEX_ADVISOR_SLOTS:
                    result["actualIndexAdvisorBuildObservation"]=q1.index_advisor_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.JOBMON_SLOTS:
                    result["actualJobmonBuildObservation"]=q1.jobmon_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.PLAN_FILTER_SLOTS:
                    result["actualPlanFilterBuildObservation"]=q1.plan_filter_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",plan_filter_sdk_before)
                elif row["slot_key"] in q1.FAILOVER_SLOTS:
                    result["actualFailoverSlotsBuildObservation"]=q1.failover_slots_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",failover_sdk_before,upstream)
                elif row["slot_key"] in q1.BIGM_ORDINARY_SLOTS:
                    result["actualBigmOrdinaryBuildObservation"]=q1.bigm_ordinary_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",bigm_ordinary_sdk_before)
                elif row["slot_key"] in q1.VARIABLES_SLOTS:
                    result["actualVariablesBuildObservation"]=q1.variables_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",variables_sdk_before,upstream)
                elif row["slot_key"] in q1.TEXTSEARCH_SLOTS:
                    result["actualTextsearchBuildObservation"]=q1.textsearch_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",textsearch_sdk_before)
                elif row["slot_key"] in q1.STORE_PLANS_SLOTS:
                    result["actualStorePlansBuildObservation"]=q1.store_plans_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",store_plans_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.SAFEUPDATE_SLOTS:
                    result["actualSafeupdateBuildObservation"]=q1.safeupdate_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",safeupdate_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.WAL2JSON_SLOTS:
                    result["actualWal2jsonBuildObservation"]=q1.wal2json_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",wal2json_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.TDIGEST_SLOTS:
                    result["actualTdigestBuildObservation"]=q1.tdigest_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",tdigest_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PG_BACKGROUND_SLOTS:
                    result["actualPgBackgroundBuildObservation"]=q1.pg_background_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pg_background_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PGTT_SLOTS:
                    result["actualPgttBuildObservation"]=q1.pgtt_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pgtt_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PG_WAIT_SAMPLING_SLOTS:
                    result["actualPgWaitSamplingBuildObservation"]=q1.pg_wait_sampling_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pg_wait_sampling_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.VECTOR_SLOTS:
                    result["actualVectorBuildObservation"]=q1.vector_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",vector_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PG_QUALSTATS_SLOTS:
                    result["actualPgQualstatsBuildObservation"]=q1.pg_qualstats_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pg_qualstats_sdk_before)
                elif row["slot_key"] in q1.IP4R_SLOTS:
                    result["actualIp4rBuildObservation"]=q1.ip4r_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",ip4r_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PG_INCREMENTAL_SLOTS:
                    result["actualPgIncrementalBuildObservation"]=q1.pg_incremental_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pg_incremental_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.CREDCHECK_SLOTS:
                    result["actualCredcheckBuildObservation"]=q1.credcheck_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",credcheck_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.SYSTEM_STATS_SLOTS:
                    result["actualSystemStatsBuildObservation"]=q1.system_stats_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",system_stats_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PGSENTINEL_SLOTS:
                    result["actualPgsentinelBuildObservation"]=q1.pgsentinel_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pgsentinel_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PGSENTINEL_PG15_SLOTS:
                    result["actualPgsentinelPg15BuildObservation"]=q1.pgsentinel15_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pgsentinel15_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PGUINT_SLOTS:
                    result["actualPguintBuildObservation"]=q1.pguint_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pguint_sdk_before,work/"upstream")
                elif row["slot_key"] in q1.PGBOUNCER_FDW_SLOTS:
                    result["actualPgbouncerFdwBuildObservation"]=q1.pgbouncer_fdw_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.PGTAP_SLOTS:
                    result["actualPgtapBuildObservation"]=q1.pgtap_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                elif row["slot_key"] in q1.PGAUDIT_SLOTS:
                    result["actualPgauditBuildObservation"]=q1.pgaudit_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result,work/"pgsql",pgaudit_sdk_before)
                elif row["slot_key"] in q1.NOTICE_61_SLOTS:
                    result["actualNotice61DiagnosticObservation"]=q1.notice61_helper().observe_diagnostic(ROOT,row["slot_key"],raw,actual_source,result)
                    if notice_external_inputs is not None:
                        result["actualNotice61ExternalInputs"]=n61_external.finish(ROOT,row["slot_key"],notice_external_inputs)
                elif row["slot_key"] in q1.PARTMAN_SLOTS:
                    generated,comp=q1.bridge_helper().compare_partman(ROOT,row["slot_key"],raw)
                    result["generationBuildComparison"]=generated
                    result["stage"]["installedMemberRosterSha256"]=generated["candidate_install_roster_sha256"]
                    if comp is not None:result["providerBuildComparison"]=comp
                else:
                    if record_build:
                        comp,bridge_obs=q1.bridge_helper().actual_record_build_observation(ROOT,work/"pgsql",raw,provider_before,sdk_before,row["slot_key"])
                        result["actualBridgeBuildInputs"]=bridge_obs
                        result["actualBridgeBuildInputs"]["actualProviderReceipt"]=actual_provider
                    else:comp=q1.bridge_helper().compare_cron(ROOT,raw,row["slot_key"])
                    result["providerBuildComparison"]=comp
                    result["stage"]["installedMemberRosterSha256"]=comp["actualInstallRosterSha256"]
                result["stage"]["preflight"]["issuedEpoch"]=parse(local_read(ar))["recorded_epoch"]
                result["stage"]["sdkEntryCount"]=stage["actualStaticReceipt"]["actual"]["entryCount"]
            result["sameRunInputs"]={"privateEventInputReceipt":actual_transport,
              "actualSourceCheckoutReceipt":actual_source,"actualWinflexReceipt":actual_winflex,
              "actualSdkReceipt":stage["actualStaticReceipt"],"actualSdkOriginalDeleted":stage["originalDeleted"]}
            result["sameRunInputs"]["winflexRequired"]=q1.route(row["slot_key"])["needsWinflex"]
            result["sameRunInputs"]["actualWinflexOriginalDeleted"]=None
            if win is not None:
                pathlib.Path(win).unlink()
                need(not pathlib.Path(win).exists(),"OWNED_WINFLEX_ORIGINAL_DELETE")
                result["sameRunInputs"]["actualWinflexOriginalDeleted"]=True
            if row["slot_key"] in q1.HINT_EARLY_SLOTS:
                pathlib.Path(core).unlink();need(not pathlib.Path(core).exists(),"OWNED_HINT_CORE_ORIGINAL_DELETE")
                result["sameRunInputs"]["actualPgCoreReceipt"]=actual_core
                result["sameRunInputs"]["actualPgCoreOriginalDeleted"]=True
            if row["slot_key"] in q1.HTTP_SLOTS:
                pathlib.Path(curl).unlink();need(not pathlib.Path(curl).exists(),"OWNED_CURL_ORIGINAL_DELETE")
                result["sameRunInputs"]["actualCurlReceipt"]=actual_curl
                result["sameRunInputs"]["actualCurlOriginalDeleted"]=True
        elif q3c_same_run:
            result["sameRunInputs"]={"privateEventInputReceipt":actual_transport,
              "actualSourceCheckoutReceipt":actual_source,
              "q3cControlLockSha256":sha(q3c.read_bytes()),
              "actualSdkReceipt":stage["actualStaticReceipt"],
              "actualSdkOriginalDeleted":stage["originalDeleted"]}
        phase="OWNED_OUTER_CLEANUP"
        module(BASE/"owned-workspace-cleanup.py").remove_owned_workspace(work,c["temp"],c["run"],outer_cleanup);work=None
        actual=result;actual["workspaceRemoved"]=True
        if outer_cleanup.get("readOnlyFileRetries",0):actual["outerCleanup"]=outer_cleanup
        (out/"readback.json").write_text(json.dumps(actual,sort_keys=True),encoding="utf-8");(out/"unsigned-inner.zip").write_bytes(raw)
        print("ACTUAL_DIAGNOSTIC_OUTPUT_ONLY; not formal")
        return 0
    except Exception as e:
        cleanup=False
        if work is not None and not driver_started:
            # No compiler/server launched yet; only this Run owns this scratch.
            try:shutil.rmtree(work);cleanup=not work.exists()
            except OSError:cleanup=False
        # Delete only these fixed newly acquired raw files on a failed slot;
        # this does not certify the whole owned workspace or stop a process.
        extra_originals_deleted=None
        if work is not None and work.is_dir() and row["slot_key"].startswith(("orafce|","pg_stat_monitor|","h3|")):
            slot_key=row["slot_key"]
            names=(
                ("notice61-tool-wheels","meson-1.8.3-py3-none-any.whl","ninja-1.11.1.4-py3-none-win_amd64.whl")
                if slot_key.startswith(("orafce|","pg_stat_monitor|")) else
                ("notice61-h3-core","h3-4.2.0.tar.gz") if slot_key.startswith("h3|") else None
            )
            if names is not None:
                try:
                    directory=work/names[0]
                    need(not directory.is_symlink() and directory.resolve().is_relative_to(work.resolve()),"OWNED_NOTICE61_EXTERNAL_RAW_ROOT")
                    for name in names[1:]:
                        p=directory/name
                        need(not p.is_symlink() and p.resolve().is_relative_to(work.resolve()),"OWNED_NOTICE61_EXTERNAL_RAW_PATH")
                        p.unlink(missing_ok=True)
                    extra_originals_deleted=all(not (directory/name).exists() for name in names[1:])
                except (OSError,ValueError):extra_originals_deleted=False
        # After an unknown driver failure, never claim cleanup or publish partial artifacts.
        if out is not None and out.is_dir():
            if (out/"unsigned-inner.zip").exists():(out/"unsigned-inner.zip").unlink()
            r={"status":"HOLD_NOT_RUN_OR_RESULT_UNVERIFIED","reason":str(e) if isinstance(e,(Hold,ValueError)) and re.fullmatch("[A-Z0-9_]{1,100}",str(e)) else type(e).__name__,
               "phase":phase,"workspaceRemoved":cleanup,
               "repo":context["repo"],"run":context["run"],"attempt":1,"commit":context["head"],"ref":context["ref"],"formalBindingCount":0,
               "actualRuntimeCertified":False,"unsignedOutputReturned":False}
            if extra_originals_deleted is not None:r["ownedNotice61ExternalRawFilesDeleted"]=extra_originals_deleted
            if driver_failure is not None:r["driverFailureObservation"]=driver_failure
            if outer_cleanup:r["outerCleanup"]=outer_cleanup
            (out/"readback.json").write_text(json.dumps(r,sort_keys=True),encoding="utf-8")
        print("HOLD_NOT_RUN_OR_RESULT_UNVERIFIED");return 2
if __name__=="__main__":sys.exit(main())
