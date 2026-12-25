#!/usr/bin/env python3
"""Read-only execution entry for the exact existing 28 dependency edges.

Reuses the reviewed #590 provider/SDK comparator and #598 receipt composer,
joins one shared actual provider per slot to all its consumers, and returns
edge-level results. Historical observations are never final candidate bindings.
No build, extraction, network, install, dispatch, signing, or release.
"""
import argparse, hashlib, json, pathlib, platform, re, stat, types, zipfile, os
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
            d,digest=comp.read_receipt(pathlib.Path(inputs["consumers"][key]),hist[key])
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
def reviewed_provider(c,key,values):
    """Use an independently reviewed #618 build result; join its original bytes once per provider.
    Does not recertify #618's source/toolchain/host/approval work.
    """
    pcmp,comp,bridge,host,providers,consumers,sdk,hist,g=c
    need(set(values)=={"package","producerReadback","producerApproval","producerReview","genuineApprovalSha256"},
         "FINAL_PROVIDER_INPUT_FIELDS")
    raw=read(values["package"],MAX_PACKAGE)
    pr=read(values["producerReadback"],MAX_JSON); ar=read(values["producerApproval"],MAX_JSON)
    rr=parse(read(values["producerReview"],MAX_JSON))
    need(rr["status"]=="BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL" and rr["scopeOnly"]=="BUILD_COMPARE" and
         rr["slot_key"]==key and rr["formalBindingCount"]==0 and rr["runtimeCertified"] is False,
         "EXISTING_618_PROVIDER_REVIEW_REQUIRED")
    p=providers[key]
    result=pcmp.compare_final(raw,p,bridge["actualRetainedProviderInstallMembers"][key])
    d=parse(pr)
    need(d["slot"]==key and str(d["run"])==str(rr["run"]) and d["commit"]==rr["head"] and
         d["stage"]["packageSha256"]==rr["candidateArchiveSha256"]==sha(raw) and
         rr["candidateArchiveBytes"]==len(raw) and rr["comparison"]["candidateInstallRosterSha256"]==result["actualInstallRosterSha256"] and
         d["stage"]["preflight"]["approvalRecordSha256"]==rr["approvalFileSha256"]==sha(ar)==values["genuineApprovalSha256"] and
         rr["readbackSha256"]==sha(pr),"ACTUAL_PROVIDER_OUTPUT_AND_ORIGINAL_APPROVAL_JOIN")
    return {"slot":key,"packagePath":values["package"],"inner":sha(raw),"roster":result["actualInstallRosterSha256"],
            "producerReadback":sha(pr),"producerApproval":sha(ar),"comparison":result}
def sdk_receipt(c,key,path):
    # Shared actual host static-intake receipt, not the expected SDK lock.
    _,_,_,host,_,_,sdk,_,_=c
    spec=next(x for x in host["hostOriginalSpecs"] if x["key"]=="sdk:"+key)
    raw=read(path,MAX_JSON);d=parse(raw);a=d["actual"]
    need(d["schema"]=="pgextwin.static-local-original-receipt/v1" and d["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and
         d["platformObserved"]=="Windows" and d["key"]==spec["key"] and d["formalBindingCount"]==0 and
         a["archive"]=={"bytes":spec["bytes"],"sha256":spec["sha256"]} and a["entryCount"]==spec["entryCount"] and
         a["coreMembers"]=={x["path"]:[x["bytes"],x["sha256"]] for x in (spec["postgresMember"],spec["importMember"])} and
         a["selectedMemberCount"]==spec["selectedMemberCount"] and
         a["selectedMemberRosterSha256"]==sdk[key]["member_roster_sha256"],
         "EXISTING_ACTUAL_598_SDK_RECEIPT_REQUIRED")
    return {"status":"EXACT_EXISTING_SDK_INTAKE_RECEIPT","receiptSha256":sha(raw)}
def final_review(c,inputs):
    pcmp,comp,bridge,host,providers,consumers,sdk,hist,g=c
    need(set(inputs)=={"providers","consumers","sdkReceipts"},"FINAL_INPUT_FIELDS")
    only_known(inputs["providers"],providers);only_known(inputs["consumers"],consumers);only_known(inputs["sdkReceipts"],sdk)
    pmap={};ps={};rs={};ss={}
    for k in providers:
        if k not in inputs["providers"]:ps[k]={"status":"MISSING_ACTUAL_PROVIDER_PACKAGE_AND_PRODUCER_REVIEW"};continue
        try:
            v=reviewed_provider(c,k,inputs["providers"][k]);pmap[k]=v
            ps[k]={"status":"ACTUAL_PROVIDER_INPUT_REVIEWABLE","innerSha256":v["inner"],"installRosterSha256":v["roster"],
                   "producerReadbackSha256":v["producerReadback"],"producerApprovalSha256":v["producerApproval"],
                   "sameProviderInstallBytesOnly":v["comparison"]["sameProviderInstallBytesOnly"]}
        except ERRORS as e:ps[k]={"status":"HOLD_ACTUAL_PROVIDER","reason":err(e)}
    for k in sdk:
        if k not in inputs["sdkReceipts"]:ss[k]={"status":"MISSING_ACTUAL_SDK_INTAKE_RECEIPT"};continue
        try:ss[k]=sdk_receipt(c,k,inputs["sdkReceipts"][k])
        except ERRORS as e:ss[k]={"status":"HOLD_SDK_RECEIPT","reason":err(e)}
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
            need(set(v)=={"readback","identity","frame","approval","package","genuineApprovalSha256"},"FINAL_CONSUMER_INPUT_FIELDS")
            fr=parse(read(v["frame"],MAX_JSON))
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
            if k.startswith("pgfr_record|"):
                need(sha(read(v["package"],MAX_PACKAGE))==pmap[k]["inner"],"RECORD_OWN_AND_SHARED_PROVIDER_PACKAGE_DIFFER")
            identity=parse(read(v["identity"],MAX_JSON))
            # #598 owns actual runtime before/after, same-PG payload, source frame,
            # original runtime approval, SDK, owned-module and cleanup comparison.
            result=comp.review_final(bridge,pcmp,pathlib.Path(v["package"]),
                       {x:pathlib.Path(pmap[x]["packagePath"]) for x in req},
                       pathlib.Path(inputs["sdkReceipts"][major]),pathlib.Path(v["frame"]),
                       pathlib.Path(v["approval"]),identity,pathlib.Path(v["readback"]))
            # Preserve the same raw inputs across the second read by the reviewed helper.
            need(sha(read(v["approval"],MAX_JSON))==sha(apr)==result["runtimeApprovalFileRehash"] and
                 sha(read(inputs["sdkReceipts"][major],MAX_JSON))==ss[major]["receiptSha256"]==result["sdkStaticIntakeReceiptSha256"],
                 "RUNTIME_INPUT_CHANGED_DURING_REVIEW")
            observed={x["provider_slot_key"]:x["actualInnerSha256"] for x in result["providerComparison"]}
            need(observed=={x:pmap[x]["inner"] for x in req},"SHARED_PROVIDER_CHANGED_DURING_REVIEW")
            rs[k]=result
        except ERRORS as e:rs[k]={"status":"HOLD_FINAL_CONSUMER","reason":err(e)}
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
    return {"mode":"ACTUAL_FINAL_READ_ONLY","edges":edges,"providerInputs":ps,"consumerReceipts":rs,"sdkReceipts":ss,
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
        out=historical_review(c,inputs) if q.mode=="historical" else final_review(c,inputs)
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
