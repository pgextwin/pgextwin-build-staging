#!/usr/bin/env python3
"""Fixture integration for actual corrected producer->bridge execution entry.
No actual approval/output is generated; synthetic frames/receipts stay in memory.
"""
import argparse, copy, hashlib, io, json, pathlib, runpy, time, types, zipfile

def load_module(name,raw):
    m=types.ModuleType(name);exec(compile(raw,name,"exec"),m.__dict__);return m

def retie_static(builder,t,case):
    f=json.loads(case["frame_raw"]);a=json.loads(case["approval_raw"])
    receipt=t.raw({"schema":"pgextwin.pgport-smoke-guard-validator-summary/v1","fixtureOnly":True})
    case["receipt_raws"]["isolation"]=receipt
    f["host"]["approved_isolation_preflight_sha256"]=builder.sha(receipt)
    case["frame_raw"]=t.raw(f);fsha=builder.sha(case["frame_raw"])
    a["candidate_input_manifest_sha256"]=fsha
    case["approval_raw"]=t.raw(a);ash=builder.sha(case["approval_raw"])
    case["genuine_approval_sha"]=ash
    def change(d):
        s=d["stage"];p=s["preflight"]
        s["candidateInputManifestSha256"]=fsha
        s["isolationPreflightSha256"]=builder.sha(receipt)
        p["approvalRecordSha256"]=ash
        p["sdkPreflight"]=f"v1:{f['scope']}:{f['workflow']['head']}:{a['recorded_epoch']}:{ash}:{f['sdk']['sha256']}"
    t.replace_readback(case,change)
    return case

def run_tests(m,c,builder,bc,old_builder,t,old_raw):
    rows,inv=m["connected_inventory"](c,builder,bc)
    assert len(rows)==12 and inv["buildComparisons"]==37
    assert sum(len(r["depends_on_provider_slots"]) for r in rows.values())==4
    key="pg_cron|15";row=rows[key]
    package=t.archive([("lib/fixture.dll",b"fixture-only-no-DLL"),("share/extension/fixture.control",b"fixture")])
    now=int(time.time())
    good=t.make_case(builder,bc,row,package,now)
    bad=retie_static(builder,t,copy.deepcopy(good))
    # This is a regenerated synthetic fixture, not an actual producer or approval.
    # Old #618's summary was reviewable even for a static PGPORT-only isolation receipt.
    rr=old_builder.review(bc,**bad)
    assert rr["status"]=="BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL"
    with zipfile.ZipFile(io.BytesIO(bad["outer"])) as z:pr=z.read("readback.json")
    old_values={"package":"package","producerReadback":"old-readback","producerApproval":"approval",
                "producerReview":"summary","genuineApprovalSha256":bad["genuine_approval_sha"]}
    files={"package":bad["package"],"old-readback":pr,"approval":bad["approval_raw"],"summary":t.raw(rr)}
    # The legacy #626 summary parser could accept this syntactically despite the
    # producer having failed the later #622 isolation check.
    original=m["read"];m["read"]=lambda path,limit:files[str(path)]
    try:
        legacy=m["reviewed_provider"](c,key,old_values)
        assert legacy["inner"]==builder.sha(bad["package"])
        blocked=m["final_review"](c,{"providers":{key:old_values},"consumers":{},"sdkReceipts":{}})
        assert blocked["providerInputs"][key]["reason"]=="CORRECTED_622_PRODUCER_REVIEW_NOT_CONNECTED"
        assert blocked["actualFinalReviewableEdges"]==0
    finally:m["read"]=original
    denied=["unconnected older producer-summary route"]
    try:m["corrected_producer_module"](old_raw)
    except m["Hold"]:denied.append("old #618 code pin")
    else:raise AssertionError("old producer checker admitted")
    def fixture_inputs(case):
        fs={"package":case["package"],"frame":case["frame_raw"],"approval":case["approval_raw"],
            "record":t.raw(case["record"]),"readback":case["outer"],"sdk":case["sdk_raw"]}
        receipt_paths={}
        for name,raw in case["receipt_raws"].items():
            p="receipt-"+name;receipt_paths[name]=p;fs[p]=raw
        vals={"package":"package","producerFrame":"frame","producerApproval":"approval",
              "producerRunRecord":"record","producerReadbackZip":"readback","genuineApprovalSha256":case["genuine_approval_sha"],
              "receiptFiles":receipt_paths}
        return fs,vals,{"providers":{key:vals},"consumers":{},"sdkReceipts":{"15":"sdk"}}
    fs,vals,inputs=fixture_inputs(bad)
    original=m["read"];m["read"]=lambda path,limit:fs[str(path)]
    try:
        connected=m["connected_reviewer"](c,builder,bc,inputs)
        try:connected(c,key,vals)
        except builder.Hold as exc:
            assert str(exc)=="STATIC_PGPORT_REPORT_IS_NOT_ACTUAL_ISOLATION_RECEIPT"
            denied.append("static PGPORT receipt through connected #622 reviewer")
        else:raise AssertionError("static PGPORT passed connected corrected reviewer")
    finally:m["read"]=original
    fs,vals,inputs=fixture_inputs(good)
    original=m["read"];m["read"]=lambda path,limit:fs[str(path)]
    actual_review=builder.review;calls=[]
    def counted(*a,**kw):
        calls.append(1);return actual_review(*a,**kw)
    builder.review=counted
    try:
        connected=m["connected_reviewer"](c,builder,bc,inputs)
        one=connected(c,key,vals);two=connected(c,key,vals)
        assert one==two and len(calls)==1
        with zipfile.ZipFile(io.BytesIO(good["outer"])) as z:readback=z.read("readback.json")
        assert one["producerReadback"]==builder.sha(readback) and one["producerApproval"]==builder.sha(good["approval_raw"])
        assert one["inner"]==builder.sha(good["package"]) and one["sdkReceiptSha256"]==builder.sha(good["sdk_raw"])
    finally:
        m["read"]=original;builder.review=actual_review
    # Compare a changed shared SDK receipt after the reviewed producer case:
    # its archive/member digests still match the lock, but it is not the same
    # exact actual receipt the producer review consumed.
    changed_sdk=json.loads(good["sdk_raw"])
    changed_sdk.update(executedOriginal=False,actualRuntimeBound=False,fixtureChangedReceipt=True)
    sdk_spec=next(x for x in c[3]["hostOriginalSpecs"] if x["key"]=="sdk:15")
    changed_sdk["actual"]["selectedMemberCount"]=sdk_spec["selectedMemberCount"]
    changed_sdk["actual"]["selectedMemberRosterSha256"]=c[6]["15"]["member_roster_sha256"]
    changed_raw=t.raw(changed_sdk)
    original=m["read"];m["read"]=lambda path,limit:changed_raw
    inputs={"providers":{key:{"fixture":True}},"consumers":{},"sdkReceipts":{"15":"sdk"}}
    try:
        # The callback returns the already checked fixture producer tuple; it
        # deliberately cannot produce actual final evidence.
        r=m["final_review"](c,inputs,lambda c,k,v:one)
        assert r["providerInputs"][key]["reason"]=="CONNECTED_SHARED_SDK_RECEIPT_CHANGED_OR_INVALID"
        assert r["sdkReceipts"]["15"]["status"]=="EXACT_EXISTING_SDK_INTAKE_RECEIPT"
        assert r["actualFinalReviewableEdges"]==0
        denied.append("changed shared SDK receipt identity after producer review")
    finally:m["read"]=original
    # No fabricated full runtime success. A missing actual cron dependency must
    # stop a record producer before attempting to review any arbitrary files.
    child="pgfr_record|15"
    vals={k:"fixture" for k in ("package","producerFrame","producerApproval","producerRunRecord","producerReadbackZip","genuineApprovalSha256","receiptFiles")}
    inputs={"providers":{child:vals},"consumers":{},"sdkReceipts":{}}
    connected=m["connected_reviewer"](c,builder,bc,inputs)
    try:connected(c,child,vals)
    except m["Hold"] as exc:
        assert str(exc)=="MISSING_CONNECTED_PRODUCER_DEPENDENCY"
        denied.append("same-PG producer dependency missing")
    else:raise AssertionError("record producer admitted without cron")
    empty=m["final_review"](c,{"providers":{},"consumers":{},"sdkReceipts":{}})
    assert empty["actualFinalReviewableEdges"]==0 and len(empty["edges"])==28
    return {"actualReviewedGraphProviders":len(rows),"reviewedGraphProducerDependencies":4,
            "fixtureOldStaticProducerReviewable":True,"fixtureDenials":denied,"denials":len(denied),
            "fixtureConnectedPositiveTupleAndRawMemberMatch":True,"fixtureSharedProducerReviewCalls":len(calls),
            "actualFinalReviewableEdges":0,"formalBindingCount":0,"actualFinalEvidenceCreated":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--connected-script",type=pathlib.Path,required=True)
    p.add_argument("--reviewed-inputs",type=pathlib.Path,required=True)
    p.add_argument("--old-618-script",type=pathlib.Path,required=True)
    p.add_argument("--fixture-618-script",type=pathlib.Path,required=True)
    q=p.parse_args()
    m=runpy.run_path(str(q.connected_script))
    builder=m["corrected_producer_module"](m["read"](q.reviewed_inputs/m["CORRECTED_PRODUCER_NAME"],m["MAX_JSON"]))
    c=m["contract"](q.reviewed_inputs);bc=builder.load_contract(q.reviewed_inputs)
    old_raw=m["read"](q.old_618_script,m["MAX_JSON"]);test_raw=m["read"](q.fixture_618_script,m["MAX_JSON"])
    assert hashlib.sha1(b"blob "+str(len(old_raw)).encode()+b"\0"+old_raw).hexdigest()=="c1b3515585a087f5775abc49319f5fadd7885e6d"
    assert hashlib.sha1(b"blob "+str(len(test_raw)).encode()+b"\0"+test_raw).hexdigest()=="3ba0a39244065d01d62e0839442b6970abb93379"
    t=load_module("fixture618",test_raw);old=load_module("old618",old_raw)
    result=run_tests(m,c,builder,bc,old,t,old_raw)
    result["existing618FixtureSuite"]=t.tests(builder,bc)
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__":main()
