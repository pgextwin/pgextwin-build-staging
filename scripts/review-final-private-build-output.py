#!/usr/bin/env python3
"""Compose a private single-slot *build-only* result for independent review.

Reads only explicit local files; no build, network, process launch, upload,
approval creation, workflow dispatch or formal acceptance. The future private
route must already have emitted independently observed, bounded evidence.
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
import time
import zipfile

PIN = {
    "prepare-final-candidate-frame.py": "b9c929b9e535e51f2d10bccafa51b24d6048685c",
    "slot-plan.json": "829a4e2331f26d4f00a71cef145713c5495e11e5",
    "compare-final-install-roster.py": "9ce66b5d391f90ecbb6f527b10edc23661810c61",
    "retained-install-lock.json": "3d3fbd527fae6b44f0fc2dfac21379ef918795a0",
    "compare-final-dependency-inputs.py": "bf2cf5496d54c150cbd047e0e4cacf6a39156178",
    "provider-sdk-lock.json": "554bb8a4c206d691081a7144232e9e1343536114",
    "receipt-composition-lock.json": "780f28400f4ae306792a58fb8d53039edc85aeb8",
}
RAW_PIN = {
    "compare-final-dependency-inputs.py": [
        8978,
        "c798781ba02a7eba62eb416cd48bfc0d4e7ea512a3b554ac7bdb14b655832453"
    ],
    "compare-final-install-roster.py": [
        5419,
        "4fcf011d7ee54975531e57258264da47776873c1363ab78082f16c290473a21c"
    ],
    "prepare-final-candidate-frame.py": [
        11760,
        "234bda1cc49e3f08dca1b66df711c5e7d92db8aee317f4653242f70e045acc7b"
    ],
    "provider-sdk-lock.json": [
        130166,
        "4967273f64f43fc90bc87e3a76dfac2125b57de5ff7305318de03468d622f66b"
    ],
    "receipt-composition-lock.json": [
        14122,
        "3257a3b3f8586535d71cb54878deba525f55d346427d0cc1f172f855e3b13bff"
    ],
    "retained-install-lock.json": [
        162098,
        "a5ef5122bc7d4f71a1b2894a0b7ebb17c198b80f8a501821dc1229f893a846ab"
    ],
    "slot-plan.json": [
        308663,
        "bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa"
    ]
}
SHA = re.compile(r"[0-9a-f]{64}\Z")
IDENT = re.compile(r"[1-9][0-9]*\Z")
MAX_JSON = 16 * 1024 * 1024
MAX_PACKAGE = 512 * 1024 * 1024
MAX_RECEIPT = 4 * 1024 * 1024

class Hold(ValueError): pass
def need(ok, code):
    if not ok: raise Hold(code)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def canon(obj): return sha(json.dumps(obj,sort_keys=True,separators=(",",":")).encode())
def hex64(value): return isinstance(value,str) and SHA.fullmatch(value) is not None
def ident(value): return type(value) is str and IDENT.fullmatch(value) is not None
def exact_int(x,y): return type(x) is int and type(y) is int and x==y
def reject_constant(_): raise Hold("NONFINITE_JSON")
def parse(raw):
    def pairs(v):
        out={}
        for k,x in v:
            need(k not in out,"DUPLICATE_JSON_KEY")
            out[k]=x
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=reject_constant)
def local_stat(path):
    need(path.is_absolute(),"LOCAL_ABSOLUTE_PATH")
    if platform.system()=="Windows":
        need(re.fullmatch(r"[A-Za-z]:[\\/][^:]+",str(path)) is not None,"LOCAL_DRIVE_PATH")
    for p in (path,*path.parents):
        info=p.lstat()
        need(not stat.S_ISLNK(info.st_mode) and not getattr(info,"st_file_attributes",0)&0x400,
             "LOCAL_REPARSE_COMPONENT")
    info=path.lstat()
    need(stat.S_ISREG(info.st_mode),"LOCAL_REGULAR_FILE")
    return info
def fingerprint(s):
    return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
def read(path,limit):
    info=local_stat(path)
    need(0<info.st_size<=limit,"BOUNDED_LOCAL_FILE")
    with path.open("rb") as f:
        import os
        before=os.fstat(f.fileno())
        need(fingerprint(info)==fingerprint(before),"LOCAL_FILE_CHANGED")
        raw=f.read(limit+1)
        after=os.fstat(f.fileno())
    need(len(raw)==info.st_size and fingerprint(info)==fingerprint(after)==fingerprint(local_stat(path)),
         "LOCAL_FILE_CHANGED")
    return raw
def verify_pinned_bytes(raw, name):
    # Git's SHA-1 includes the blob type and exact byte length; bind the reviewed
    # public objects independently of the checkout's filenames or branch.
    actual=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    need(actual==PIN[name] and [len(raw),sha(raw)]==RAW_PIN[name],"REVIEWED_HELPER_OR_LOCK_CHANGED")
    return raw
def pinned(path,name):
    return verify_pinned_bytes(read(path,MAX_JSON),name)
def load_module(name,raw):
    m=types.ModuleType(name)
    exec(compile(raw,name,"exec"),m.__dict__)
    return m
def load_contract(directory):
    raw={n:pinned(directory/n,n) for n in PIN}
    prep=load_module("reviewed_preparer",raw["prepare-final-candidate-frame.py"])
    generation=load_module("reviewed_generation_comparator",raw["compare-final-install-roster.py"])
    provider=load_module("reviewed_provider_comparator",raw["compare-final-dependency-inputs.py"])
    return (prep,generation,provider,parse(raw["slot-plan.json"]),parse(raw["retained-install-lock.json"]),
            parse(raw["provider-sdk-lock.json"]),parse(raw["receipt-composition-lock.json"]))
def inventory(prep,plan,gen,bridge,host):
    prep.validate_plan(plan)
    generation={r["slot_key"]:r for r in gen["slots"]}
    b=bridge["retainedBridgeLock"]
    providers={r["provider_slot_key"]:r for r in b["providers"]}
    provider_maps=bridge["actualRetainedProviderInstallMembers"]
    specs={r["key"]:r for r in host["hostOriginalSpecs"]}
    need(len(generation)==len(gen["slots"])==29 and len(providers)==len(b["providers"])==12,
         "REVIEWED_GENERATION_PROVIDER_ROSTER")
    need(len(specs)==len(host["hostOriginalSpecs"])==9,"REVIEWED_HOST_ROSTER")
    for r in plan["actions"]:
        s=r["slot_key"]
        if r["generation_difference"]:
            g=generation[s]
            need(g["inner_sha256"]==r["prior_baseline"]["innerSha256"] and
                 g["install_sha"]==r["prior_baseline"]["oldInstallRosterSha256"],
                 "GENERATION_PLAN_BASELINE_MISMATCH")
        if r["additional_provider"]:
            p=providers[s]
            need(p["inner_sha256"]==r["prior_baseline"]["innerSha256"] and
                 p["install_roster_sha256"]==r["prior_baseline"]["oldInstallRosterSha256"],
                 "PROVIDER_PLAN_BASELINE_MISMATCH")
        if r["central_provider"]:
            need(s in providers and canon(provider_maps[s])==providers[s]["install_roster_sha256"],
                 "PROVIDER_LOCK_MEMBER_MISMATCH")
        k=specs["sdk:"+str(r["pg_major"])]
        need(k["sha256"]==r["sdk_expected"]["sha256"] and k["bytes"]==r["sdk_expected"]["bytes"] and
             k["entryCount"]==r["sdk_expected"]["entryCount"],"SDK_PLAN_HOST_LOCK_MISMATCH")
    need(set(generation)=={r["slot_key"] for r in plan["actions"] if r["generation_difference"]},
         "EXACT_GENERATION_KEYS")
    return {"status":"PREPARED_NO_FINAL_OUTPUT","generationComparisons":29,"additionalProviderComparisons":8,
            "additionalBridgeWitnessesViaExisting598":8,"buildComparisons":37,
            "priorityRows":45,"centralProviderEdges":20,"selectedSdkEdges":8,"hostObjects":9,
            "actualReviewedFinalOutputs":0,"formalBindingCount":0,"dispatches":0}
def receipt(raw,record):
    need(exact_int(len(raw),record["artifactBytes"]) and sha(raw)==record["artifactSha256"],
         "ACTUAL_READBACK_OUTER_IDENTITY")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.namelist()==["readback.json"],"SOLE_BOUNDED_READBACK_REQUIRED")
        e=z.getinfo("readback.json");kind=stat.S_IFMT((e.external_attr>>16)&0xffff)
        need(0<e.file_size<=MAX_JSON and not e.flag_bits&1 and kind in (0,stat.S_IFREG),
             "BOUNDED_READBACK_MEMBER")
        b=z.read(e)
    return parse(b),sha(b)
def sdk_binding(raw,frame,row,host):
    d=parse(raw); expected=row["sdk_expected"]
    spec=next(x for x in host["hostOriginalSpecs"] if x["key"]=="sdk:"+str(row["pg_major"]))
    need(sha(raw)==frame["sdk"]["actual_intake_receipt_sha256"] and
         d["schema"]=="pgextwin.static-local-original-receipt/v1" and
         d["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and d["key"]==spec["key"] and
         d["platformObserved"]=="Windows" and exact_int(d["formalBindingCount"],0),
         "ACTUAL_SDK_INTAKE_RECEIPT")
    a=d["actual"]
    need(a["archive"]=={"bytes":expected["bytes"],"sha256":expected["sha256"]} and
         exact_int(a["entryCount"],expected["entryCount"]),"EXACT_SDK_ARCHIVE")
    cores={x["path"]:[x["bytes"],x["sha256"]] for x in (spec["postgresMember"],spec["importMember"])}
    need(a["coreMembers"]==cores,"EXACT_SDK_CORE_MEMBERS")
    if row["selected_SDK_edge"]:
        need(a["selectedMemberRosterSha256"]==expected["selectedPgfrMemberRosterSha256"] and
             exact_int(a["selectedMemberCount"],expected["selectedPgfrMemberCount"]),
             "EXACT_SELECTED_SDK_MEMBERS")
    return sha(raw)
def reject_static_pgport_isolation(raw):
    """Do not treat a known standalone port *planning* report as the existing
    approved actual isolation receipt. This is not a PGPORT live prerequisite
    for build-only, nor a new schema requirement on actual isolation evidence.
    An independently reviewed real isolation receipt may cite static screening.
    """
    try:
        d=parse(raw)
    except (ValueError,TypeError):
        return  # Opaque existing receipt formats stay subject to independent review.
    if not isinstance(d,dict):
        return
    known_schema=d.get("schema") in (
        "pgextwin.pgport-smoke-guard-validator-summary/v1",
        "pgextwin.pgport-smoke-guard-validator-details/v1",
    )
    known_candidate=d.get("verdict") in (
        "PASS_STATIC_CANDIDATE","REJECT_DYNAMIC_EXCLUSION_RANGE","INVALID_PORT_RANGE",
    ) and "port" in d
    known_plan=d.get("status") in (
        "CANDIDATE_ONLY_NOT_RESERVED","HOLD_PGPORT_NO_ELIGIBLE_DECLARED_CANDIDATE",
        "HOLD_PGPORT_OBSERVATION_OR_CANDIDATE_INVALID",
    )
    need(not (known_schema or known_candidate or known_plan),
         "STATIC_PGPORT_REPORT_IS_NOT_ACTUAL_ISOLATION_RECEIPT")
def compare_output(raw,row,gen,bridge,gcmp,pcmp):
    slot=row["slot_key"]
    if row["generation_difference"]:
        r=next(x for x in gen["slots"] if x["slot_key"]==slot)
        c=gcmp.compare(raw,r)
        same=c["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY"
        summary={"retainedArtifactId":c["retained_artifact_id"],"retainedInstallRosterSha256":c["retained_install_roster_sha256"],
                 "candidateInstallRosterSha256":c["candidate_install_roster_sha256"],
                 "candidateInstallMemberCount":c["candidate_install_member_count"],
                 "changed":len(c["changed_install_members"]),"missing":len(c["missing_install_members"]),
                 "added":len(c["added_install_members"]),"unmodeledRuntime":len(c["additional_unmodeled_runtime_paths"])}
    else:
        need(row["additional_provider"],"NO_BUILD_COMPARATOR_FOR_THIS_ROW")
        p=next(x for x in bridge["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==slot)
        c=pcmp.compare_final(raw,p,bridge["actualRetainedProviderInstallMembers"][slot])
        same=c["sameProviderInstallBytesOnly"]
        summary={"retainedArtifactId":p["retained_artifact_id"],"retainedInstallRosterSha256":c["retainedInstallRosterSha256"],
                 "candidateInstallRosterSha256":c["actualInstallRosterSha256"],
                 "candidateInstallMemberCount":c["actualInstallMemberCount"],
                 "changed":len(c["changed"]),"missing":len(c["removed"]),"added":len(c["added"]),
                 "unmodeledRuntime":len(c["extraRuntimePaths"])}
    return {"sameInstallBytesOnly":same,**summary}
def review(contract,row,frame_raw,approval_raw,genuine_approval_sha,record,outer,package,
           sdk_raw,provider_inputs,receipt_raws):
    prep,gcmp,pcmp,plan,gen,bridge,host=contract
    need(row["kind"]=="BUILD_COMPARE","BRIDGE_WITNESS_USE_EXISTING_598")
    frame=parse(frame_raw);approval=parse(approval_raw);wf=frame["workflow"]
    ash=sha(approval_raw);fsha=sha(frame_raw)
    need(hex64(genuine_approval_sha) and ash==genuine_approval_sha,"MUSE_APPROVAL_REHASH_MISMATCH")
    need(record["schema"]=="pgextwin.private-single-slot-run-observation/v1" and
         record["repository"]==wf["repository"] and exact_int(record["repositoryId"],wf["repository_id"]) and
         record["repositoryVisibility"]=="private" and record["workflowPath"]==wf["path"] and
         record["head"]==wf["head"] and record["ref"]==wf["ref"] and record["event"]=="workflow_dispatch" and
         ident(record["run"]) and ident(record["artifactId"]) and exact_int(record["attempt"],1),
         "INDEPENDENT_RUN_REF_HEAD_REPO_ATTEMPT")
    need(record["status"]=="completed" and record["conclusion"]=="success","BUILD_RUN_NOT_COMPLETED_SUCCESS")
    start=record["runStartedEpoch"]
    need(type(start) is int and start>0 and start<=int(time.time())+60,"ACTUAL_RUN_START_EPOCH")
    d,rsha=receipt(outer,record);s=d["stage"];result=d["result"];p=s["preflight"]
    guard_epoch=p["guardObservedEpoch"]
    need(type(guard_epoch) is int and start-60<=guard_epoch<=int(time.time())+60,
         "ACTUAL_GUARD_OBSERVATION_EPOCH")
    # Re-use #592 unchanged with the actual observed guard clock, not a stale
    # copy of the approval time or just the job start clock.
    # This is historical verification only; discard its proposed dispatch inputs.
    original_clock=prep.time
    try:
        prep.time=types.SimpleNamespace(time=lambda:guard_epoch)
        proposal=prep.validate_future(plan,row,"BUILD_COMPARE",frame,fsha,approval,ash)
    except (ValueError,KeyError,TypeError,AttributeError) as e:
        raise Hold("EXISTING_592_FRAME_OR_APPROVAL_INVALID") from None
    finally:
        prep.time=original_clock
    need(d["schema"]=="pgextwin.final-private-build-readback/v1" and d["repo"]==record["repository"] and
         d["run"]==record["run"] and d["commit"]==record["head"] and d["ref"]==record["ref"] and
         exact_int(d["attempt"],1) and d["scope"]==row["planned_scope"] and d["slot"]==row["slot_key"] and
         d["mode"]=="BUILD_COMPARE","READBACK_ACTUAL_RUN_AND_SCOPE")
    p=s["preflight"]
    need(p["approvalRecordSha256"]==ash and exact_int(p["issuedEpoch"],approval["recorded_epoch"]) and
         p["sdkPreflight"]==proposal["input_values"]["sdk_preflight"] and s["candidateInputManifestSha256"]==fsha,
         "READBACK_ACTUAL_APPROVAL_CAPSULE")
    # Observed values must be emitted by the private route, not populated from
    # expected values after the run. Certain digests (recipe/notice) may be
    # canonical roster digests, so do not reinterpret them as raw-file hashes.
    mapping={"candidateSourceHead":"candidate_source_head","effectiveRecipeSha256":"effective_recipe_sha256",
             "extensionUpstreamCommit":"extension_upstream_commit","sourceReceiptSha256":"actual_source_archive_or_checkout_receipt_sha256",
             "toolchainReceiptSha256":"actual_toolchain_receipt_sha256","noticeInputRosterSha256":"actual_notice_input_roster_sha256"}
    need(all(s[k]==frame[v] for k,v in mapping.items()),"ACTUAL_RECIPE_SOURCE_TOOLCHAIN_NOTICE_POINTERS")
    need(s["sdkSha256"]==frame["sdk"]["sha256"] and exact_int(s["sdkEntryCount"],frame["sdk"]["entry_count"]) and
         s["sdkIntakeReceiptSha256"]==sdk_binding(sdk_raw,frame,row,host),"ACTUAL_SDK_STAGE_JOIN")
    # The existing frame binds these exact actual receipt hashes; validate raw
    # files only, without leaking contents or assuming a new semantic schema.
    refs={"reviewed_workflow":wf["reviewed_workflow_raw_sha256"],
          "source":frame["actual_source_archive_or_checkout_receipt_sha256"],
          "toolchain":frame["actual_toolchain_receipt_sha256"],
          "transport":frame["host"]["private_transport_receipt_sha256"],
          "isolation":frame["host"]["approved_isolation_preflight_sha256"],
          "winflex":frame["host"]["winflex_host_intake_receipt_sha256"]}
    if row["extension"]=="http":
        refs["curl"]=frame["curl_source"]["receipt_sha256"]
    need(set(receipt_raws)==set(refs) and all(sha(receipt_raws[k])==v for k,v in refs.items()),
         "ACTUAL_EXISTING_INPUT_RECEIPT_BYTES")
    reject_static_pgport_isolation(receipt_raws["isolation"])
    actual_workflow=receipt_raws["reviewed_workflow"]
    need(hashlib.sha1(b"blob "+str(len(actual_workflow)).encode()+b"\0"+actual_workflow).hexdigest()==wf["reviewed_workflow_git_blob"] and
         s["reviewedWorkflowRawSha256"]==refs["reviewed_workflow"],"ACTUAL_REVIEWED_PRIVATE_ROUTE_BYTES")
    need(s["transportReceiptSha256"]==refs["transport"] and s["isolationPreflightSha256"]==refs["isolation"] and
         s["winflexHostIntakeReceiptSha256"]==refs["winflex"] and
         (row["extension"]!="http" or s["curlSourceReceiptSha256"]==refs["curl"]),
         "ACTUAL_HOST_INPUT_JOIN")
    by_key={x["provider_slot_key"]:x for x in frame["provider_inputs"]}
    need(set(provider_inputs)==set(by_key)==set(s["providerInputs"]),"ACTUAL_PROVIDER_SET")
    for k,(raw,producer_readback,producer_approval) in provider_inputs.items():
        b=by_key[k]
        facts=pcmp.closed_roster(raw,allow_dirs=True)
        ins={n:v for n,v in facts.items() if pcmp.INSTALL.fullmatch(n)}
        observed={"innerSha256":sha(raw),"installRosterSha256":canon(ins),
                  "producerReadbackSha256":sha(producer_readback),"trueProducerApprovalRehash":sha(producer_approval)}
        need(observed=={"innerSha256":b["actual_final_inner_sha256"],"installRosterSha256":b["actual_final_install_roster_sha256"],
                        "producerReadbackSha256":b["producer_readback_sha256"],"trueProducerApprovalRehash":b["true_producer_approval_rehash"]}==
             s["providerInputs"][k],"ACTUAL_PROVIDER_BYTE_JOIN")
    need(result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and exact_int(result["buildExit"],0) and
         result["runtimeExecuted"] is False and result["normalServerStopOrNotStarted"] is True and
         result["cleanupSafe"] is True and all(d[k] is True for k in ("workspaceRemoved","taskRemoved","egressRulesRemoved")) and
         exact_int(d["formalBindingCount"],0),"BUILD_ONLY_CLEANUP_AND_SCOPE")
    x=compare_output(package,row,gen,bridge,gcmp,pcmp)
    need(s["packageSha256"]==sha(package) and exact_int(s["packageBytes"],len(package)) and
         s["installedMemberRosterSha256"]==x["candidateInstallRosterSha256"] and
         exact_int(s["installedMemberCount"],x["candidateInstallMemberCount"]),"ACTUAL_FINAL_PACKAGE_IDENTITY")
    return {"status":"BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL",
            "slot_key":row["slot_key"],"sequence":row["sequence"],"run":record["run"],"head":record["head"],
            "artifactId":record["artifactId"],"readbackSha256":rsha,"approvalFileSha256":ash,
            "candidateArchiveSha256":sha(package),"candidateArchiveBytes":len(package),"comparison":x,
            "nextReview":"CHECK_EXISTING_RUNTIME_BINDING_OR_BOUNDED_WITNESS" if x["sameInstallBytesOnly"] else "MATERIAL_CHANGE_REVIEW_AND_EXISTING_TARGETED_WITNESS",
            "scopeOnly":"BUILD_COMPARE","formalBindingCount":0,"runtimeCertified":False,"dispatches":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--reviewed-inputs",type=pathlib.Path,required=True)
    a.add_argument("--slot")
    for n in ("frame","approval","run-record","readback-zip","package","sdk-receipt","bound-files"):
        a.add_argument("--"+n,type=pathlib.Path)
    a.add_argument("--genuine-approval-sha256")
    q=a.parse_args()
    try:
        c=load_contract(q.reviewed_inputs)
        info=inventory(c[0],c[3],c[4],c[5],c[6])
        if q.slot is None:
            print(json.dumps(info,sort_keys=True));return 0
        row=next(r for r in c[3]["actions"] if r["slot_key"]==q.slot)
        need(row["kind"]=="BUILD_COMPARE","BRIDGE_WITNESS_USE_EXISTING_598")
        need(all(getattr(q,n) is not None for n in ("frame","approval","run_record","readback_zip","package","sdk_receipt","bound_files")),
             "ACTUAL_PRIVATE_BUILD_INPUTS_NOT_SUPPLIED")
        bound=parse(read(q.bound_files,MAX_JSON))
        need(set(bound)=={"receipts","providers"},"BOUND_FILE_FIELDS")
        receipts={k:read(pathlib.Path(v),MAX_JSON) for k,v in bound["receipts"].items()}
        providers={}
        for k,v in bound["providers"].items():
            need(set(v)=={"package","producer_readback","producer_approval"},"BOUND_PROVIDER_FIELDS")
            providers[k]=(read(pathlib.Path(v["package"]),MAX_PACKAGE),read(pathlib.Path(v["producer_readback"]),MAX_JSON),
                          read(pathlib.Path(v["producer_approval"]),MAX_JSON))
        r=review(c,row,read(q.frame,MAX_JSON),read(q.approval,MAX_JSON),q.genuine_approval_sha256,
                 parse(read(q.run_record,MAX_JSON)),read(q.readback_zip,MAX_RECEIPT),read(q.package,MAX_PACKAGE),
                 read(q.sdk_receipt,MAX_JSON),providers,receipts)
        print(json.dumps(r,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,AttributeError,StopIteration,OSError,zipfile.BadZipFile,RuntimeError,OverflowError) as e:
        print(json.dumps({"status":"HOLD_NOT_REVIEWABLE","reason":str(e) if isinstance(e,Hold) else type(e).__name__,
                          "formalBindingCount":0,"runtimeCertified":False,"dispatches":0}))
        return 2

if __name__=="__main__":
    raise SystemExit(main())
