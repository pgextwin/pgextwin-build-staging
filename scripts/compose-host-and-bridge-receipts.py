#!/usr/bin/env python3
"""Compose existing offline intake/bridge checks and inspect actual receipt bytes.
No network, extraction, install, compiler/PG execution, dispatch, signing or writes.
"""
import argparse
import hashlib
import io
import json
import pathlib
import platform
import re
import stat
import types
import zipfile

# #598 exact reviewed public root object. The root cannot supply its own trust
# anchor; the existing subordinate helper and archive pins remain unchanged.
LOCK_BYTES = 14122
LOCK_SHA256 = "3257a3b3f8586535d71cb54878deba525f55d346427d0cc1f172f855e3b13bff"
LOCK_BLOB = "780f28400f4ae306792a58fb8d53039edc85aeb8"

class Hold(ValueError): pass
def need(ok, code):
    if not ok: raise Hold(code)
def sha(b): return hashlib.sha256(b).hexdigest()
def facts(b): return [len(b),sha(b)]
def canon(m): return sha(json.dumps(m,sort_keys=True,separators=(",",":")).encode())
def no_reparse(s): return not (getattr(s,"st_file_attributes",0)&0x400)
def regular(path, exact_name=None):
    need(path.is_absolute(),"LOCAL_ABSOLUTE_PATH_REQUIRED")
    if exact_name: need(path.name==exact_name,"EXACT_ORIGINAL_BASENAME")
    if platform.system()=="Windows":
        need(re.fullmatch(r"[A-Za-z]:[\\/][^:]+",str(path)) is not None,"LOCAL_DRIVE_PATH_REQUIRED")
    for p in (path,*path.parents):
        info=p.lstat()
        need(not stat.S_ISLNK(info.st_mode) and no_reparse(info),"LOCAL_REPARSE_COMPONENT")
    info=path.lstat()
    need(stat.S_ISREG(info.st_mode),"LOCAL_REGULAR_FILE_REQUIRED")
    return info
def read(path, limit):
    s=regular(path)
    need(0<s.st_size<=limit,"BOUNDED_LOCAL_FILE")
    b=path.read_bytes()
    after=regular(path)
    need(len(b)==s.st_size==after.st_size and s.st_mtime_ns==after.st_mtime_ns,"LOCAL_BYTES_CHANGED")
    return b
def parse(raw):
    def pairs(v):
        result={}
        for k,x in v:
            need(k not in result,"DUPLICATE_JSON_KEY")
            result[k]=x
        return result
    return json.loads(raw,object_pairs_hook=pairs)
def reviewed_lock(raw):
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    need(facts(raw) == [LOCK_BYTES, LOCK_SHA256] and blob == LOCK_BLOB,
         "EXACT_REVIEWED_ROOT_LOCK")
    lock = parse(raw)
    need(lock["schema"]=="pgextwin.host-and-bridge-receipt-composition/v1","LOCK_SCHEMA")
    return lock

def exact_input(data, spec):
    need(facts(data)==[spec["bytes"],spec["sha256"]],"EXACT_REVIEWED_HELPER_OR_LOCK")

def checked_module(name, content, lock):
    exact_input(content,lock["existingExactInputs"][name])
    mod=types.ModuleType(name.replace("-","_").removesuffix(".py"))
    exec(compile(content,name,"exec"),mod.__dict__)
    return mod

def inventory(lock, bridge):
    hist={x["slot"]:x for x in lock["historicalConsumerReceipts"]}
    specs=lock["hostOriginalSpecs"]
    need(len(specs)==len({x["key"] for x in specs})==9,"NINE_UNIQUE_ORIGINALS")
    need(len({x["filename"] for x in specs})==9,"NINE_UNIQUE_BASENAMES")
    need(len({x["sha256"] for x in specs})==9,"NINE_DISTINCT_ORIGINAL_HASHES")
    sdk={x["pg_major"]:x for x in bridge["retainedBridgeLock"]["sdk"]}
    for x in specs:
        if x["kind"]=="sdk" and x["pg"] in sdk:
            a=sdk[x["pg"]]
            need((x["filename"],x["bytes"],x["sha256"],x["entryCount"],x["selectedMemberCount"])==
                 (a["archive_filename"],a["archive_bytes"],a["archive_sha256"],a["entry_count"],len(a["member_specs"])),
                 "SDK_PARENT_SELECTED_LOCK_MISMATCH")
    b=bridge["retainedBridgeLock"]
    providers={x["provider_slot_key"] for x in b["providers"]}
    slots={x["consumer_slot_key"] for x in b["consumers"]}
    need(len(providers)==12 and len(slots)==12 and set(hist)==slots,"TWELVE_PROVIDER_CONSUMER_KEYS")
    central={(c["consumer_slot_key"],p) for c in b["consumers"] for p in c["central_provider_keys"]}
    selected={(c["consumer_slot_key"],c["sdk_major"]) for c in b["consumers"] if c["consumer_slot_key"].startswith("pgfr_")}
    ordinary={(c["consumer_slot_key"],c["sdk_major"]) for c in b["consumers"] if c["consumer_slot_key"].startswith("timeseries|")}
    need(len(central)==20 and len(selected)==8 and len(ordinary)==4,"EXACT_EDGE_COUNTS")
    need(all(p in providers and s.split("|")[1]==p.split("|")[1] for s,p in central),"SAME_MAJOR_PROVIDER_KEYS")
    need(all(int(s.split("|")[1])==p and p in sdk for s,p in selected|ordinary),"SAME_MAJOR_SDK_KEYS")
    return {"hostOriginals":9,"wholeSdk":5,"selectedSdkMembers":sum(len(x["member_specs"]) for x in sdk.values()),
            "centralEdges":20,"selectedSdkEdges":8,"ordinaryTimeseriesSdkRows":4,
            "providers":12,"consumers":12,"actualHostAdmissions":0,"finalEdgesBound":0,"formalBindingCount":0}

def host_intake(spec,path,bridge,comparator,source_verifier,winflex):
    before=regular(path,spec["filename"])
    need(before.st_size==spec["bytes"],"PINNED_EXPECTED_ARCHIVE_SIZE")
    kind=spec["kind"]
    if kind=="sdk":
        b=bridge["retainedBridgeLock"]
        sdk=next((x for x in b["sdk"] if x["pg_major"]==spec["pg"]),None)
        if sdk is None:
            # PG19 ordinary SDK: same streaming whole-archive verifier; no selected pgfr members.
            need(spec["pg"]==19 and spec["selectedMemberCount"]==0,"UNREVIEWED_SDK_SLOT")
            sdk={"pg_major":19,"archive_bytes":spec["bytes"],"archive_sha256":spec["sha256"],
                 "entry_count":spec["entryCount"],"member_specs":{},"member_roster_sha256":canon({})}
        x=comparator.verify_sdk(path,sdk)
        # Core member bindings already present in the final-ten SDK pin.
        core={}
        # Independently bind this core-member observation to the same exact
        # whole-archive bytes verified by the pinned SDK comparator. The path
        # may have changed between opens with matching size/mtime; the core
        # files alone cannot identify all other members in the archive.
        with path.open("rb") as core_stream:
            with zipfile.ZipFile(core_stream) as z:
                entries=z.infolist()
                for xspec in (spec["postgresMember"],spec["importMember"]):
                    n=xspec["path"]
                    matches=[v for v in entries if v.filename.casefold()==n.casefold()]
                    need(len(matches)==1 and matches[0].filename==n and not matches[0].is_dir()
                         and matches[0].file_size==xspec["bytes"] and not matches[0].flag_bits&1,
                         "SDK_CORE_MEMBER_IDENTITY")
                    core[n]=facts(z.read(matches[0]))
                    need(core[n]==[xspec["bytes"],xspec["sha256"]],"SDK_CORE_MEMBER_BYTES")
            core_stream.seek(0)
            core_archive=source_verifier.sha_stream(core_stream)
        need(core_archive=={"bytes":x["actualArchiveBytes"],"sha256":x["actualArchiveSha256"]},
             "SDK_CORE_ARCHIVE_IDENTITY")
        actual={"archive":core_archive,
                "entryCount":spec["entryCount"],"coreMembers":core,
                "selectedMemberCount":x["actualSelectedMemberCount"],
                "selectedMemberRosterSha256":x["actualSelectedRosterSha256"]}
    elif kind=="winflex":
        actual=winflex.file_check(path)
    else:
        actual=source_verifier.check_original(path,kind,spec["pgVersion"])
    after=regular(path,spec["filename"])
    need(before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns,"ORIGINAL_CHANGED_DURING_COMPOSITION")
    need(actual["archive"]=={"bytes":spec["bytes"],"sha256":spec["sha256"]},"INTAKE_ARCHIVE_IDENTITY")
    return {"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY",
            "key":spec["key"],"actual":actual,"platformObserved":platform.system(),
            "hostTrustAclAndEgress":"SEPARATE_EXISTING_PREFLIGHT_REQUIRED",
            "executedOriginal":False,"actualRuntimeBound":False,"formalBindingCount":0}

def read_receipt(path,identity):
    b=read(path,4*1024*1024)
    need(facts(b)==[identity["outerBytes"],identity["outerSha256"]],"ACTUAL_RECEIPT_ZIP_IDENTITY")
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        need(z.namelist()==["readback.json"],"SOLE_BOUNDED_READBACK_REQUIRED")
        v=z.getinfo("readback.json")
        need(v.file_size<=8*1024*1024,"READBACK_BOUND")
        raw=z.read(v)
    if identity.get("expectedReadbackSha256"):
        need(sha(raw)==identity["expectedReadbackSha256"],"EXACT_PRIOR_READBACK_HASH")
    d=parse(raw)
    need(str(d["run"])==str(identity["run"]) and d["commit"]==identity["head"] and
         int(d["attempt"])==identity["attempt"],"ACTUAL_RECEIPT_RUN_HEAD_ATTEMPT")
    return d,sha(raw)

def norm(m):
    return {k:[v["bytes"],v["sha256"]] for k,v in m.items()}

def select_match(actual, expected):
    missing=sorted(set(expected)-set(actual))
    changed=sorted(k for k in set(expected)&set(actual) if actual[k]!=expected[k])
    return {"expected":len(expected),"missing":len(missing),"changed":len(changed),
            "exact":not(missing or changed),"expectedRosterSha256":canon(expected)}

def check_consumer(d, consumer, provider_maps, sdk, own_expected=None):
    """Check actual before/after evidence fields; missing is HOLD not equality.
    Known old timeseries records demonstrate the expected missing-provider case.
    """
    slot=consumer["consumer_slot_key"]
    s=d["stage"];r=d["result"]
    need(set(provider_maps)==set(consumer["central_provider_keys"]),"EXACT_CONSUMER_PROVIDER_SET")
    need(s["sdkSha256"]==sdk["archive_sha256"] and s["sdkEntryCount"]==sdk["entry_count"],"ACTUAL_RUNTIME_SDK_POINTER")
    before=norm(r["installedBefore"]);after=norm(r["installedAfter"])
    # Verify matched provider member rosters from actual package bytes in final mode.
    edges=[]
    for name,expected in sorted(provider_maps.items()):
        a=select_match(before,expected);b=select_match(after,expected)
        edges.append({"consumer":slot,"provider":name,"before":a,"after":b,"exactRuntimeMemberMap":a["exact"] and b["exact"]})
    selected={k[6:]:v for k,v in sdk["member_specs"].items()}
    cleanup=(r.get("normalServerStopOrNotStarted") is True and r.get("cleanupSafe") is True and
             all(d.get(x) is True for x in ("workspaceRemoved","taskRemoved","egressRulesRemoved")))
    if slot.startswith("pgfr_"):
        stage=norm(s["localSdkDependency"]);pre=norm(r["sdkDependencyBefore"]);post=norm(r["sdkDependencyAfter"])
        sdk_e=(stage==pre==post==selected)
        expected_cron=next(v["lib/pg_cron.dll"][1] for k,v in provider_maps.items() if k.startswith("pg_cron|"))
        expected_pgss=selected["lib/pg_stat_statements.dll"][1]
        m,p=r["moduleBefore"],r["moduleAfter"]
        modules=(m["pid"]==p["pid"]==r["backendPid"] and m["pid"]>0 and
                 m["processCreatedUtcTicks"]==p["processCreatedUtcTicks"] and
                 m["modulePath"]==p["modulePath"] and m["pgssModulePath"]==p["pgssModulePath"] and
                 m["localServiceNonElevated"] is p["localServiceNonElevated"] is True and
                 m["sid"]==p["sid"]=="S-1-5-19" and
                 m["moduleSha256"]==p["moduleSha256"]==expected_cron and
                 m["pgssModuleSha256"]==p["pgssModuleSha256"]==expected_pgss)
        expected_status=("PASS_REPRESENTATIVE_PGFR_RECORD_SNAPSHOT_CRON_AND_SQL" if slot.startswith("pgfr_record|")
                          else "PASS_REPRESENTATIVE_PGFR_ANALYZE_REPORTS_AND_LOCKED_DEPENDENCIES")
        scope_ok=r["status"]==expected_status
        kind="selected"
        sdk_maps=3*len(selected) if sdk_e else 0
    else:
        libpq=selected["bin/libpq.dll"]
        sdk_e=(r["libpqSha256"]==r["libpqSha256After"]==libpq[1] and
               facts_for_member(s["derivedLibpqZipMember"])==libpq)
        kind="ordinary"
        sdk_maps=0
        z=r["runnerResult"]
        scope_ok=(r["status"]=="PASS_UPSTREAM_REGRESS_1_OF_3_POLICY_A" and
                  z["executed"]==z["passed"]==1 and z["exitStatus"]==0)
        # Old policy-A receipt has no provider DLL process witness. New final
        # evidence may record the same concrete owned module fields as pgfr.
        modules=False
        m,p=r.get("moduleBefore"),r.get("moduleAfter")
        if isinstance(m,dict) and isinstance(p,dict):
            cron=next(v["lib/pg_cron.dll"][1] for k,v in provider_maps.items() if k.startswith("pg_cron|"))
            modules=(m["pid"]==p["pid"]==r.get("backendPid") and m["pid"]>0 and
                     m["processCreatedUtcTicks"]==p["processCreatedUtcTicks"] and m["modulePath"]==p["modulePath"] and
                     m["localServiceNonElevated"] is p["localServiceNonElevated"] is True and
                     m["sid"]==p["sid"]=="S-1-5-19" and m["moduleSha256"]==p["moduleSha256"]==cron)
    own=norm(s["installedMembers"])
    own_ok=(own_expected is None or own==own_expected) and select_match(before,own)["exact"] and select_match(after,own)["exact"]
    return {"slot":slot,"historicOrFinalScopeObserved":scope_ok,"cleanupObserved":cleanup,
            "ownInstalledMapExact":own_ok,"providerEdges":edges,"providerMapsExact":sum(x["exactRuntimeMemberMap"] for x in edges),
            "sdkKind":kind,"sdkRuntimeMemberMapsExact":sdk_e,"sdkSelectedObservationsExact":sdk_maps,
            "ownedModuleWitnessExact":modules,"formalBindingCount":0}

def facts_for_member(v): return [v["bytes"],v["sha256"]]

def historical(lock,bridge,slot,path):
    h=next(x for x in lock["historicalConsumerReceipts"] if x["slot"]==slot)
    d,digest=read_receipt(path,h)
    b=bridge["retainedBridgeLock"]
    c=next(x for x in b["consumers"] if x["consumer_slot_key"]==slot)
    sdk=next(x for x in b["sdk"] if x["pg_major"]==c["sdk_major"])
    maps={p:bridge["actualRetainedProviderInstallMembers"][p] for p in c["central_provider_keys"]}
    res=check_consumer(d,c,maps,sdk)
    return {"status":"HISTORICAL_ONLY_NO_FINAL_JOIN","identity":h,"actualReadbackSha256":digest,"evidence":res,
            "finalEdgesBound":0,"actualFinalOutputProved":False,"formalBindingCount":0}

def zip_install(path, comparator):
    raw=read(path,comparator.MAX_PACKAGE)
    z=comparator.closed_roster(raw,allow_dirs=True)
    return raw,{p:v for p,v in z.items() if comparator.INSTALL.fullmatch(p)}

def review_final(bridge,comparator,consumer_path,provider_paths,sdk_receipt_path,frame_path,approval_path,identity,readback_path):
    # Actual post-run evidence joins. Freshness/authorization and genuine producer
    # readback/approval were preflighted by Muse in #592; never inferred here.
    frame_raw=read(frame_path,4*1024*1024);frame=parse(frame_raw)
    ar=read(approval_path,2*1024*1024);approval=parse(ar)
    d,readback_sha=read_receipt(readback_path,identity)
    need(frame["schema"]=="pgextwin.final-candidate-private-frame/v1" and frame["mode"] in ("BRIDGE_WITNESS","BOUNDED_RUNTIME_WITNESS"),"ACTUAL_RUNTIME_FRAME_REQUIRED")
    slot=frame["slot_key"]
    need(d["scope"]==frame["scope"] and d["commit"]==frame["workflow"]["head"] and
         d["ref"]==frame["workflow"]["ref"] and d["repo"]==frame["workflow"]["repository"],"ACTUAL_FRAME_RUN_SCOPE_REF_HEAD_REPO")
    need(approval["schema"]=="pgextwin.final-candidate-private-approval/v1" and
         approval["scope"]==frame["scope"] and approval["slot_key"]==slot and approval["mode"]==frame["mode"] and
         approval["repository_id"]==frame["workflow"]["repository_id"] and approval["attempt"]==1 and
         approval["local_private_inputs_only"] is True and approval["private_diagnostic_output_only"] is True and
         approval["no_external_get_or_public_output"] is True and approval["no_formal_actions"] is True and
         approval["workflow_head"]==d["commit"] and approval["workflow_ref"]==d["ref"] and
         approval["candidate_input_manifest_sha256"]==sha(frame_raw) and approval["approved"] is True and
         approval["recorded_epoch"]==d["stage"]["preflight"]["issuedEpoch"] and
         sha(ar)==d["stage"]["preflight"]["approvalRecordSha256"],"ACTUAL_GENUINE_RUNTIME_APPROVAL_FILE")
    b=bridge["retainedBridgeLock"];c=next(x for x in b["consumers"] if x["consumer_slot_key"]==slot)
    sdk=next(x for x in b["sdk"] if x["pg_major"]==c["sdk_major"])
    sr=read(sdk_receipt_path,4*1024*1024);receipt=parse(sr);sa=receipt["actual"]
    need(sha(sr)==frame["sdk"]["actual_intake_receipt_sha256"] and receipt["key"]=="sdk:"+str(c["sdk_major"]) and
         receipt["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and
         sa["archive"]=={"bytes":sdk["archive_bytes"],"sha256":sdk["archive_sha256"]} and
         sa["entryCount"]==sdk["entry_count"] and sa["selectedMemberRosterSha256"]==sdk["member_roster_sha256"],
         "ACTUAL_SAME_MAJOR_SDK_INTAKE_RECEIPT")
    pframes={x["provider_slot_key"]:x for x in frame["provider_inputs"]}
    need(len(pframes)==len(frame["provider_inputs"]) and set(pframes)==set(provider_paths)==set(c["central_provider_keys"]),
         "ACTUAL_SAME_MAJOR_PROVIDER_INPUT_SET")
    maps={};comp=[]
    for key,path in provider_paths.items():
        raw,install=zip_install(path,comparator)
        p=pframes[key]
        need(sha(raw)==p["actual_final_inner_sha256"] and canon(install)==p["actual_final_install_roster_sha256"],
             "FINAL_PROVIDER_PAYLOAD_FRAME_MISMATCH")
        spec=next(x for x in b["providers"] if x["provider_slot_key"]==key)
        result=comparator.compare_final(raw,spec,bridge["actualRetainedProviderInstallMembers"][key])
        maps[key]=install;comp.append(result)
    own_raw,own=zip_install(consumer_path,comparator);f=frame["actual_final_package"]
    need(sha(own_raw)==f["actual_inner_sha256"]==d["stage"]["packageSha256"] and
         canon(own)==f["actual_install_roster_sha256"],"FINAL_CONSUMER_PAYLOAD_FRAME_MISMATCH")
    res=check_consumer(d,c,maps,sdk,own)
    complete_maps=(res["providerMapsExact"]==len(maps) and res["sdkRuntimeMemberMapsExact"] and
                   res["cleanupObserved"] and res["ownInstalledMapExact"] and res["historicOrFinalScopeObserved"])
    # pgfr used the owned module witness in its existing representative scope.
    # SQL-only timeseries has no own DLL. Applicability of a cron worker/module
    # witness belongs to the approved Policy A run, not a new blanket gate.
    if not complete_maps or (slot.startswith("pgfr_") and not res["ownedModuleWitnessExact"]):
        status="HOLD_EDGE_EVIDENCE_INCOMPLETE"
    elif slot.startswith("timeseries|") and not res["ownedModuleWitnessExact"]:
        status="EDGE_MEMBER_MAPS_REVIEWABLE_RUNTIME_SCOPE_SEPARATE"
    else:
        status="EDGE_EVIDENCE_REVIEWABLE_NOT_FORMAL"
    return {"status":status,
            "actualReadbackSha256":readback_sha,"runtimeApprovalFileRehash":sha(ar),
            "sdkStaticIntakeReceiptSha256":sha(sr),"evidence":res,"providerComparison":comp,
            "candidateProducerProvenance":"SEPARATE_EXISTING_592_INDEPENDENT_JOIN_REQUIRED",
            "actualFormalBindingCount":0,"formalBindingCount":0,"dispatches":0}

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--lock",type=pathlib.Path,required=True)
    a.add_argument("--bridge-lock",type=pathlib.Path,required=True)
    a.add_argument("--existing-scripts",type=pathlib.Path,required=True)
    a.add_argument("--mode",required=True,choices=("inventory","intake","historical","review-final"))
    a.add_argument("--key");a.add_argument("--slot");a.add_argument("--file",type=pathlib.Path)
    a.add_argument("--identity",type=pathlib.Path);a.add_argument("--frame",type=pathlib.Path)
    a.add_argument("--approval",type=pathlib.Path);a.add_argument("--sdk-receipt",type=pathlib.Path)
    a.add_argument("--consumer-zip",type=pathlib.Path)
    a.add_argument("--provider-zip",action="append",default=[])
    q=a.parse_args()
    try:
        lock=reviewed_lock(read(q.lock,2*1024*1024))
        raw=read(q.bridge_lock,2*1024*1024);exact_input(raw,lock["existingExactInputs"]["provider-sdk-lock.json"])
        bridge=parse(raw)
        r=inventory(lock,bridge)
        if q.mode=="intake":
            modules=[checked_module(n,read(q.existing_scripts/n,1024*1024),lock) for n in
                     ("compare-final-dependency-inputs.py","verify-final-local-tar-original.py","verify-winflex-local-original.py")]
            spec=next(x for x in lock["hostOriginalSpecs"] if x["key"]==q.key)
            need(q.file is not None,"ORIGINAL_FILE_REQUIRED")
            r=host_intake(spec,q.file,bridge,*modules)
        elif q.mode=="historical":
            need(q.file is not None and q.slot is not None,"HISTORICAL_SLOT_FILE_REQUIRED")
            r=historical(lock,bridge,q.slot,q.file)
        elif q.mode=="review-final":
            need(all(x is not None for x in (q.file,q.identity,q.frame,q.approval,q.sdk_receipt,q.consumer_zip)),"ACTUAL_FINAL_EVIDENCE_REQUIRED")
            pairs=[x.split("=",1) for x in q.provider_zip]
            paths={k:pathlib.Path(v) for k,v in pairs}
            need(len(paths)==len(pairs),"DUPLICATE_PROVIDER_ARGUMENT")
            mod=checked_module("compare-final-dependency-inputs.py",read(q.existing_scripts/"compare-final-dependency-inputs.py",1024*1024),lock)
            r=review_final(bridge,mod,q.consumer_zip,paths,q.sdk_receipt,q.frame,q.approval,parse(read(q.identity,2*1024*1024)),q.file)
        print(json.dumps(r,sort_keys=True))
        return 2 if r.get("status")=="HOLD_EDGE_EVIDENCE_INCOMPLETE" else 0
    except (ValueError,KeyError,TypeError,AttributeError,StopIteration,OSError,zipfile.BadZipFile,RuntimeError) as e:
        print(json.dumps({"status":"HOLD_NOT_RUN","reason":str(e) if isinstance(e,Hold) else type(e).__name__,
                         "formalBindingCount":0,"dispatches":0}))
        return 2

if __name__=="__main__":
    raise SystemExit(main())
