#!/usr/bin/env python3
"""Prepare and run only the owner-approved #592 record15–18 bounded runtime witness.
No source GET/WinFlex. Same-Run exact SDK + specific new cron and record artifacts.
Existing #245 SQL, LocalService token/module, firewall and teardown contract.
"""
import argparse,base64,importlib.util,json,os,pathlib,re,subprocess,sys,time,types
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1];META=ROOT/"metadata/final-private-prep"
def module(name):
    path=BASE/(name+".py");s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake");b=module("bridge-first-inputs");w=module("single-slot-final");prep=module("prepare-seq1-dispatch")
MODE="BOUNDED_RUNTIME_WITNESS";SCOPE="witness-final-pgfr-record-pg16-16-bounded-v1";INTAKE="SAME_RUN_PINNED_RECORD16_AND_CRON_ARTIFACTS_RUNTIME"
RECEIPTS=("sdk","isolation","source","notice","provider","producer-frame","producer-approval","record-output","record-frame","record-approval")
FIELDS={"private-frame.json","approval.json"}|{"receipts/"+n+".json" for n in RECEIPTS}
TOOLS={
"bin/postgres.exe":[8737912,"eb0a3b04161ba2f5756dbe443286a60a8e0ec3006f0a64d56ccf6efffd36891b"],
"bin/pg_config.exe":[96376,"d11d0d015cdda0510645652fcd831d10da1c210df9c48d3a4f46eaffa361fe08"],
"bin/initdb.exe":[242808,"7ad604c604d7b2fb4f255a2aec0d0ac253b6a42d81f92ba1fe0aaac9929d10d9"],
"bin/pg_ctl.exe":[135288,"10a40fb4e9f486f8f841e5b2e751917b8fdc9c3d7d11526d1e8a3dbdd5e2c76f"],
"bin/pg_isready.exe":[138360,"66ad00ad2b523812fb04b64bc0d56590e1101963a6d111b648df8a63b32c174f"],
"bin/psql.exe":[634488,"29730e1bf1ae5c75a7cb5d35225fd852a40975b6898f86af54bfd1ac34170af9"]}
# Prior exact #253/#254/#255 same-SDK executable pins; no old output substitution.
RUNTIME_SPECS={
16:{"version":"16.16","num":"160016","bytes":378074150,"entry_count":21980,"tools":TOOLS},
15:{"version":"15.20","num":"150020","bytes":376090444,"entry_count":21876,
 "tools":{"bin/postgres.exe":[8126584,"215f388e35d111761596e9556e0d85b5e264805f6db3b95b720447eaec7b3d50"],"bin/pg_config.exe":[95352,"71b616a204d7dee1aa98355dcd7bf75c9df8b36304e5891f5e7a5554171664e8"],"bin/initdb.exe":[229496,"1ff3c3614d63712b5c0ffe4566bad630b9f7d3e6992eb339019dc3bb419c7621"],"bin/pg_ctl.exe":[135800,"a44f0a72ccb95130297e7cbdd1a4dfa840d73ab67c5706f543beae2606a7984b"],"bin/pg_isready.exe":[136312,"210d381fffa9917c1109d1cd66c4a3e2360a8ec96b564cd4e2571dd6b0840b9a"],"bin/psql.exe":[618616,"2770482436d49cc503c26452be0a74938ce0149220aace37913b3164758f2205"]}},
17:{"version":"17.12","num":"170012","bytes":386261230,"entry_count":22222,
 "tools":{"bin/postgres.exe":[9996920,"5add888b6226f47f8d9f33993eb85dc1131844fc8acd0ffb261d4a5482dc472c"],"bin/pg_config.exe":[101496,"6dc93cfac356fa45fad6b9e33acd2349ac2f105ba217bb27ff10c0cc0f06a80a"],"bin/initdb.exe":[255608,"b38ead7c99f2a118f7b3cc8476fef6ffb8036701f23172194703659470d7f4de"],"bin/pg_ctl.exe":[142456,"8e0765a8c6261363febec1e8223b2459681b4f195c8980e6ce1417b7171d39c1"],"bin/pg_isready.exe":[103032,"4649fb31f731c9f52fc0b2b36262e519d8d778109e1b333887394b2e059cbe23"],"bin/psql.exe":[645752,"7c3c515e018de705626393b5cf26d9b0687226f4f7d0fc830e5a8661a4a3084d"]}},
18:{"version":"18.7","num":"180007","bytes":389514203,"entry_count":22285,
 "tools":{"bin/postgres.exe":[10325624,"c8eda3a509db83f95c0dcb40bd5f861790c50cc50c5cbf8d2f837ba26a7e9ffd"],"bin/pg_config.exe":[102008,"043890fbdda0c8cc1c77cbeba1b3c588fdb16941c9eba86b8174d5e9d8314539"],"bin/initdb.exe":[257144,"350eb672f0ec0babc6fe22a788be0b5c97aa923951ee2bc6bedde70e02dc4395"],"bin/pg_ctl.exe":[143480,"cdf49ffe412bb7c069fc13bfec008d03631f469a3c0bc9b48031dd92d8d769b1"],"bin/pg_isready.exe":[104056,"23672967a27b732ed09bb3cfeb00971ecf03465866b9b0e366c4608ed28b9f4b"],"bin/psql.exe":[664184,"703ae0acb1d447361ce02705dadc2b35bb50117b0d194edc0ffe332327a6343d"]}},
}
NEW_BUILD_PAIRS={
"pgfr_record|15":((51829857526,17865446994),(51838378830,17868552692)),
"pgfr_record|17":((51830025571,17865559094),(51838515081,17869265762)),
"pgfr_record|18":((51830167802,17865402497),(51838644022,17869172804))}
def runtime_contract(slot):
    major,cron,sdksha,selection=b.record_contract(slot);spec=RUNTIME_SPECS[major]
    return {**spec,"major":major,"slot":slot,"cron":cron,"sdksha":sdksha,"sdkurl":b.PROVIDER_SDK_PINS[major][0],"selection":selection,
      "scope":"witness-final-pgfr-record-pg"+spec["version"].replace(".","-")+"-bounded-v1","intake":f"SAME_RUN_PINNED_RECORD{major}_AND_CRON_ARTIFACTS_RUNTIME"}
SMOKE={"bytes":2309,"sha256":"7bc3aaafc42eb071f5241ebbd666e3a16c7d74e5f5835862e81405b076343662","guardBlocks":1,
 "beforeCleanup":{"bytes":2222,"sha256":"5d5bdbcabd75d8f05796c32999aa00082383b75fb9ece4921724b9c0ca8cf3fa"},
 "cleanup":{"bytes":87,"sha256":"027565fb0ec5f3d53cfd8434ccf351b0ae334eb017d2b14d0afbf669ab5b4026"}}
def need(ok,why):
    if not ok:raise ValueError(why)
def raw(p):return p.read_bytes()
def put(p,data):
    with p.open("xb") as f:f.write(data)
    try:p.chmod(0o600)
    except OSError:pass
def packet(d):return q.canonical(d)+b"\n"
def plan_row(slot=b.RECORD):
    c=runtime_contract(slot);p=w.fixed_plan();r=next(x for x in p["actions"] if x["slot_key"]==slot)
    need(r["sequence"]==b.PINS[slot]["sequence"] and r["planned_runtime_scope"]==c["scope"] and r["depends_on_provider_slots"]==[c["cron"]] and r["selected_SDK_edge"] is True,"EXACT_RECORD_RUNTIME_PLAN")
    return p,r
def receipt_check(rr,slot=b.RECORD):
    c=runtime_contract(slot)
    need(set(rr)==set(RECEIPTS),"EXACT_RECORD_RUNTIME_RECEIPTS")
    provider=q.parse(rr["provider"]);record=q.parse(rr["record-output"])
    need(rr["provider"]==packet(provider) and rr["record-output"]==packet(record),"EXACT_RUNTIME_DESCRIPTOR_RAW_BYTES")
    b.verify_provider_descriptor_inputs(provider,rr["producer-frame"],rr["producer-approval"],slot)
    b.verify_record_descriptor_inputs(record,rr["record-frame"],rr["record-approval"],provider,slot)
    if slot in NEW_BUILD_PAIRS:
        need(((provider["provider_run"],provider["provider_artifact_id"]),(record["producer_run"],record["producer_artifact_id"]))==NEW_BUILD_PAIRS[slot],"EXACT_APPROVED_NEW_BUILD_PAIR")
    need(rr["source"]==packet(record["prior_source_checkout_receipt"]) and q.sha(rr["source"])==record["prior_source_checkout_receipt_sha256"]
      and q.sha(rr["notice"])==record["notice_input_roster_sha256"],"ACTUAL_RECORD_PRIOR_SOURCE_NOTICE_RECEIPTS")
    sdk=q.prior_host_receipt(q.parse(rr["sdk"]),"sdk:"+str(c["major"]));actual=sdk["actual"]
    need(actual["archive"]=={"bytes":c["bytes"],"sha256":c["sdksha"]} and actual["entryCount"]==c["entry_count"]
      and actual["selectedMemberCount"]==c["selection"]["count"] and actual["selectedMemberRosterSha256"]==c["selection"]["rosterSha256"],"ACTUAL_PRIOR_SDK_SELECTED_RECEIPT")
    q.observed_isolation(q.parse(rr["isolation"]))
    return provider,record,sdk
def frame(a):
    slot=a.slot;c=runtime_contract(slot);head=prep.current_head(a.expected_commit);p,r=plan_row(slot);live=q.parse(raw(a.live_preflight));pre=live["live_preflight_record"]
    need(live["repository"]=="pgextwin/private-prep" and live["repository_visibility"]=="private" and live["windows_x64"] is True and live["guards_independently_reviewed"] is True
      and type(live["repository_id"]) is int and pre["branch_head"]==head and pre["branch_ref"]=="refs/heads/candidate/final-296-v1"
      and all(type(pre[k]) is int and pre[k]==0 for k in ("active_or_queued_runs","secrets","variables","environments","same_head_workflow_slot_mode_prior_runs"))
      and type(pre["branch_prior_runs"]) is int and pre["branch_prior_runs"]>=0 and type(pre["same_head_workflow_slot_prior_runs"]) is int and pre["same_head_workflow_slot_prior_runs"]>=0
      and pre["same_head_workflow_slot"]=={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":slot}
      and pre["same_head_workflow_slot_mode"]=={"head":head,"workflow":".github/workflows/single-slot-final.yml","slot":slot,"mode":"runtime_witness"}
      and pre["attempt"]==1 and pre["candidate_not_merged_to_main"] is True and pre["guard_expected"] is True and type(pre["observed_epoch"]) is int and -60<=int(time.time())-pre["observed_epoch"]<=900,"MUSE_CURRENT_RECORD_RUNTIME_PREFLIGHT")
    rr={n:raw(getattr(a,n.replace("-","_"))) for n in RECEIPTS if n!="source"}
    record=q.parse(rr["record-output"]);rr["source"]=packet(record["prior_source_checkout_receipt"])
    provider,record,sdk=receipt_check(rr,slot)
    need(record["producer_head"]!=head or pre["same_head_workflow_slot_prior_runs"]>=1,"OBSERVED_BUILD_PREDECESSOR_ON_CURRENT_HEAD")
    rec=next(x for x in q.parse(raw(META/"effective-recipes.json"))["slots"] if x["slot_key"]==slot)
    need(rec["manifest_sha256"]==q.sha(raw(ROOT/"build"/rec["recipe_path"])) and rec["upstream_commit"]==b.PINS[slot]["source_commit"],"RUNTIME_CURRENT_RECIPE")
    wp=ROOT/".github/workflows/single-slot-final.yml";wr=raw(wp)
    m={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":slot,"scope":c["scope"],"mode":MODE,"source_intake_mode":c["intake"],
      "candidate_source_head":head,"effective_recipe_sha256":rec["effective_recipe_sha256"],"extension_upstream_commit":rec["upstream_commit"],
      "sdk":{"sha256":c["sdksha"],"bytes":c["bytes"],"entry_count":c["entry_count"],"actual_intake_receipt_sha256":q.sha(rr["sdk"]),"source":"PRIOR_HOST_STATIC_RECEIPT_SAME_RUN_PINNED_GET","selected_member_count":c["selection"]["count"],"selected_member_roster_sha256":c["selection"]["rosterSha256"]},
      "actual_source_archive_or_checkout_receipt_sha256":q.sha(rr["source"]),"actual_toolchain_receipt_sha256":None,"toolchain_observation":"NO_COMPILER_RUNTIME_WITNESS",
      "actual_notice_input_roster_sha256":q.sha(rr["notice"]),
      "host":{"windows_x64":True,"private_transport_receipt_sha256":None,"input_transport_mode":"PRIVATE_WORKFLOW_DISPATCH_EVENT","approved_isolation_preflight_sha256":q.sha(rr["isolation"])},
      "workflow":{"repository_visibility":"private","repository_id":live["repository_id"],"repository":live["repository"],"path":".github/workflows/single-slot-final.yml",
        "ref":pre["branch_ref"],"head":head,"reviewed_workflow_git_blob":q.blob(wr),"reviewed_workflow_raw_sha256":q.sha(wr),"verified_dispatch_input_names":["expected_commit","slot","mode","sdk_preflight","allow_pinned_get","private_input_envelope"],
        "one_slot_no_matrix":True,"guards_independently_reviewed":True,"private_output_only":True,"no_formal_finalize_sign_release":True},
      "provider_inputs":[provider],"actual_provider_descriptor_sha256":q.sha(rr["provider"]),"actual_final_package":record,"actual_record_output_descriptor_sha256":q.sha(rr["record-output"]),"live_preflight_record":pre}
    w.recipe_row(r,m)
    fr=prep.write_runtime_frame(a,p,m,rr)
    print(json.dumps({"privateFrameSha256":q.sha(fr),"slot":slot,"scope":c["scope"],"head":head,"genuineApprovalCreated":False}))
def validate(c,fr,ar,rr,capsule,slot=None):
    m=q.parse(fr);approval=q.parse(ar);slot=m["slot_key"] if slot is None else slot;rc=runtime_contract(slot)
    need(m["slot_key"]==slot,"EXACT_RUNTIME_RUN_SLOT")
    p,r=plan_row(slot);provider,record,sdk=receipt_check(rr,slot)
    w.exact_numeric_frame(m,approval,r,c)
    need(m["workflow"]["repository"]==c["repo"] and m["workflow"]["repository_id"]==c["id"] and m["workflow"]["ref"]==c["ref"] and m["workflow"]["head"]==m["candidate_source_head"]==c["head"],"RECORD_RUNTIME_CANDIDATE_CONTEXT")
    wr=raw(ROOT/".github/workflows/single-slot-final.yml")
    need(m["workflow"]["reviewed_workflow_git_blob"]==q.blob(wr) and m["workflow"]["reviewed_workflow_raw_sha256"]==q.sha(wr),"RUNTIME_ACTUAL_WORKFLOW_BYTES")
    need(m["provider_inputs"]==[provider] and m["actual_final_package"]==record and m["actual_provider_descriptor_sha256"]==q.sha(rr["provider"]) and m["actual_record_output_descriptor_sha256"]==q.sha(rr["record-output"])
      and m["actual_notice_input_roster_sha256"]==q.sha(rr["notice"]) and m["actual_source_archive_or_checkout_receipt_sha256"]==q.sha(rr["source"])
      and m["host"]["approved_isolation_preflight_sha256"]==q.sha(rr["isolation"]) and m["sdk"]["actual_intake_receipt_sha256"]==q.sha(rr["sdk"]),"RUNTIME_ACTUAL_BOUND_RECEIPT_BYTES")
    need(approval["sdk_url"]==rc["sdkurl"] and approval["sdk_sha256"]==rc["sdksha"] and approval["allow_pinned_get"] is True,"EXACT_RUNTIME_SDK_GET_APPROVAL")
    v=w.validate_single_slot_frame(p,r,MODE,m,q.sha(fr),approval,q.sha(ar))
    if capsule is not None:need(v["input_values"]["sdk_preflight"]==capsule,"EXACT_RUNTIME_APPROVAL_CAPSULE")
    w.recipe_row(r,m)
    return m,approval,v,sdk,provider,record
def envelope(files):
    need(set(files)==FIELDS,"EXACT_RECORD_RUNTIME_FILES")
    e=q.canonical({n:base64.b64encode(v).decode("ascii") for n,v in sorted(files.items())}).decode("ascii")
    need(len(e)<=48000,"RECORD_RUNTIME_PRIVATE_EVENT_LIMIT");return e
def decode(e):
    need(isinstance(e,str) and e.isascii() and 0<len(e)<=48000,"RECORD_RUNTIME_PRIVATE_EVENT_LIMIT")
    data=q.parse(e);need(set(data)==FIELDS,"EXACT_RUNTIME_PRIVATE_EVENT_FILES")
    files={}
    for n,v in data.items():
        need(isinstance(v,str) and v.isascii(),"PRIVATE_RUNTIME_INPUT_ENCODING")
        x=base64.b64decode(v,validate=True);need(len(x)>0 and len(x)<=36000 and base64.b64encode(x).decode()==v and type(q.parse(x)) is dict,"PRIVATE_RUNTIME_INPUT_BYTES")
        files[n]=x
    return files
def pack(a):
    head=prep.current_head(a.expected_commit);fr=raw(a.inputs/"private-frame.json");ar=raw(a.approval)
    m=q.parse(fr);slot=m["slot_key"];rc=runtime_contract(slot);rr={n:raw(a.inputs/"receipts"/(n+".json")) for n in RECEIPTS}
    prep.check_winflex_sidecar(a.inputs,m)
    c={"repo":m["workflow"]["repository"],"id":m["workflow"]["repository_id"],"ref":m["workflow"]["ref"],"head":head}
    m,approval,v,*_=validate(c,fr,ar,rr,None,slot)
    cap=v["input_values"]["sdk_preflight"]
    e=envelope({"private-frame.json":fr,"approval.json":ar,**{"receipts/"+n+".json":x for n,x in rr.items()}})
    payload=packet({"expected_commit":head,"slot":slot,"mode":"runtime_witness","sdk_preflight":cap,"allow_pinned_get":True,"private_input_envelope":e})
    need(len(payload)<=65535,"GITHUB_WORKFLOW_INPUT_PAYLOAD_LIMIT");put(a.output,payload)
    print(json.dumps({"slot":slot,"scope":rc["scope"],"head":head,"inputBytes":len(payload),"actualApprovalSha256":q.sha(ar),"dispatchPerformed":False}))
def member_dict(m):return {n:{"bytes":v[0],"sha256":v[1]} for n,v in m.items()}
def observed_own_members(worker_stage, result, own):
    """#598 compares stage to the own ZIP. Keep the complete #662 maps on result."""
    combined = worker_stage["installedMembers"]
    need(combined == result["installedBefore"] == result["installedAfter"],
         "WORKER_COMBINED_INSTALL_MISMATCH")
    observed = {name: combined[name] for name in own}
    need(observed == member_dict(own), "WORKER_OWN_INSTALL_MISMATCH")
    return observed

def tool_readback(pg,slot=b.RECORD):
    got={}
    for n,expected in runtime_contract(slot)["tools"].items():
        raw=b.local(pg/n);need(b.pair(raw)==expected and raw[:2]==b"MZ","RUNTIME_SDK_EXECUTABLE_BYTES")
        pe=int.from_bytes(raw[0x3c:0x40],"little")
        need(raw[pe:pe+4]==b"PE\0\0" and raw[pe+4:pe+6]==b"\x64\x86","RUNTIME_SDK_AMD64")
        got[n]={"bytes":expected[0],"sha256":expected[1],"machine":"AMD64"}
    return got
def runtime_pin(port,provider,record,sdk,slot=b.RECORD):
    rc=runtime_contract(slot)
    return {"pgVersion":rc["version"],"serverVersionNum":rc["num"],"pgPort":port,"sdk":{"tools":member_dict(rc["tools"])},"sdkLocalDependency":{"required":["bin/libpq.dll","lib/pg_stat_statements.dll","share/extension/pg_stat_statements.control"]},
      "install":sorted(record),"innerMembers":member_dict(record),"dependency":{"install":sorted(provider),"innerMembers":member_dict(provider)},"smoke":SMOKE}
# An actual runtime failure was reduced to ACTUAL_RUNTIME_SCOPE_AND_CLEANUP
# although the bounded worker receipt was available. Keep only fixed diagnostic
# codes, type-safe observations and equality booleans; never return raw worker
# stdout/stderr, SQL, credential paths, module paths or arbitrary messages.
WORKER_PHASES={"RUNNER_TOKEN","VERIFY_WINDOWS_TOOLS","LOCAL_CLUSTER_PREFLIGHT","LOOPBACK_DB","STAGED_PACKAGE_AND_PGFR_RECORD","REPRESENTATIVE_PGFR_RECORD_API","PGFR_RECORD_FIXED_SNAPSHOT_HEALTH_CRON_SQL","PGFR_RECORD_ORIGINAL_DROP","STAGE_ORIGINALS","NETSH_EXCLUDED","DECLARED_PORT_OCCUPANCY","OWNED_LOOPBACK_BIND","ISOLATED_EGRESS","LOCALSERVICE_DIAGNOSTIC"}
WORKER_REASONS={"TOKEN_OR_PID","OWNED_SERVER_PID","INSTALLED_MEMBER_BYTES","SDK_LOCAL_DEP_REQUIRED","SDK_DEPENDENCY_LIVE_PIN","LOADED_CRON_PGSS_BINDING","FIXED_ORIGINAL_SQL","API_SESSION_ENDED","OWNED_BACKEND","PGFR_RECORD_ACTUAL_SNAPSHOT_CRON","MODULE_IDENTITY_CHANGED","PGFR_RECORD_ORIGINAL_CLEANUP","API_SESSION_EXIT","WINDOWS_OWNED_ROOT","LIVE_TOOL_PIN","LIVE_TOOL_VERSION","EGRESS_READBACK_REQUIRED","EGRESS_NOT_BOUND","DECLARED_LOOPBACK_PORT","DECLARED_LOOPBACK_BIND","POSTMASTER_EXIT","POSTMASTER_NOT_READY","SERVER_VERSION_SETTINGS","SMOKE_DB_NOT_EMPTY","INSTALLED_MEMBER_CHANGED","SDK_DEPENDENCY_CHANGED",
"TOOL_EXIT_POWERSHELL","TOOL_EXIT_PWSH","TOOL_EXIT_PSQL","TOOL_EXIT_PG_CTL","TOOL_EXIT_INITDB","TOOL_EXIT_PG_ISREADY","TOOL_EXIT_POSTGRES","TOOL_EXIT_PG_CONFIG","TimeoutExpired","ValueError","RuntimeError","FileNotFoundError","PermissionError","OSError","JSONDecodeError","KeyError","TypeError","Empty","ConnectionRefusedError","BrokenPipeError","UnicodeDecodeError","AttributeError"}
LAUNCHER_CODES={"STAGE_ACL","WORK_ACL","OWNED_CURRENT_RUN_SDK_REQUIRED","OWNED_COPIED_SDK_ACL_RESET","RUNTIME_PORT_PIN","NETSH_DYNAMIC","NETSH_DYNAMIC_FORMAT","DYNAMIC_RANGE_SHAPE","NETSH_EXCLUDED_FORMAT","EXCLUDED_RANGE_SHAPE","EXCLUDED_RANGE_UNPARSED_ROW","OBSERVED_PORT_EXCLUDED","DECLARED_PORT_OCCUPIED","ACTUAL_BIND_NOT_OBSERVED","FIREWALL_PROFILE_SET_EMPTY","FIREWALL_PROFILE_DISABLED","EFFECTIVE_RULE_NOT_UNIQUE","EFFECTIVE_APPLICATION_FILTER_NOT_UNIQUE","EFFECTIVE_ADDRESS_FILTER_NOT_UNIQUE","EFFECTIVE_RULE_MISMATCH","INCOMPLETE_FIREWALL_COVERAGE","LOCALSERVICE_ENTRY_MISSING","ISOLATED_WORKER_RECEIPT_MISSING","UNCLASSIFIED_LAUNCHER_EXCEPTION"}
LAUNCHER_STEPS={"OWNED_BASE_CREATE","OWNED_BASE_ACL","OWNED_WORK_CREATE","OWNED_WORK_ACL","PYTHON_DISCOVERY","SDK_PATH_CHECK","SDK_COPY","SDK_ACL_RESET","RUNTIME_INPUT_COPY","NETSH_AND_BIND","PWSH_DISCOVERY","FIREWALL","TASK_ACTION","TASK_REGISTER","TASK_START","TASK_WAIT","WORKER_RECEIPT"}
def bounded_worker_observation(worker,expected,exitcode):
    def obj(x):return x if type(x) is dict else {}
    def enum(x,allowed):return x if type(x) is str and x in allowed else None
    def boolean(x):return x if type(x) is bool else None
    def integer(x,lo=-2147483648,hi=4294967295):return x if type(x) is int and lo<=x<=hi else None
    def equiv(value,key):return value==expected[key] if type(value) is dict and key in expected else None
    d=obj(worker);r=obj(d.get("result"));stage=obj(d.get("stage"));port=obj(stage.get("runtimePortObservation"));eg=obj(d.get("egressProbe"))
    statuses={"PASS_REPRESENTATIVE_PGFR_RECORD_SNAPSHOT_CRON_AND_SQL","HOLD_NOT_RUN","SMOKE_INCOMPLETE","SMOKE_TIMEOUT","RUN_EVIDENCE_INCOMPLETE"}
    obs={"workerExitCode":integer(exitcode),"workerStatus":enum(r.get("status"),statuses),"workerPhase":enum(r.get("phase"),WORKER_PHASES),
         "workerReasonCode":enum(r.get("reasonCode"),WORKER_REASONS),"workerStageObserved":bool(stage),
         "checks":{"exitZero":exitcode==0 if type(exitcode) is int else None,
            "statusPass":r.get("status")=="PASS_REPRESENTATIVE_PGFR_RECORD_SNAPSHOT_CRON_AND_SQL" if type(r.get("status")) is str else None,
            "normalServerStopOrNotStarted":boolean(r.get("normalServerStopOrNotStarted")),"cleanupSafe":boolean(r.get("cleanupSafe")),
            "workspaceRemoved":boolean(d.get("workspaceRemoved")),"taskRemoved":boolean(d.get("taskRemoved")),"egressRulesRemoved":boolean(d.get("egressRulesRemoved")),
            "formalBindingCount":integer(d.get("formalBindingCount"),0,296),
            "actualRepresentativeSmokeRan":boolean(r.get("actualRepresentativeSmokeRan")),"smokeStarted":boolean(r.get("smokeStarted")),
            "launchCount":integer(r.get("launchCount"),0,10),"smokeExit":integer(r.get("smokeExit")),
            "installedBeforeExact":equiv(r.get("installedBefore"),"installedMembers"),"installedAfterExact":equiv(r.get("installedAfter"),"installedMembers"),
            "sdkBeforeExact":equiv(r.get("sdkDependencyBefore"),"localSdkDependency"),"sdkAfterExact":equiv(r.get("sdkDependencyAfter"),"localSdkDependency"),
            "netshObserved":boolean(port.get("netshObserved")),"actualBindObserved":boolean(port.get("actualBindObserved"))},
         "egress":{"step":enum(eg.get("step"),{"NOT_ENTERED","PROFILE_QUERY","PROFILE_CHECK","PREPARE_PROGRAM_LIST","RULE_CREATE","RULE_QUERY","APPLICATION_FILTER_QUERY","ADDRESS_FILTER_QUERY","RULE_COMPARE","ATTESTATION_WRITE","VERIFIED"}),
            "checkedRules":integer(eg.get("checkedRules"),0,8),"programIndex":integer(eg.get("programIndex"),0,3),"family":enum(eg.get("family"),{"IPv4","IPv6"}),
            "actualRangeCount":integer(eg.get("actualRangeCount"),0,256),"mismatches":[v for v in eg.get("mismatches",[]) if type(v) is str and v in {"PROGRAM","ACTION","DIRECTION","ENABLED","PROFILE","RANGE_COUNT","RANGE_VALUES"}][:7] if type(eg.get("mismatches")) is list else [],
            "cimStatusCode":integer(eg.get("cimStatusCode")),"cimNativeErrorCode":integer(eg.get("cimNativeErrorCode")),"sourceLine":integer(eg.get("sourceLine"),0,100000)}}
    sql=r.get("firstSqlState");obs["firstSqlState"]=sql if type(sql) is str and re.fullmatch("[0-9A-Z]{5}",sql) is not None else None
    failed=r.get("loopbackDbFailedChecks")
    obs["loopbackDbFailedChecks"]=[x for x in failed if type(x) is str and x in {"serverVersionNum","serverVersion","ownedDataDirectory","collateC","ctypeC","encodingUTF8","listenLoopbackOnly","connectedLoopbackOnly","preload","cronDb","cronWorkers"}][:11] if type(failed) is list else []
    launch=obj(d.get("launcherObservation"));failure=obj(launch.get("failure"))
    obs["launcher"]={"step":enum(launch.get("step"),LAUNCHER_STEPS),"taskState":enum(launch.get("taskState"),{"Disabled","Queued","Ready","Running","Unknown"}),
        "taskLastResult":integer(launch.get("taskLastResult")),"enteredObserved":boolean(launch.get("enteredObserved")),"workerReceiptObserved":boolean(launch.get("workerReceiptObserved")),
        "failureCode":enum(failure.get("reasonCode"),LAUNCHER_CODES),"failurePhase":enum(failure.get("phase"),WORKER_PHASES),
        "failureLine":integer(failure.get("scriptLine"),0,100000),
        "exceptionType":enum(failure.get("exceptionType"),{"RuntimeException","CmdletInvocationException","ActionPreferenceStopException","ParameterBindingException","CommandNotFoundException","ItemNotFoundException","IOException","UnauthorizedAccessException","InvalidOperationException","ArgumentException","FileNotFoundException","DirectoryNotFoundException","CimException","Win32Exception","NativeCommandExitException","OTHER"})}
    return obs
def run(a):
    out=None;work=None;c=None;started=False;cleanup=False;phase="PRIVATE_CONTEXT";worker=None;workerObservation=None
    try:
        c=module("private-context").context(a.expected_commit);slot=a.slot;rc=runtime_contract(slot);need(a.mode=="runtime_witness" and a.allow_pinned_get=="true","EXACT_RECORD_RUNTIME_MODE")
        token=os.environ.pop("PGEXTWIN_PROVIDER_READ_TOKEN",None)
        out=c["temp"]/("pgextwin-single-slot-final-"+c["run"]);out.mkdir(exist_ok=False)
        work=c["temp"]/("pgextwin-single-slot-work-"+c["run"]);work.mkdir(exist_ok=False)
        phase="PRIVATE_INPUT_RECEIPTS"
        ev=q.parse(raw(pathlib.Path(os.environ["GITHUB_EVENT_PATH"])));files=decode(ev["inputs"]["private_input_envelope"])
        fr=files["private-frame.json"];ar=files["approval.json"];rr={n:files["receipts/"+n+".json"] for n in RECEIPTS}
        m,approval,v,prior_sdk,provider,record=validate(c,fr,ar,rr,a.sdk_preflight,slot)
        guard_epoch=int(time.time());phase="ACTUAL_SDK_GET_AND_STAGE"
        stage=module("pgport-sdk-stage").download_and_stage(work,rc["major"],True)
        need(stage["actualStaticReceipt"]["actual"]==prior_sdk["actual"] and stage["originalDeleted"] is True and stage["sdkSha256"]==rc["sdksha"],"ACTUAL_RUNTIME_SDK_STATIC_IDENTITY")
        pg=work/"pgsql";sd=b.selected_sdk_map(ROOT,pg,slot);tools=tool_readback(pg,slot)
        phase="ACTUAL_FIXED_CRON_AND_RECORD_OUTPUTS"
        cr,co=b.fetch_provider_after_consumer_admission(ROOT,work,provider,approval,rr["producer-frame"],rr["producer-approval"],token)
        cron=b.install_cron_owned(ROOT,pg,raw(cr),provider,slot);cr.unlink();need(not cr.exists(),"OWNED_PROVIDER_ORIGINAL_DELETE");co["innerOwnedOriginalDeleted"]=True
        ri,ro=b.fetch_record_after_runtime_admission(ROOT,work,record,approval,rr["record-frame"],rr["record-approval"],provider,token)
        own=b.install_record_owned(ROOT,pg,ri,record,slot);del ri;del token
        need(b.selected_sdk_map(ROOT,pg,slot)==sd,"RUNTIME_SELECTED_SDK_UNCHANGED")
        installed={**cron,**own};need(len(installed)==12,"ACTUAL_RUNTIME_INSTALL_MEMBER_COUNT")
        ports=[r["testPort"] for r in q.parse(raw(ROOT/"build/metadata/postgresql.json"))["postgresql"] if r["major"]==rc["major"]]
        need(ports==[15432],"EXACT_DECLARED_RUNTIME_PORT");port=ports[0]
        pin=runtime_pin(port,cron,own,sd,slot)
        # Existing #245 fixed input SQL; exact original full and split hashes.
        fixed=BASE/"record16-runtime";full=raw(fixed/"functional.sql");before=raw(fixed/"functional-before-cleanup.sql");after=raw(fixed/"functional-cleanup.sql")
        need(full==before+after and b.fact(full)=={"bytes":SMOKE["bytes"],"sha256":SMOKE["sha256"]} and b.fact(before)==SMOKE["beforeCleanup"] and b.fact(after)==SMOKE["cleanup"],"EXACT_REVIEWED_RECORD_RUNTIME_SQL")
        sj={"installedMembers":member_dict(installed),"localSdkDependency":member_dict(sd),"tools":tools}
        pp=work/"runtime-pin.json";sp=work/"runtime-stage.json";rp=work/"runtime-worker-receipt.json";put(pp,packet(pin));put(sp,packet(sj))
        phase="OWNED_LOCALSERVICE_RUNTIME";started=True
        done=subprocess.run(["pwsh","-NoLogo","-NoProfile","-NonInteractive","-File",str(fixed/"run.ps1"),"-OwnedSdkRoot",str(pg),"-PinPath",str(pp),"-StagePath",str(sp),"-ResultPath",str(rp),"-Port",str(port),"-PgMajor",str(rc["major"])],cwd=ROOT,
          env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","SECRET","PASSWORD","SIGNING","PUBLISH"))},capture_output=True,timeout=750)
        need(rp.is_file(),"BOUNDED_RUNTIME_WORKER_RECEIPT_REQUIRED");worker=q.parse(w.local_read(rp))
        need(worker["repo"]==c["repo"] and worker["ref"]==c["ref"] and worker["commit"]==c["head"] and worker["run"]==c["run"] and worker["attempt"]==1 and worker["scope"]==rc["scope"],"ACTUAL_RUNTIME_WORKER_IDENTITY")
        result=worker["result"];actual=worker["stage"]
        workerObservation=bounded_worker_observation(worker,sj,done.returncode)
        need(done.returncode==0 and result["status"]=="PASS_REPRESENTATIVE_PGFR_RECORD_SNAPSHOT_CRON_AND_SQL" and result["normalServerStopOrNotStarted"] is True and result["cleanupSafe"] is True
          and worker["workspaceRemoved"] is True and worker["taskRemoved"] is True and worker["egressRulesRemoved"] is True and worker["formalBindingCount"]==0
          and result["actualRepresentativeSmokeRan"] is True and result["launchCount"]==1 and result["smokeExit"]==0
          and result["installedBefore"]==result["installedAfter"]==sj["installedMembers"] and result["sdkDependencyBefore"]==result["sdkDependencyAfter"]==sj["localSdkDependency"]
          and actual["runtimePortObservation"]["actualBindObserved"] is True and actual["runtimePortObservation"]["netshObserved"] is True,"ACTUAL_RUNTIME_SCOPE_AND_CLEANUP")
        phase="OWNED_OUTER_CLEANUP";module("owned-workspace-cleanup").remove_owned_workspace(work,c["temp"],c["run"],{});work=None;cleanup=True
        result["runtimeExecuted"]=True
        readback={"schema":"pgextwin.final-private-runtime-readback/v1","repo":c["repo"],"ref":c["ref"],"commit":c["head"],"run":c["run"],"attempt":1,"slot":slot,"mode":MODE,"scope":rc["scope"],
          "formalBindingCount":0,"stage":{"candidateInputManifestSha256":q.sha(fr),"candidateSourceHead":m["candidate_source_head"],"preflight":{"approvalRecordSha256":q.sha(ar),"issuedEpoch":approval["recorded_epoch"],"guardObservedEpoch":guard_epoch,"sdkPreflight":v["input_values"]["sdk_preflight"]},
          "effectiveRecipeSha256":m["effective_recipe_sha256"],"sdkSha256":rc["sdksha"],"sdkEntryCount":rc["entry_count"],"packageSha256":record["actual_inner_sha256"],"packageBytes":record["actual_inner_bytes"],
          "installedMembers":observed_own_members(actual,result,own),"localSdkDependency":actual["localSdkDependency"],"tools":tools,"runtimePortObservation":actual["runtimePortObservation"],
          "producerOutputDescriptorSha256":m["actual_record_output_descriptor_sha256"],"providerInputDescriptorSha256":m["actual_provider_descriptor_sha256"],"actualProviderReceipt":co,"actualRecordReceipt":ro},
          "result":result,"egressProbe":worker["egressProbe"],"workspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,"actualPriorOriginalsDeleted":True}
        put(out/"readback.json",packet(readback));print("ACTUAL_RECORD_BOUNDED_RUNTIME_WITNESS_ONLY");return 0
    except Exception as exc:
        if work is not None and (not started or (worker is not None and worker.get("workspaceRemoved") is True and worker.get("taskRemoved") is True and worker.get("egressRulesRemoved") is True)):
            try:module("owned-workspace-cleanup").remove_owned_workspace(work,c["temp"],c["run"],{});cleanup=True
            except Exception:cleanup=False
        if out is not None:
            reason=str(exc) if isinstance(exc,ValueError) and re.fullmatch("[A-Z0-9_]{1,100}",str(exc)) else type(exc).__name__
            failure={"status":"HOLD_NOT_RUN_OR_RESULT_UNVERIFIED","phase":phase,"reason":reason,"repo":c["repo"],"commit":c["head"],"ref":c["ref"],"run":c["run"],"attempt":1,"workspaceRemoved":cleanup,"actualRuntimeCertified":False,"formalBindingCount":0}
            if worker is not None:failure["workerCleanup"]={k:worker.get(k) for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")}
            if workerObservation is not None:failure["workerObservation"]=workerObservation
            if not (out/"readback.json").exists():put(out/"readback.json",packet(failure))
        print("HOLD_NOT_RUN_OR_RESULT_UNVERIFIED");return 2
def main():
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest="op",required=True)
    f=sub.add_parser("frame");f.add_argument("--expected-commit",required=True);f.add_argument("--slot",choices=b.RECORD_SLOTS,default=b.RECORD)
    for n in ("live-preflight","out")+tuple(n for n in RECEIPTS if n!="source"):f.add_argument("--"+n,type=pathlib.Path,required=True)
    f.add_argument("--winflex-receipt",type=pathlib.Path,help="Original host receipt (or PGEXTWIN_BRIDGE_WINFLEX_RECEIPT)")
    f.set_defaults(fn=frame)
    p=sub.add_parser("pack");p.add_argument("--expected-commit",required=True)
    for n in ("inputs","approval","output"):p.add_argument("--"+n,type=pathlib.Path,required=True)
    p.set_defaults(fn=pack)
    r=sub.add_parser("run")
    for n in ("expected-commit","allow-pinned-get","slot","mode","sdk-preflight"):r.add_argument("--"+n,required=True)
    r.set_defaults(fn=run);p=a.parse_args();return p.fn(p)
if __name__=="__main__":sys.exit(main())
