#!/usr/bin/env python3
"""Read-only execution entry for the exact existing 28 dependency edges.

Reuses the reviewed #590 provider/SDK comparator and #598 receipt composer,
joins one shared actual provider per slot to all its consumers, and returns
edge-level results. Historical observations are never final candidate bindings.
No build, extraction, network, install, dispatch, signing, or release.
"""
import argparse, hashlib, io, json, pathlib, platform, re, stat, types, zipfile, os, time
PIN = {
  "provider-sdk-lock.json": [
    130166,
    "4967273f64f43fc90bc87e3a76dfac2125b57de5ff7305318de03468d622f66b"
  ],
  "receipt-composition-lock.json": [
    14122,
    "3257a3b3f8586535d71cb54878deba525f55d346427d0cc1f172f855e3b13bff"
  ],
  "dependency-edges-28.json": [
    48508,
    "3558ee6449de7fe6f1e051fb21749c9e65f2de9d48127014e6eea5112be0dc8c"
  ],
  "compare-final-dependency-inputs.py": [
    8978,
    "c798781ba02a7eba62eb416cd48bfc0d4e7ea512a3b554ac7bdb14b655832453"
  ],
  "compose-host-and-bridge-receipts.py": [
    20616,
    "5f21a4d9e5ed9ed1c5ff4212aef96fac2ebae23e5cd0e74755e675aada10d1b0"
  ]
}
CORRECTED_PRODUCER_NAME = "review-final-private-build-output.py"
CORRECTED_PRODUCER_PIN = [21466, "f18d5ced499c3f2b3d1976c0077fa89191e8c2780526c280d646c6e1a7b2b89f"]
MAX_JSON = 4 * 1024 * 1024
MAX_PACKAGE = 256 * 1024 * 1024
PG = ("15", "16", "17", "18")
SHA = re.compile(r"[a-f0-9]{64}\Z")

class Hold(ValueError): pass
def need(ok, code):
    if not ok: raise Hold(code)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def desc(raw): return [len(raw), sha(raw)]
def canon(value): return sha(json.dumps(value, sort_keys=True, separators=(",",":")).encode())
def parse(raw):
    def pairs(items):
        out={}
        for k,v in items:
            need(k not in out,"DUPLICATE_JSON_KEY")
            out[k]=v
        return out
    def invalid(_): raise Hold("NONFINITE_JSON")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)
def local(path):
    need(path.is_absolute(),"ABSOLUTE_LOCAL_PATH_REQUIRED")
    if platform.system()=="Windows":
        need(re.fullmatch(r"[A-Za-z]:[\\/][^:]+",str(path)) is not None,"LOCAL_DRIVE_PATH_REQUIRED")
    for p in (path,*path.parents):
        st=p.lstat()
        need(not stat.S_ISLNK(st.st_mode) and not getattr(st,"st_file_attributes",0)&0x400,"REPARSE_COMPONENT")
    st=path.lstat()
    need(stat.S_ISREG(st.st_mode),"REGULAR_FILE_REQUIRED")
    return st
def signature(st): return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
def read(path, limit):
    p=pathlib.Path(path); before=local(p)
    need(0<before.st_size<=limit,"BOUNDED_FILE_SIZE")
    with p.open("rb") as f:
        need(signature(os.fstat(f.fileno()))==signature(before),"FILE_CHANGED")
        raw=f.read(limit+1)
        need(signature(os.fstat(f.fileno()))==signature(before),"FILE_CHANGED")
    need(len(raw)==before.st_size and signature(local(p))==signature(before),"FILE_CHANGED")
    return raw
def module(name,raw):
    m=types.ModuleType(name.removesuffix(".py").replace("-","_"))
    exec(compile(raw,name,"exec"),m.__dict__)
    return m
def contract_bytes(raw):
    need(set(raw)==set(PIN),"REVIEWED_INPUT_SET")
    for name,expected in PIN.items():
        need(desc(raw[name])==expected,"REVIEWED_HELPER_OR_LOCK_CHANGED")
    provider=module("compare-final-dependency-inputs.py",raw["compare-final-dependency-inputs.py"])
    composer=module("compose-host-and-bridge-receipts.py",raw["compose-host-and-bridge-receipts.py"])
    bridge=parse(raw["provider-sdk-lock.json"])
    host=parse(raw["receipt-composition-lock.json"])
    reviewed_edges=parse(raw["dependency-edges-28.json"])["rows"]
    g=bridge["retainedBridgeLock"]
    provider.edge_inventory(g)
    composer.inventory(host,bridge)
    providers={x["provider_slot_key"]:x for x in g["providers"]}
    consumers={x["consumer_slot_key"]:x for x in g["consumers"]}
    sdk={str(x["pg_major"]):x for x in g["sdk"]}
    historical={x["slot"]:x for x in host["historicalConsumerReceipts"]}
    expected={}
    for slot,c in consumers.items():
        for p in c["central_provider_keys"]:
            expected[f"{slot}<-provider:{p}"]=(slot,p,"central")
        if slot.startswith("pgfr_"):
            key=str(c["sdk_major"])
            expected[f"{slot}<-sdk:{key}"]=(slot,key,"selected")
    need(len(expected)==len(reviewed_edges)==len({r["key"] for r in reviewed_edges})==28
         and set(expected)=={r["key"] for r in reviewed_edges},"EXACT_REVIEWED_EDGE_SET")
    for r in reviewed_edges:
        slot,p,kind=expected[r["key"]]
        need(r["consumer"]==slot and r["pgMajor"]==consumers[slot]["sdk_major"] and
             r["provider"]==(p if kind=="central" else "sdk:"+p) and
             r["unit"]==("CENTRAL_PROVIDER_DEPENDENCY_EDGE" if kind=="central" else "SELECTED_SDK_MEMBER_DEPENDENCY_EDGE"),
             "REVIEWED_EDGE_IDENTITY")
    return provider,composer,bridge,host,providers,consumers,sdk,historical,expected
def contract(directory):
    return contract_bytes({n:read(pathlib.Path(directory)/n, MAX_JSON) for n in PIN})
def only_known(m,keys):
    need(type(m) is dict and set(m)<=set(keys),"UNKNOWN_OR_WRONG_SLOT_INPUT")
def err(e):
    # Never return raw receipt contents, local absolute paths or exception messages.
    return str(e) if isinstance(e,Hold) else type(e).__name__
ERRORS=(ValueError,TypeError,KeyError,AttributeError,StopIteration,OSError,RuntimeError,zipfile.BadZipFile)
def int_eq(value, expected):
    return type(value) is int and type(expected) is int and value==expected
def positive_int(value):
    return type(value) is int and value>0
def nonnegative_int(value):
    return type(value) is int and value>=0
def is_sha(value):
    return type(value) is str and SHA.fullmatch(value) is not None
def is_head(value):
    return type(value) is str and re.fullmatch(r"[a-f0-9]{40}",value) is not None
def run_id(value):
    # The independent GitHub locator uses an integer; the bounded JSON readback
    # records the canonical decimal string. Accept only these two exact forms.
    if positive_int(value):return str(value)
    if type(value) is str and re.fullmatch(r"[1-9][0-9]*",value):return value
    raise Hold("RUN_ID_REPRESENTATION")
def strict_identity(identity):
    need(type(identity) is dict and positive_int(identity["outerBytes"]) and is_sha(identity["outerSha256"]) and
         is_head(identity["head"]) and int_eq(identity["attempt"],1),"STRICT_RUN_OUTER_IDENTITY")
    run_id(identity["run"])
def strict_member(member):
    need(type(member) is dict and nonnegative_int(member["bytes"]) and is_sha(member["sha256"]),
         "STRICT_RUNTIME_MEMBER_DESCRIPTOR")
def strict_map(value):
    need(type(value) is dict,"STRICT_RUNTIME_MEMBER_MAP")
    for item in value.values():strict_member(item)
def strict_runtime_receipt(d,identity,slot):
    # #598's comparison functions use Python value equality. Enforce the
    # existing wire types before their arithmetic/equality so True/1.0/"1"
    # cannot become genuine count/attempt/bytes or worker observations.
    strict_identity(identity)
    need(type(d["run"]) is str and run_id(d["run"])==run_id(identity["run"]) and
         int_eq(d["attempt"],1) and d["commit"]==identity["head"] and int_eq(d["formalBindingCount"],0),
         "STRICT_RUNTIME_RUN_ATTEMPT_FORMAL")
    s=d["stage"];r=d["result"];p=s["preflight"]
    need(positive_int(s["sdkEntryCount"]) and is_sha(s["sdkSha256"]) and positive_int(p["issuedEpoch"]) and
         is_sha(p["approvalRecordSha256"]),"STRICT_RUNTIME_SDK_AND_APPROVAL_EPOCH")
    for value in (s["installedMembers"],r["installedBefore"],r["installedAfter"]):strict_map(value)
    if slot.startswith("pgfr_"):
        for value in (s["localSdkDependency"],r["sdkDependencyBefore"],r["sdkDependencyAfter"]):strict_map(value)
    else:
        strict_member(s["derivedLibpqZipMember"])
        z=r["runnerResult"]
        need(int_eq(z["executed"],1) and int_eq(z["passed"],1) and int_eq(z["exitStatus"],0),
             "STRICT_TIMESERIES_REGRESS_COUNTS")
    for name in ("moduleBefore","moduleAfter"):
        v=r.get(name)
        if slot.startswith("pgfr_") or v is not None:
            need(type(v) is dict and positive_int(v["pid"]) and positive_int(v["processCreatedUtcTicks"]) and
                 positive_int(r["backendPid"]),"STRICT_OWNED_MODULE_PID_AND_CREATION")
def strict_runtime_approval(a,fr,d):
    p=d["stage"]["preflight"]
    need(int_eq(a["attempt"],1) and positive_int(a["recorded_epoch"]) and
         int_eq(a["recorded_epoch"],p["issuedEpoch"]) and positive_int(a["repository_id"]) and
         int_eq(a["repository_id"],fr["workflow"]["repository_id"]),"STRICT_RUNTIME_APPROVAL_NUMERIC_FIELDS")
def strict_sdk_receipt(d,spec,sdk):
    a=d["actual"]
    # Same exact existing #598 static-intake output fields, not a new gate.
    need(d["schema"]=="pgextwin.static-local-original-receipt/v1" and d["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and
         d["platformObserved"]=="Windows" and d["key"]==spec["key"] and int_eq(d["formalBindingCount"],0) and
         d["executedOriginal"] is False and d["actualRuntimeBound"] is False and
         type(a["archive"]) is dict and set(a["archive"])=={"bytes","sha256"} and
         int_eq(a["archive"]["bytes"],spec["bytes"]) and a["archive"]["sha256"]==spec["sha256"] and
         int_eq(a["entryCount"],spec["entryCount"]) and int_eq(a["selectedMemberCount"],spec["selectedMemberCount"]) and
         a["selectedMemberRosterSha256"]==sdk["member_roster_sha256"],"EXISTING_ACTUAL_598_SDK_RECEIPT_REQUIRED")
    actual=a["coreMembers"];expected={x["path"]:[x["bytes"],x["sha256"]] for x in (spec["postgresMember"],spec["importMember"])}
    need(type(actual) is dict and set(actual)==set(expected),"STRICT_SDK_CORE_MEMBER_SET")
    for k,want in expected.items():
        got=actual[k]
        need(type(got) is list and len(got)==2 and int_eq(got[0],want[0]) and got[1]==want[1],"STRICT_SDK_CORE_MEMBER_DESCRIPTOR")
def strict_producer_record(rr,d,approval,key,raw_sha,raw_size,roster,pr_sha,ar_sha,genuine_sha):
    # #618 already reviewed the original build-only evidence. Its reported summary
    # must agree with the original's actual build-only/cleanup/approval fields.
    need(rr["status"]=="BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL" and rr["scopeOnly"]=="BUILD_COMPARE" and
         rr["slot_key"]==key and int_eq(rr["formalBindingCount"],0) and rr["runtimeCertified"] is False and
         int_eq(rr["candidateArchiveBytes"],raw_size),"EXISTING_618_PROVIDER_REVIEW_REQUIRED")
    r=d["result"];s=d["stage"];p=s["preflight"]
    need(d["schema"]=="pgextwin.final-private-build-readback/v1" and d["slot"]==key and d["mode"]=="BUILD_COMPARE" and
         type(d["run"]) is str and type(rr["run"]) is str and run_id(d["run"])==run_id(rr["run"]) and
         is_head(rr["head"]) and d["commit"]==rr["head"] and
         int_eq(d["attempt"],1) and int_eq(d["formalBindingCount"],0) and
         r["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and int_eq(r["buildExit"],0) and r["runtimeExecuted"] is False and
         r["normalServerStopOrNotStarted"] is True and r["cleanupSafe"] is True and
         all(d[k] is True for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")),
         "STRICT_ORIGINAL_BUILD_ONLY_SCOPE_CLEANUP")
    need(s["packageSha256"]==rr["candidateArchiveSha256"]==raw_sha and int_eq(s["packageBytes"],raw_size) and
         s["installedMemberRosterSha256"]==rr["comparison"]["candidateInstallRosterSha256"]==roster and
         rr["readbackSha256"]==pr_sha,"ACTUAL_PROVIDER_OUTPUT_AND_ORIGINAL_APPROVAL_JOIN")
    need(approval["schema"]=="pgextwin.final-candidate-private-approval/v1" and approval["slot_key"]==key and
         approval["mode"]=="BUILD_COMPARE" and approval["scope"]==d["scope"] and approval["workflow_head"]==d["commit"] and
         approval["workflow_ref"]==d["ref"] and int_eq(approval["attempt"],1) and positive_int(approval["recorded_epoch"]) and
         int_eq(approval["recorded_epoch"],p["issuedEpoch"]) and approval["approved"] is True and approval["no_formal_actions"] is True and
         p["approvalRecordSha256"]==rr["approvalFileSha256"]==ar_sha==genuine_sha,
         "STRICT_ACTUAL_PRODUCER_APPROVAL")

def inventory_rows(g):
    return [{"edge":k,"consumer":v[0],"provider":v[1] if v[2]=="central" else "sdk:"+v[1],
             "kind":v[2],"status":"HOLD_ACTUAL_FINAL_INPUTS_NOT_SUPPLIED","formalBindingCount":0}
            for k,v in sorted(g.items())]
def historical_review(c,inputs):
    pcmp,comp,bridge,host,providers,consumers,sdk,hist,g=c
    need(set(inputs)=={"providers","consumers","sdkArchives"},"HISTORICAL_INPUT_FIELDS")
    only_known(inputs["providers"],providers);only_known(inputs["consumers"],consumers)
    only_known(inputs["sdkArchives"],sdk)
    pmap={};pstatus={};rstatus={};sstatus={}
    for key,spec in providers.items():
        if key not in inputs["providers"]:
            pstatus[key]={"status":"MISSING_RETAINED_PROVIDER"};continue
        try:
            raw=read(inputs["providers"][key],MAX_PACKAGE)
            result,_=pcmp.provider_old(raw,spec)
            m=result["verified_install_roster"]
            need(m==bridge["actualRetainedProviderInstallMembers"][key],"PROVIDER_LOCK_MAP_MISMATCH")
            pmap[key]=m
            pstatus[key]={"status":"MATCH_RETAINED_PROVIDER","artifactId":spec["retained_artifact_id"],
                          "installMemberCount":len(m),"outerSha256":result["retained_outer_sha256"],
                          "innerSha256":result["retained_inner_sha256"],"installRosterSha256":canon(m)}
        except ERRORS as e:pstatus[key]={"status":"HOLD_RETAINED_PROVIDER","reason":err(e)}
    for key,spec in sdk.items():
        if key not in inputs["sdkArchives"]:
            sstatus[key]={"status":"MISSING_ACTUAL_WHOLE_SDK_ARCHIVE"};continue
        try:
            path=pathlib.Path(inputs["sdkArchives"][key]); local(path)
            result=pcmp.verify_sdk(path,spec)
            sstatus[key]={"status":"MATCH_ACTUAL_WHOLE_SDK_ARCHIVE","selectedMemberCount":result["actualSelectedMemberCount"],
                          "archiveSha256":result["actualArchiveSha256"],"selectedRosterSha256":result["actualSelectedRosterSha256"]}
        except ERRORS as e:sstatus[key]={"status":"HOLD_WHOLE_SDK_ARCHIVE","reason":err(e)}
    for key,cs in consumers.items():
        if key not in inputs["consumers"]:
            rstatus[key]={"status":"MISSING_HISTORICAL_CONSUMER_RECEIPT"};continue
        try:
            strict_identity(hist[key])
            d,digest=comp.read_receipt(pathlib.Path(inputs["consumers"][key]),hist[key])
            strict_runtime_receipt(d,hist[key],key)
            # Verify with the actual measured provider maps wherever present; a locked
            # historical map may describe the remaining receipt, never close that edge.
            maps={p:pmap.get(p,bridge["actualRetainedProviderInstallMembers"][p]) for p in cs["central_provider_keys"]}
            evidence=comp.check_consumer(d,cs,maps,sdk[str(cs["sdk_major"])])
            evidence_ok=evidence["historicOrFinalScopeObserved"] and evidence["cleanupObserved"] and evidence["ownInstalledMapExact"]
            rstatus[key]={"status":"HISTORICAL_RECEIPT_REVIEWED" if evidence_ok else "HOLD_HISTORICAL_SCOPE",
                          "artifactId":hist[key]["artifactId"],"run":hist[key]["run"],
                          "readbackSha256":digest,"evidence":evidence}
        except ERRORS as e:rstatus[key]={"status":"HOLD_HISTORICAL_CONSUMER_RECEIPT","reason":err(e)}
    edges=inventory_rows(g)
    for row in edges:
        k=row["edge"];slot,p,kind=g[k]; r=rstatus[slot]
        if r["status"]!="HISTORICAL_RECEIPT_REVIEWED":
            row.update(status="HOLD_HISTORICAL_CONSUMER",consumerStatus=r["status"]);continue
        e=r["evidence"]
        if kind=="central":
            obs=next(x for x in e["providerEdges"] if x["provider"]==p)
            matched=p in pmap and obs["exactRuntimeMemberMap"]
            row.update(status=("MATCH_HISTORICAL_ACTUAL_PROVIDER_AND_RUNTIME" if matched else
                               "HOLD_HISTORICAL_PROVIDER_OR_RUNTIME_MAP"),
                       providerActualOriginalVerified=p in pmap,consumerRuntimeMapExact=obs["exactRuntimeMemberMap"],
                       before=obs["before"],after=obs["after"])
        else:
            raw=sstatus[p]["status"]=="MATCH_ACTUAL_WHOLE_SDK_ARCHIVE"
            observed=e["sdkRuntimeMemberMapsExact"] and e["ownedModuleWitnessExact"]
            row.update(status=("MATCH_HISTORICAL_SDK_ARCHIVE_AND_RUNTIME" if raw and observed else
                               "HISTORICAL_SDK_RUNTIME_OBSERVED_WHOLE_ARCHIVE_HOLD" if observed else
                               "HOLD_HISTORICAL_SDK_RUNTIME"),wholeSdkArchiveVerified=raw,
                       selectedSdkRuntimeMapObserved=observed,selectedSdkObservations=e["sdkSelectedObservationsExact"])
    ordinary={k:bool(v.get("evidence",{}).get("sdkRuntimeMemberMapsExact")) for k,v in rstatus.items() if k.startswith("timeseries|")}
    return {"mode":"HISTORICAL_READ_ONLY","edges":edges,"providerInputs":pstatus,"consumerReceipts":rstatus,
            "sdkArchives":sstatus,
            "providerOriginalsVerified":len(pmap),"providerInstallMembersVerified":sum(map(len,pmap.values())),
            "consumerReceiptsReviewed":sum(v["status"]=="HISTORICAL_RECEIPT_REVIEWED" for v in rstatus.values()),
            "centralHistoricalActualMemberJoins":sum(r["status"]=="MATCH_HISTORICAL_ACTUAL_PROVIDER_AND_RUNTIME" for r in edges),
            "selectedSdkHistoricalRuntimeObserved":sum(r.get("selectedSdkRuntimeMapObserved") is True for r in edges),
            "selectedSdkHistoricalWholeArchiveJoins":sum(r["status"]=="MATCH_HISTORICAL_SDK_ARCHIVE_AND_RUNTIME" for r in edges),
            "actualSdkWholeArchivesVerified":sum(v["status"]=="MATCH_ACTUAL_WHOLE_SDK_ARCHIVE" for v in sstatus.values()),
            "ordinaryTimeseriesSdkRuntimeObserved":sum(ordinary.values()),
            "actualFinalReviewableEdges":0,"formalBindingCount":0,"dispatches":0}
def reviewed_provider_material(c,key,raw,pr,ar,rr,genuine_sha,package_path):
    """Check the actual original material/result tuple; used by the connected reviewer."""
    pcmp,comp,bridge,host,providers,consumers,sdk,hist,g=c
    p=providers[key]
    result=pcmp.compare_final(raw,p,bridge["actualRetainedProviderInstallMembers"][key])
    strict_producer_record(rr,parse(pr),parse(ar),key,sha(raw),len(raw),result["actualInstallRosterSha256"],
                           sha(pr),sha(ar),genuine_sha)
    return {"slot":key,"packagePath":package_path,"inner":sha(raw),"roster":result["actualInstallRosterSha256"],
            "producerReadback":sha(pr),"producerApproval":sha(ar),"comparison":result}

def reviewed_provider(c,key,values):
    """Legacy summary reader for prior component regression tests.
    It does not prove the current corrected producer review executed, and the
    final batch no longer accepts this function as its producer admission.
    """
    need(set(values)=={"package","producerReadback","producerApproval","producerReview","genuineApprovalSha256"},
         "FINAL_PROVIDER_INPUT_FIELDS")
    return reviewed_provider_material(c,key,read(values["package"],MAX_PACKAGE),
                 read(values["producerReadback"],MAX_JSON),read(values["producerApproval"],MAX_JSON),
                 parse(read(values["producerReview"],MAX_JSON)),values["genuineApprovalSha256"],values["package"])

def corrected_producer_module(raw):
    need(desc(raw)==CORRECTED_PRODUCER_PIN,"EXACT_CORRECTED_622_REVIEWER_REQUIRED")
    return module(CORRECTED_PRODUCER_NAME,raw)

def connected_inventory(bridge_contract,build_module,build_contract):
    # The corrected single-slot verifier owns the source/recipe/host/approval
    # semantics. Run its ordinary inventory and use the exact already-reviewed
    # action plan, not an invented order or a list inferred from ZIP filenames.
    build_inventory=build_module.inventory(build_contract[0],build_contract[3],
                       build_contract[4],build_contract[5],build_contract[6])
    bridge_providers=bridge_contract[4]
    plan_rows=[row for row in build_contract[3]["actions"] if row["central_provider"]]
    rows={row["slot_key"]:row for row in plan_rows}
    need(len(rows)==len(plan_rows)==12 and set(rows)==set(bridge_providers),"EXACT_SHARED_PRODUCER_GRAPH")
    need(build_contract[5]==bridge_contract[2] and build_contract[6]==bridge_contract[3],"SHARED_EXACT_PROVIDER_HOST_LOCKS")
    for key,row in rows.items():
        need(row["kind"]=="BUILD_COMPARE" and all(p in rows and rows[p]["sequence"]<row["sequence"] and
             p.rsplit("|",1)[1]==key.rsplit("|",1)[1] for p in row["depends_on_provider_slots"]),
             "EXISTING_PRODUCER_ORDER")
    need(sum(len(row["depends_on_provider_slots"]) for row in rows.values())==4,"EXACT_EXISTING_PRODUCER_DEPENDENCIES")
    return rows,build_inventory

def strict_runtime_frame_numbers(fr,row,plan):
    sd=fr["sdk"];wanted=row["sdk_expected"];host=fr["host"];win=plan["sourceExtras"]["winflex"]
    need(int_eq(sd["bytes"],wanted["bytes"]) and int_eq(sd["entry_count"],wanted["entryCount"]) and
         int_eq(host["winflex_archive_bytes"],win["bytes"]) and int_eq(host["winflex_exe_bytes"],win["exeBytes"]),
         "STRICT_EXISTING_RUNTIME_FRAME_SDK_TOOLCHAIN_FIELDS")
    if row["selected_SDK_edge"]:
        need(int_eq(sd["selected_member_count"],wanted["selectedPgfrMemberCount"]),
             "STRICT_EXISTING_RUNTIME_FRAME_SELECTED_SDK_COUNT")
    pre=fr["live_preflight_record"]
    need(all(int_eq(pre[k],0) for k in ("active_or_queued_runs","branch_prior_runs","secrets","variables","environments")) and
         int_eq(pre["attempt"],1),"STRICT_EXISTING_RUNTIME_PREFLIGHT_COUNTS")
    names=fr["workflow"]["verified_dispatch_input_names"]
    need(type(names) is list and all(type(v) is str for v in names) and len(names)==len(set(names)),
         "STRICT_EXISTING_WORKFLOW_INPUT_NAME_SET")

def runtime_locator(record):
    """Use the existing independent actual private Run observation (#622 shape)
    to construct the #598 bounded ZIP locator without copying a second identity.
    """
    need(record["schema"]=="pgextwin.private-single-slot-run-observation/v1" and
         record["status"]=="completed" and record["conclusion"]=="success" and
         positive_int(record["artifactBytes"]) and is_sha(record["artifactSha256"]),
         "ACTUAL_RUNTIME_SUCCESS_RUN_ARTIFACT_REQUIRED")
    run_id(record["artifactId"])
    result={"run":record["run"],"head":record["head"],"attempt":record["attempt"],
            "outerBytes":record["artifactBytes"],"outerSha256":record["artifactSha256"]}
    for k in ("outerBytes","outerSha256"):
        if k in record:
            need(type(record[k]) is type(result[k]) and record[k]==result[k],"CONTRADICTORY_RUNTIME_ARTIFACT_IDENTITY")
    if record.get("expectedReadbackSha256") is not None:
        need(is_sha(record["expectedReadbackSha256"]),"STRICT_EXPECTED_RUNTIME_READBACK_SHA")
        result["expectedReadbackSha256"]=record["expectedReadbackSha256"]
    strict_identity(result)
    return result

def runtime_frame_review(build_module,build_contract,slot,v,frame_raw,approval_raw,d,pmap,own_sha,record):
    """Replay the existing #592 *runtime* preparation against the observed
    guard clock, and compare the same actual bound input receipts used by
    #622. No new runtime suite, host proof or approval is invented here.
    """
    prep,_,_,plan,_,_,_=build_contract
    row=next(r for r in plan["actions"] if r["slot_key"]==slot)
    mode="BOUNDED_RUNTIME_WITNESS" if row["kind"]=="BUILD_COMPARE" else "BRIDGE_WITNESS"
    fr=parse(frame_raw);ap=parse(approval_raw);fsha=sha(frame_raw);ash=sha(approval_raw)
    need(type(fr.get("host")) is dict and type(fr.get("sdk")) is dict and
         type(fr.get("live_preflight_record")) is dict,"EXISTING_RUNTIME_HOST_SDK_PREFLIGHT_FRAME_REQUIRED")
    strict_runtime_frame_numbers(fr,row,plan)
    wf=fr["workflow"]
    need(record["repository"]==wf["repository"] and int_eq(record["repositoryId"],wf["repository_id"]) and
         record["repositoryVisibility"]=="private" and record["workflowPath"]==wf["path"] and
         record["head"]==wf["head"] and record["ref"]==wf["ref"] and record["event"]=="workflow_dispatch" and
         run_id(record["run"])==d["run"] and int_eq(record["attempt"],1),
         "INDEPENDENT_ACTUAL_RUNTIME_RUN_REF_HEAD_REPO_ATTEMPT")
    p=d["stage"]["preflight"]
    # Existing live guest guard observation; don't replace it with approval
    # time, current wall clock, or a synthesized fresh capsule.
    guard=p.get("guardObservedEpoch")
    start=record["runStartedEpoch"]
    now=int(time.time())
    need(positive_int(start) and start<=now+60 and positive_int(guard) and start-60<=guard<=now+60,
         "OBSERVED_RUNTIME_GUARD_CLOCK_REQUIRED")
    prior=prep.time
    try:
        prep.time=types.SimpleNamespace(time=lambda:guard)
        proposal=prep.validate_future(plan,row,mode,fr,fsha,ap,ash)
    except (ValueError,KeyError,TypeError,AttributeError):
        raise Hold("EXISTING_592_RUNTIME_FRAME_OR_APPROVAL_INVALID") from None
    finally:
        prep.time=prior
    need(p.get("sdkPreflight")==proposal["input_values"]["sdk_preflight"],"ACTUAL_RUNTIME_APPROVAL_CAPSULE")
    # Additional actual stage echoes, if emitted, must not contradict the
    # approval-bound frame. They are not a newly mandatory receipt schema.
    stage=d["stage"]
    expected={
        "candidateInputManifestSha256":fsha,"candidateSourceHead":fr["candidate_source_head"],
        "effectiveRecipeSha256":fr["effective_recipe_sha256"],"extensionUpstreamCommit":fr["extension_upstream_commit"],
        "sourceReceiptSha256":fr["actual_source_archive_or_checkout_receipt_sha256"],
        "toolchainReceiptSha256":fr["actual_toolchain_receipt_sha256"],
        "noticeInputRosterSha256":fr["actual_notice_input_roster_sha256"],
        "sdkIntakeReceiptSha256":fr["sdk"]["actual_intake_receipt_sha256"],
        "reviewedWorkflowRawSha256":fr["workflow"]["reviewed_workflow_raw_sha256"],
        "transportReceiptSha256":fr["host"]["private_transport_receipt_sha256"],
        "isolationPreflightSha256":fr["host"]["approved_isolation_preflight_sha256"],
        "winflexHostIntakeReceiptSha256":fr["host"]["winflex_host_intake_receipt_sha256"],
    }
    need(all(stage[k]==want for k,want in expected.items() if k in stage),"RUNTIME_STAGE_FRAME_POINTER_MISMATCH")
    wf=fr["workflow"];host=fr["host"]
    refs={"reviewed_workflow":wf["reviewed_workflow_raw_sha256"],
          "source":fr["actual_source_archive_or_checkout_receipt_sha256"],
          "toolchain":fr["actual_toolchain_receipt_sha256"],
          "transport":host["private_transport_receipt_sha256"],
          "isolation":host["approved_isolation_preflight_sha256"],
          "winflex":host["winflex_host_intake_receipt_sha256"]}
    paths=v["receiptFiles"]
    need(type(paths) is dict and set(paths)==set(refs),"EXISTING_RUNTIME_BOUND_RECEIPTS_REQUIRED")
    raws={k:read(path,MAX_JSON) for k,path in paths.items()}
    need(all(sha(raws[k])==want for k,want in refs.items()),"ACTUAL_RUNTIME_BOUND_RECEIPT_BYTES")
    raw_workflow=raws["reviewed_workflow"]
    need(hashlib.sha1(b"blob "+str(len(raw_workflow)).encode()+b"\0"+raw_workflow).hexdigest()==wf["reviewed_workflow_git_blob"],
         "ACTUAL_RUNTIME_REVIEWED_WORKFLOW_BYTES")
    # Exactly the corrected #622 static-port boundary; this is not an actual
    # PGPORT bind requirement or an independently added runtime gate.
    try:build_module.reject_static_pgport_isolation(raws["isolation"])
    except build_module.Hold as exc:
        if str(exc)=="STATIC_PGPORT_REPORT_IS_NOT_ACTUAL_ISOLATION_RECEIPT":
            raise Hold("STATIC_PGPORT_REPORT_IS_NOT_ACTUAL_ISOLATION_RECEIPT") from None
        raise

    own=fr["actual_final_package"]
    need(own["actual_inner_sha256"]==own_sha,"RUNTIME_OWN_PRODUCER_PACKAGE_IDENTITY")
    if slot.startswith("pgfr_record|"):
        reviewed=pmap[slot]
        need((own["actual_inner_sha256"],own["actual_install_roster_sha256"],
              own["actual_producer_readback_sha256"],own["true_producer_approval_rehash"])==
             (reviewed["inner"],reviewed["roster"],reviewed["producerReadback"],reviewed["producerApproval"]),
             "RUNTIME_RECORD_OWN_PRODUCER_TUPLE_MISMATCH")
    else:
        # Ordinary producer output for the eight witness rows is independently
        # reviewed by the standard existing route, not a #622 BUILD_COMPARE
        # row. Join the actual preserved raw identities, not a fake #622 result.
        pr=read(v["ownProducerReadback"],MAX_JSON);ar=read(v["ownProducerApproval"],MAX_JSON)
        need(sha(pr)==own["actual_producer_readback_sha256"] and
             sha(ar)==own["true_producer_approval_rehash"]==v["ownGenuineProducerApprovalSha256"],
             "RUNTIME_OWN_PRODUCER_ORIGINAL_APPROVAL_OR_READBACK_MISMATCH")
    return {"frameSha256":fsha,"approvalSha256":ash}

def observation_key_facts(record):
    # Existing independent single-slot Run/artifact locators. Reusing an
    # already reviewed provider is allowed; different operations cannot
    # claim the same immutable Run attempt or artifact in one repository.
    return {"repositoryId":record["repositoryId"],"run":run_id(record["run"]),
            "attempt":record["attempt"],"artifactId":run_id(record["artifactId"]),
            "artifactSha256":record["artifactSha256"],"artifactBytes":record["artifactBytes"],
            "head":record["head"],"ref":record["ref"]}

def conflicting_observations(observations):
    owners={}
    for owner,ob in observations.items():
        for key in (("run",ob["repositoryId"],ob["run"],ob["attempt"]),
                    ("artifact",ob["repositoryId"],ob["artifactId"])):
            owners.setdefault(key,set()).add(owner)
    return set().union(*(members for members in owners.values() if len(members)>1))

def require_exact_runtime_installed_paths(c,k,d,pmap,provider_keys):
    # #598 already verifies every owned/provider member's actual bytes, but
    # its select_match is subset-based. These before/after maps represent
    # the extension and central provider install roster; the SDK witnesses
    # have separate fields. Do not let an unmodeled installed member hide in
    # an otherwise matching subset.
    pcmp=c[0]
    expected=set(d["stage"]["installedMembers"])
    for pk in provider_keys:
        p=pmap[pk];raw=read(p["packagePath"],MAX_PACKAGE)
        need(sha(raw)==p["inner"],"SHARED_PROVIDER_CHANGED_DURING_PATH_SET_REVIEW")
        facts=pcmp.closed_roster(raw,allow_dirs=True)
        expected.update(n for n in facts if pcmp.INSTALL.fullmatch(n))
    # Each package separately has a Windows case-insensitive namespace.
    # Apply that same existing identity rule to the combined install map:
    # distinct spellings cannot represent two distinct Windows member paths.
    # An identical exact spelling still uses the existing shared-byte checks.
    need(len({n.casefold() for n in expected})==len(expected),
         "RUNTIME_INSTALLED_WINDOWS_PATH_ALIAS")
    before=set(d["result"]["installedBefore"]);after=set(d["result"]["installedAfter"])
    need(before==after==expected,"RUNTIME_INSTALLED_MEMBER_PATH_SET_MISMATCH")

def connected_reviewer(bridge_contract,build_module,build_contract,inputs):
    rows,_=connected_inventory(bridge_contract,build_module,build_contract)
    cache={}
    active=set()
    provider_values=inputs["providers"]
    # A shared producer is actually reviewed once. Keep only its exact small
    # raw readback/approval in memory; re-read and SHA-check package bytes for
    # a dependent build rather than retaining every large archive.
    def review(c,key,values):
        need(key in provider_values and values==provider_values[key] and key in rows,"CONNECTED_PROVIDER_KEY")
        if key in cache:return cache[key]["result"]
        need(key not in active,"CONNECTED_PROVIDER_DEPENDENCY_CYCLE")
        need(set(values)=={"package","producerFrame","producerApproval","producerRunRecord",
             "producerReadbackZip","genuineApprovalSha256","receiptFiles"},"CONNECTED_ACTUAL_PRODUCER_INPUT_FIELDS")
        active.add(key)
        try:
            row=rows[key]
            dependencies={}
            for p in row["depends_on_provider_slots"]:
                need(p in provider_values,"MISSING_CONNECTED_PRODUCER_DEPENDENCY")
                prior=review(c,p,provider_values[p]);raw=read(prior["packagePath"],MAX_PACKAGE)
                need(sha(raw)==prior["inner"],"CONNECTED_PROVIDER_CHANGED")
                dependencies[p]=(raw,cache[p]["readback"],cache[p]["approval"])
            fr=read(values["producerFrame"],MAX_JSON)
            ar=read(values["producerApproval"],MAX_JSON)
            record=parse(read(values["producerRunRecord"],MAX_JSON))
            outer=read(values["producerReadbackZip"],MAX_JSON)
            package=read(values["package"],MAX_PACKAGE)
            major=key.rsplit("|",1)[1]
            need(major in inputs["sdkReceipts"],"MISSING_CONNECTED_PRODUCER_SDK_RECEIPT")
            sdk_raw=read(inputs["sdkReceipts"][major],MAX_JSON)
            for p in row["depends_on_provider_slots"]:
                need(cache[p]["result"]["sdkReceiptSha256"]==sha(sdk_raw),"CONNECTED_SHARED_SDK_RECEIPT_CHANGED")
            receipt_paths=values["receiptFiles"]
            need(type(receipt_paths) is dict,"CONNECTED_BOUND_RECEIPTS_MAP")
            receipt_raws={name:read(path,MAX_JSON) for name,path in receipt_paths.items()}
            # This is the actual pinned #622 implementation, not a caller's
            # summary or a replay of the earlier #618 permissive reviewer.
            rr=build_module.review(build_contract,row,fr,ar,values["genuineApprovalSha256"],record,
                                   outer,package,sdk_raw,dependencies,receipt_raws)
            # The verifier already validated the same actual outer ZIP and sole
            # bounded readback. Extract the raw member *only in memory* so the
            # private runtime frame can reference the exact original SHA.
            with zipfile.ZipFile(io.BytesIO(outer)) as z:
                need(z.namelist()==["readback.json"],"CONNECTED_SOLE_REVIEWED_READBACK")
                pr=z.read("readback.json")
            need(sha(pr)==rr["readbackSha256"],"CONNECTED_PRODUCER_READBACK_SHA")
            result=reviewed_provider_material(c,key,package,pr,ar,rr,values["genuineApprovalSha256"],values["package"])
            result["sdkReceiptSha256"]=sha(sdk_raw)
            result["producerRunObservation"]=observation_key_facts(record)
            cache[key]={"result":result,"readback":pr,"approval":ar}
            return result
        finally:
            active.remove(key)
    review.runtime=lambda slot,v,frame_raw,approval_raw,d,pmap,own_sha,record: runtime_frame_review(
        build_module,build_contract,slot,v,frame_raw,approval_raw,d,pmap,own_sha,record)
    return review

def load_connected_reviewer(c,directory,inputs):
    raw=read(pathlib.Path(directory)/CORRECTED_PRODUCER_NAME,MAX_JSON)
    builder=corrected_producer_module(raw)
    build_contract=builder.load_contract(pathlib.Path(directory))
    return connected_reviewer(c,builder,build_contract,inputs)

def sdk_receipt(c,key,path):
    # Shared actual host static-intake receipt, not the expected SDK lock.
    _,_,_,host,_,_,sdk,_,_=c
    spec=next(x for x in host["hostOriginalSpecs"] if x["key"]=="sdk:"+key)
    raw=read(path,MAX_JSON);d=parse(raw)
    strict_sdk_receipt(d,spec,sdk[key])
    return {"status":"EXACT_EXISTING_SDK_INTAKE_RECEIPT","receiptSha256":sha(raw)}
def final_review(c,inputs,producer_reviewer=None):
    pcmp,comp,bridge,host,providers,consumers,sdk,hist,g=c
    need(set(inputs)=={"providers","consumers","sdkReceipts"},"FINAL_INPUT_FIELDS")
    only_known(inputs["providers"],providers);only_known(inputs["consumers"],consumers);only_known(inputs["sdkReceipts"],sdk)
    pmap={};ps={};rs={};ss={};observations={}
    for k in providers:
        if k not in inputs["providers"]:ps[k]={"status":"MISSING_ACTUAL_PROVIDER_PACKAGE_AND_PRODUCER_REVIEW"};continue
        try:
            need(producer_reviewer is not None,"CORRECTED_622_PRODUCER_REVIEW_NOT_CONNECTED")
            v=producer_reviewer(c,k,inputs["providers"][k]);pmap[k]=v
            # The connected production callback always returns the exact
            # reviewed observation. Legacy direct component-test callbacks
            # supply no actual observation and cannot be used by the CLI.
            if "producerRunObservation" in v:
                observations[("provider",k)]=v["producerRunObservation"]
            ps[k]={"status":"ACTUAL_PROVIDER_INPUT_REVIEWABLE","innerSha256":v["inner"],"installRosterSha256":v["roster"],
                   "producerReadbackSha256":v["producerReadback"],"producerApprovalSha256":v["producerApproval"],
                   "sharedSdkReceiptSha256":v["sdkReceiptSha256"],
                   "sameProviderInstallBytesOnly":v["comparison"]["sameProviderInstallBytesOnly"]}
        except ERRORS as e:ps[k]={"status":"HOLD_ACTUAL_PROVIDER","reason":err(e)}
    for k in sdk:
        if k not in inputs["sdkReceipts"]:ss[k]={"status":"MISSING_ACTUAL_SDK_INTAKE_RECEIPT"};continue
        try:ss[k]=sdk_receipt(c,k,inputs["sdkReceipts"][k])
        except ERRORS as e:ss[k]={"status":"HOLD_SDK_RECEIPT","reason":err(e)}
    # An actual producer must refer to the same exact shared intake receipt
    # subsequently used by the runtime stage. Do not conflate equal SDK archive
    # bytes with two different receipt byte identities.
    for k,v in list(pmap.items()):
        major=k.rsplit("|",1)[1]
        if ss[major]["status"]!="EXACT_EXISTING_SDK_INTAKE_RECEIPT" or v["sdkReceiptSha256"]!=ss[major]["receiptSha256"]:
            del pmap[k]
            ps[k]={"status":"HOLD_ACTUAL_PROVIDER","reason":"CONNECTED_SHARED_SDK_RECEIPT_CHANGED_OR_INVALID"}
    for k,cs in consumers.items():
        major=str(cs["sdk_major"]);req=cs["central_provider_keys"]
        missing=[p for p in req if p not in pmap]
        if k.startswith("pgfr_record|") and k not in pmap:missing.append(k)
        if k not in inputs["consumers"] or missing or ss[major]["status"]!="EXACT_EXISTING_SDK_INTAKE_RECEIPT":
            rs[k]={"status":"HOLD_MISSING_FINAL_INPUTS","consumerRuntimeInputsSupplied":k in inputs["consumers"],
                   "missingOrInvalidProviderKeys":sorted(set(missing)),
                   "sdkReceiptStatus":ss[major]["status"]};continue
        try:
            v=inputs["consumers"][k]
            actual_fields={"readback","identity","frame","approval","package","genuineApprovalSha256","receiptFiles"}
            if not k.startswith("pgfr_record|"):
                actual_fields|={"ownProducerReadback","ownProducerApproval","ownGenuineProducerApprovalSha256"}
            need(set(v)==actual_fields,"FINAL_CONSUMER_INPUT_FIELDS")
            frame_raw=read(v["frame"],MAX_JSON);fr=parse(frame_raw)
            need(fr["slot_key"]==k,"WRONG_CONSUMER_FRAME")
            apr=read(v["approval"],MAX_JSON)
            need(sha(apr)==v["genuineApprovalSha256"],"MUSE_RUNTIME_APPROVAL_REHASH_MISMATCH")
            frame_providers={x["provider_slot_key"]:x for x in fr["provider_inputs"]}
            need(len(frame_providers)==len(fr["provider_inputs"]) and set(frame_providers)==set(req),"EXACT_PROVIDER_FRAME_SET")
            for provider_key in req:
                p=pmap[provider_key];f=frame_providers[provider_key]
                need((f["actual_final_inner_sha256"],f["actual_final_install_roster_sha256"],
                      f["producer_readback_sha256"],f["true_producer_approval_rehash"])==
                     (p["inner"],p["roster"],p["producerReadback"],p["producerApproval"]),"SHARED_PROVIDER_FRAME_TUPLE_MISMATCH")
            need(fr["sdk"]["actual_intake_receipt_sha256"]==ss[major]["receiptSha256"],"SHARED_SDK_RECEIPT_MISMATCH")
            own_sha=sha(read(v["package"],MAX_PACKAGE))
            need(own_sha==fr["actual_final_package"]["actual_inner_sha256"],"OWN_PACKAGE_FRAME_MISMATCH")
            if k.startswith("pgfr_record|"):
                need(own_sha==pmap[k]["inner"],"RECORD_OWN_AND_SHARED_PROVIDER_PACKAGE_DIFFER")
            identity_raw=read(v["identity"],MAX_JSON);record=parse(identity_raw);identity=runtime_locator(record)
            raw_readback,readback_sha=comp.read_receipt(pathlib.Path(v["readback"]),identity)
            strict_runtime_receipt(raw_readback,identity,k)
            strict_runtime_approval(parse(apr),fr,raw_readback)
            need(callable(getattr(producer_reviewer,"runtime",None)),"CORRECTED_RUNTIME_REVIEW_NOT_CONNECTED")
            runtime_binding=producer_reviewer.runtime(k,v,frame_raw,apr,raw_readback,pmap,own_sha,record)
            # #598 owns actual runtime before/after, same-PG payload, source frame,
            # original runtime approval, SDK, owned-module and cleanup comparison.
            result=comp.review_final(bridge,pcmp,pathlib.Path(v["package"]),
                       {x:pathlib.Path(pmap[x]["packagePath"]) for x in req},
                       pathlib.Path(inputs["sdkReceipts"][major]),pathlib.Path(v["frame"]),
                       pathlib.Path(v["approval"]),identity,pathlib.Path(v["readback"]))
            # Preserve the same raw inputs across the second read by the reviewed helper.
            need(sha(read(v["approval"],MAX_JSON))==sha(apr)==result["runtimeApprovalFileRehash"] and
                 sha(read(inputs["sdkReceipts"][major],MAX_JSON))==ss[major]["receiptSha256"]==result["sdkStaticIntakeReceiptSha256"] and
                 sha(read(v["frame"],MAX_JSON))==sha(frame_raw) and sha(read(v["identity"],MAX_JSON))==sha(identity_raw) and
                 sha(read(v["package"],MAX_PACKAGE))==own_sha and result["actualReadbackSha256"]==readback_sha,
                 "RUNTIME_INPUT_CHANGED_DURING_REVIEW")
            observed={x["provider_slot_key"]:x["actualInnerSha256"] for x in result["providerComparison"]}
            need(observed=={x:pmap[x]["inner"] for x in req},"SHARED_PROVIDER_CHANGED_DURING_REVIEW")
            need(runtime_binding=={"frameSha256":sha(frame_raw),"approvalSha256":result["runtimeApprovalFileRehash"]},
                 "CONNECTED_RUNTIME_FRAME_CHANGED")
            observations[("runtime",k)]=observation_key_facts(record)
            if result["status"] in ("EDGE_EVIDENCE_REVIEWABLE_NOT_FORMAL","EDGE_MEMBER_MAPS_REVIEWABLE_RUNTIME_SCOPE_SEPARATE"):
                require_exact_runtime_installed_paths(c,k,raw_readback,pmap,req)
            rs[k]=result
        except ERRORS as e:rs[k]={"status":"HOLD_FINAL_CONSUMER","reason":err(e)}
    # Validate the batch-wide identity, not just each independently supplied
    # observation in isolation. HOLD both sides, independent of processing
    # order, including any provider/runtime that depends on an ambiguous
    # producer. Shared provider cache use is still a single operation.
    conflicts=conflicting_observations(observations)
    bad_providers={k for role,k in conflicts if role=="provider"}
    direct_bad=set(bad_providers)
    while True:
        new={k for k in providers if k in consumers and
             set(consumers[k]["central_provider_keys"]) & bad_providers}
        if new<=bad_providers:break
        bad_providers.update(new)
    for k in bad_providers:
        pmap.pop(k,None)
        ps[k]={"status":"HOLD_ACTUAL_PROVIDER","reason":("CONFLICTING_SINGLE_SLOT_RUN_OR_ARTIFACT_IDENTITY"
                if k in direct_bad else "DEPENDENT_PROVIDER_IDENTITY_AMBIGUOUS")}
    for k in consumers:
        if ("runtime",k) in conflicts:
            rs[k]={"status":"HOLD_FINAL_CONSUMER","reason":"CONFLICTING_SINGLE_SLOT_RUN_OR_ARTIFACT_IDENTITY"}
        elif k in bad_providers or set(consumers[k]["central_provider_keys"]) & bad_providers:
            rs[k]={"status":"HOLD_FINAL_CONSUMER","reason":"DEPENDENT_PROVIDER_IDENTITY_AMBIGUOUS"}
    edges=inventory_rows(g)
    for row in edges:
        slot,p,kind=g[row["edge"]];r=rs[slot]
        if r["status"] not in ("EDGE_EVIDENCE_REVIEWABLE_NOT_FORMAL","EDGE_MEMBER_MAPS_REVIEWABLE_RUNTIME_SCOPE_SEPARATE"):
            row.update(status="HOLD_ACTUAL_FINAL_EDGE",consumerStatus=r["status"]);continue
        e=r["evidence"]
        matched=(next(x for x in e["providerEdges"] if x["provider"]==p)["exactRuntimeMemberMap"] if kind=="central"
                 else e["sdkRuntimeMemberMapsExact"] and e["ownedModuleWitnessExact"])
        row.update(status=("ACTUAL_EDGE_REVIEWABLE_NOT_FORMAL" if matched and r["status"]=="EDGE_EVIDENCE_REVIEWABLE_NOT_FORMAL"
                           else "HOLD_EXISTING_RUNTIME_SCOPE_REVIEW"),
                   actualMemberMapExact=matched,consumerStatus=r["status"])
    return {"mode":"ACTUAL_FINAL_READ_ONLY","connectedCorrectedProducerReview":producer_reviewer is not None,"edges":edges,"providerInputs":ps,"consumerReceipts":rs,"sdkReceipts":ss,
            "actualFinalReviewableEdges":sum(r["status"]=="ACTUAL_EDGE_REVIEWABLE_NOT_FORMAL" for r in edges),
            "acceptedFormalEdgesByThisTool":0,"formalBindingCount":0,"dispatches":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--reviewed-inputs",required=True,type=pathlib.Path)
    a.add_argument("--mode",choices=("historical","final"),required=True)
    a.add_argument("--files",required=True,type=pathlib.Path)
    q=a.parse_args()
    try:
        c=contract(q.reviewed_inputs)
        inputs=parse(read(q.files,MAX_JSON))
        if q.mode=="historical":
            out=historical_review(c,inputs)
        else:
            # Empty/partial input remains HOLD. Only the connected exact corrected
            # verifier may emit actual-producer reviewable edge observations.
            callback=load_connected_reviewer(c,q.reviewed_inputs,inputs) if inputs.get("providers") else None
            out=final_review(c,inputs,callback)
        print(json.dumps(out,sort_keys=True,indent=2))
        if q.mode=="historical":
            complete=(out["providerOriginalsVerified"]==out["consumerReceiptsReviewed"]==12 and
                      not any(x["status"].startswith("HOLD_") for x in out["sdkArchives"].values()))
            return 0 if complete else 2
        return 0 if out["actualFinalReviewableEdges"]==28 else 2
    except ERRORS as e:
        print(json.dumps({"status":"HOLD_NOT_RUN","reason":err(e),"formalBindingCount":0,"dispatches":0}))
        return 2
if __name__=="__main__": raise SystemExit(main())
