#!/usr/bin/env python3
"""Opt-in private artifact retention of the newly built same-Run own package.

Use only after the existing runtime and cleanup checks passed. This does not
retain any SDK, source, upstream artifacts, secrets, or prior Run packages.
No change to the existing verdicts; the genuine runtime ticket must request
this exact private output. A separate component readback is not formal closure.
"""
import argparse, base64, hashlib, importlib.util, io, json, pathlib, sys, zipfile

FLAG = "allow_private_same_run_own_package_artifact"
SLOTS = {f"{e}|{m}" for e in ("pgfr_analyze","timeseries") for m in (15,16,17,18)}
MEMBER = "unsigned-inner.zip"
REVIEWER_BLOB = "ecb1e750677303774490cf7fb634e5526532f6fa"  # #662 unchanged
PASS = {"pgfr_analyze":"PASS_REPRESENTATIVE_PGFR_ANALYZE_REPORTS_AND_LOCKED_DEPENDENCIES",
        "timeseries":"PASS_UPSTREAM_REGRESS_1_OF_3_POLICY_A"}
MAX_PACKAGE = 512 * 1024 * 1024
MAX_JSON = 4 * 1024 * 1024

def need(x,reason):
    if not x:raise ValueError(reason)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()
def packet(x):return (json.dumps(x,sort_keys=True,separators=(",",":"))+"\n").encode()

def parse(raw):
    def pairs(items):
        d={}
        for k,v in items:
            need(k not in d,"DUPLICATE_ORIGINAL_JSON_KEY")
            d[k]=v
        return d
    d=json.loads(raw,object_pairs_hook=pairs)
    need(type(d) is dict,"ORIGINAL_JSON_OBJECT")
    return d

def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)

def read(path,bound):
    path=pathlib.Path(path)
    need(path.is_file() and not path.is_symlink(),"ACTUAL_ORIGINAL_REGULAR_FILE")
    with path.open("rb") as f:b=f.read(bound+1)
    need(0<len(b)<=bound,"ACTUAL_ORIGINAL_BOUNDED_FILE")
    return b

def requested(approval):
    return approval.get(FLAG) is True

def package_fact(inner):
    need(type(inner) is bytes and 0<len(inner)<=MAX_PACKAGE,"ACTUAL_SAME_RUN_OWN_PACKAGE_BYTES")
    return {"bytes":len(inner),"sha256":sha(inner)}

def exact_pair_readback(d,inner):
    # This is an output byte binding, not a new runtime acceptance test.
    s=d["stage"];result=d["result"];slot=d["slot"]
    f=package_fact(inner)
    need(slot in SLOTS and d["mode"]=="BRIDGE_WITNESS" and d["formalBindingCount"]==0
         and d["repo"]=="pgextwin/private-prep" and d["ref"]=="refs/heads/candidate/final-296-v1"
         and result["status"]==PASS[slot.split("|")[0]] and result["runtimeExecuted"] is True
         and result["cleanupSafe"] is True and result["normalServerStopOrNotStarted"] is True
         and all(d[k] is True for k in ("workspaceRemoved","driverWorkspaceRemoved","taskRemoved","egressRulesRemoved","actualPriorOriginalsDeleted"))
         and s["packageBytes"]==f["bytes"] and s["packageSha256"]==f["sha256"],
         "ACTUAL_SAME_RUN_OWN_OUTPUT_BINDING")
    return {"member":MEMBER,**f,"sameRun":True,"run":d["run"],"head":d["commit"],
            "slot":slot,"scope":d["scope"],"mode":d["mode"],
            "frameSha256":s["candidateInputManifestSha256"],"approvalSha256":s["preflight"]["approvalRecordSha256"],
            "privateDiagnosticOutputOnly":True,"formalBindingCount":0}

def emit_pair(out,inner,d,approval):
    """Publish the *local* artifact pair atomically after verified cleanup.
    Existing uploader lists only exact final names under the private Run dir.
    """
    out=pathlib.Path(out)
    need(requested(approval),"EXACT_PRIVATE_OWN_PACKAGE_RETENTION_TICKET")
    descriptor=exact_pair_readback(d,inner)
    # All preceding existing checks passed. The work copy was unlinked and
    # owned workspace removed, but the newly created private copy now exists.
    need(d["stage"]["actualOwnPackageDeleted"] is True,"ACTUAL_WORK_PACKAGE_DELETE")
    d["stage"]["actualOwnPackageDeleted"]=False
    d["stage"]["actualOwnPackageWorkCopyDeleted"]=True
    d["stage"]["actualOwnPackagePrivateArtifact"]=descriptor
    need(out.is_dir() and not out.is_symlink() and not any(out.iterdir()),"EMPTY_OWNED_OUTPUT_DIR")
    pending=out.with_name(out.name+"-same-run-own-pair-pending")
    pending.mkdir(exist_ok=False)
    owned=True
    try:
        save(pending/MEMBER,inner)
        save(pending/"readback.json",packet(d))
        need(package_fact(read(pending/MEMBER,MAX_PACKAGE))==package_fact(inner),"OWN_PAIR_LOCAL_BYTE_READBACK")
        # No artifact path can expose a half-written pair. Rename the
        # completed sibling directory only after both writes succeeded.
        out.rmdir()
        pending.rename(out)
        owned=False
    finally:
        if owned:
            # Only two exact names in our newly-created pending directory.
            # A failure cannot create an unsigned file at the uploader path.
            for name in (MEMBER,"readback.json"):
                p=pending/name
                if p.exists():p.unlink()
            pending.rmdir()
            if not out.exists():out.mkdir(exist_ok=False)

def retained_members(slot):
    bases={"private-frame.json","approval.json"}
    names=("sdk","isolation","source","notice","provider","producer-frame","producer-approval",
           "record-output","record-frame","record-approval") if slot.startswith("pgfr_analyze|") else (
           "sdk","isolation","source","notice","cron","cron-frame","cron-approval",
           "partman","partman-frame","partman-approval")
    return bases|{"receipts/"+n+".json" for n in names}

def dispatch_bytes(original,slot):
    event=parse(original);inp=event.get("inputs",event)
    need(inp["slot"]==slot and inp["mode"]=="runtime_witness","ORIGINAL_SAME_RUN_DISPATCH_SLOT_MODE")
    e=inp["private_input_envelope"]
    need(type(e) is str and e.isascii() and 0<len(e)<=48000,"ORIGINAL_PRIVATE_ENVELOPE")
    d=parse(e);need(set(d)==retained_members(slot),"ORIGINAL_SAME_RUN_RECEIPT_SET")
    raws={}
    for name,v in d.items():
        b=base64.b64decode(v,validate=True)
        need(0<len(b)<=36000 and base64.b64encode(b).decode()==v,"ORIGINAL_RECEIPT_ENCODING")
        parse(b);raws[name]=b
    return inp,raws

def exact_outer(raw,identity):
    need(len(raw)==identity["outerBytes"] and sha(raw)==identity["outerSha256"],"ORIGINAL_SAME_RUN_OUTER_SHA")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(len(z.infolist())==2 and set(z.namelist())=={MEMBER,"readback.json"}
             and z.getinfo(MEMBER).file_size<=MAX_PACKAGE and z.getinfo("readback.json").file_size<=MAX_JSON
             and z.testzip() is None,"EXACT_SAME_RUN_OWN_ARTIFACT_PAIR")
        inner=z.read(MEMBER);rb=z.read("readback.json")
    if identity.get("expectedReadbackSha256") is not None:
        need(sha(rb)==identity["expectedReadbackSha256"],"ORIGINAL_SAME_RUN_READBACK_SHA")
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        need(z.testzip() is None,"ORIGINAL_SAME_RUN_OWN_PACKAGE_CRC")
    return inner,rb

def review_component(reviewer,slot,outer,loc,dispatch,approval_sha):
    """Reuse exact #662 strict receipt/approval components on original bytes.
    The old connected final-review API is deliberately *not* called with
    fabricated separate-producer fields or re-packed sole-readback ZIPs.
    """
    need(slot in SLOTS,"EXACT_SAME_RUN_OWN_CAPTURE_SLOT")
    identity=reviewer.runtime_locator(loc)
    inner,rb=exact_outer(outer,identity)
    d=parse(rb);s=d["stage"];pre=s["preflight"]
    inp,raws=dispatch_bytes(dispatch,slot)
    fr=parse(raws["private-frame.json"]);ar=parse(raws["approval.json"])
    fsha=sha(raws["private-frame.json"]);ash=sha(raws["approval.json"])
    need(ash==approval_sha==pre["approvalRecordSha256"] and fsha==s["candidateInputManifestSha256"]
         and inp["expected_commit"]==fr["candidate_source_head"]==d["commit"]==loc["head"]
         and d["repo"]==loc["repository"]==fr["workflow"]["repository"]=="pgextwin/private-prep"
         and d["ref"]==loc["ref"]==fr["workflow"]["ref"]=="refs/heads/candidate/final-296-v1"
         and fr["workflow"]["head"]==d["commit"] and d["slot"]==fr["slot_key"]==ar["slot_key"]==slot
         and loc["repositoryVisibility"]=="private" and loc["event"]=="workflow_dispatch"
         and loc["workflowPath"]==fr["workflow"]["path"]==".github/workflows/single-slot-final.yml"
         and fr["workflow"]["repository_id"]==loc["repositoryId"]
         and d["schema"]=="pgextwin.final-private-runtime-readback/v1"
         and fr["schema"]=="pgextwin.final-candidate-private-frame/v1"
         and ar["schema"]=="pgextwin.final-candidate-private-approval/v1"
         and s["candidateSourceHead"]==d["commit"]
         and d["scope"]==fr["scope"]==ar["scope"] and d["mode"]==fr["mode"]==ar["mode"]=="BRIDGE_WITNESS"
         and fr["actual_final_package"] is None and s["effectiveRecipeSha256"]==fr["effective_recipe_sha256"]
         and ar["candidate_input_manifest_sha256"]==fsha and ar["workflow_head"]==d["commit"]
         and ar["workflow_ref"]==d["ref"] and ar["repository_id"]==loc["repositoryId"]
         and ar["approved"] is True and ar["private_diagnostic_output_only"] is True
         and ar["private_dispatch_inputs_only"] is True and ar["no_formal_actions"] is True
         and ar["no_other_external_get_or_public_output"] is True and requested(ar),
         "ACTUAL_SAME_RUN_FRAME_AND_GENUINE_APPROVAL_BINDING")
    # Keep the exact #662 checks and the actual original guard clock/receipt
    # rather than treating the historical approval as a live new ticket.
    reviewer.strict_runtime_receipt(d,identity,slot)
    reviewer.strict_runtime_approval(ar,fr,d)
    guard=pre["guardObservedEpoch"]
    need(type(guard) is int and type(loc["runStartedEpoch"]) is int and loc["runStartedEpoch"]>0 and loc["runStartedEpoch"]-60<=guard
         and -60<=guard-ar["recorded_epoch"]<=900 and pre["sdkPreflight"]==inp["sdk_preflight"],
         "ACTUAL_SAME_RUN_RECORDED_GUARD_EPOCH")
    need(sha(raws["receipts/sdk.json"])==fr["sdk"]["actual_intake_receipt_sha256"]
         and s["sdkSha256"]==fr["sdk"]["sha256"] and s["sdkEntryCount"]==fr["sdk"]["entry_count"] and
         sha(raws["receipts/isolation.json"])==fr["host"]["approved_isolation_preflight_sha256"],
         "ORIGINAL_COMMON_SDK_AND_ISOLATION_POINTER")
    if slot.startswith("pgfr_analyze|"):
        need(sha(raws["receipts/provider.json"])==fr["actual_provider_descriptor_sha256"]==s["providerInputDescriptorSha256"]
             and sha(raws["receipts/record-output.json"])==fr["actual_record_output_descriptor_sha256"]==s["recordOutputDescriptorSha256"],
             "ACTUAL_ANALYZE_SOURCE_PROVIDER_DESCRIPTOR")
    else:
        need([sha(raws["receipts/"+n+".json"]) for n in ("cron","partman")]==fr["timeseries_provider_descriptor_sha256"]==s["providerDescriptorSha256"],
             "ACTUAL_TIMESERIES_SOURCE_PROVIDER_DESCRIPTORS")
    expected=exact_pair_readback(d,inner)
    need(s["actualOwnPackageDeleted"] is False and s["actualOwnPackageWorkCopyDeleted"] is True
         and s["actualOwnPackagePrivateArtifact"]==expected,"EXACT_CAPTURE_ARTIFACT_DESCRIPTOR")
    # The original approval + one actual same-Run outer now bind the own
    # package and original runtime. Provider package and final same-Run
    # connected review remain separate; do not project a legacy final frame.
    return {"status":"EXACT_SAME_RUN_OWN_PAIR_COMPONENT_REVIEWABLE_NOT_FORMAL","slot":slot,
            "run":d["run"],"artifactId":loc["artifactId"],"head":d["commit"],
            "outerSha256":sha(outer),"readbackSha256":sha(rb),"frameSha256":fsha,
            "approvalSha256":ash,"ownPackage":expected,"strict662ComponentsMatched":True,
            "actualFinalReviewableEdges":0,"formalBindingCount":0,"dispatches":0},inner,rb,raws

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--slot",choices=sorted(SLOTS),required=True)
    for n in ("outer","locator","dispatch","approval-sha256","reviewer-662","out"):
        a.add_argument("--"+n,type=pathlib.Path,required=True)
    v=a.parse_args()
    try:
        need(blob(read(v.reviewer_662,MAX_JSON))==REVIEWER_BLOB,"EXACT_EXISTING_662_REVIEWER")
        spec=importlib.util.spec_from_file_location("reviewed_662",v.reviewer_662)
        rev=importlib.util.module_from_spec(spec);spec.loader.exec_module(rev)
        independent=read(v.approval_sha256,4096).decode("ascii").split()[0]
        locraw=read(v.locator,MAX_JSON);draw=read(v.dispatch,MAX_JSON)
        outer=read(v.outer,MAX_PACKAGE+MAX_JSON)
        result,inner,rb,raws=review_component(rev,v.slot,outer,parse(locraw),draw,independent)
        out=v.out;out.mkdir(exist_ok=False,mode=0o700)
        save(out/"artifact.zip",outer)
        save(out/MEMBER,inner);save(out/"readback.json",rb)
        save(out/"original-dispatch.json",draw);save(out/"original-run-observation.json",locraw)
        for name,b in raws.items():save(out/name,b)
        save(out/"component-review.json",packet(result))
        print(json.dumps(result,sort_keys=True))
        return 0
    except (ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile,IndexError):
        print(json.dumps({"status":"HOLD_ORIGINAL_PAIR_OR_COMPONENT_INPUT","actualFinalReviewableEdges":0,"formalBindingCount":0,"dispatches":0}))
        return 2

if __name__=="__main__":sys.exit(main())
