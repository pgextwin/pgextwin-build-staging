#!/usr/bin/env python3
"""Read-only historical integration and negative checks on explicitly supplied originals.
Does not create final fixtures or fetch anything.
"""
import argparse, copy, json, pathlib, runpy, sys

def run_tests(m,c,inputs):
    base=m["historical_review"](c,inputs)
    assert base["providerOriginalsVerified"]==12 and base["providerInstallMembersVerified"]==464
    assert base["consumerReceiptsReviewed"]==12 and base["centralHistoricalActualMemberJoins"]==12
    assert base["selectedSdkHistoricalRuntimeObserved"]==8 and base["ordinaryTimeseriesSdkRuntimeObserved"]==4
    assert len(base["edges"])==28 and base["actualFinalReviewableEdges"]==base["formalBindingCount"]==0
    negatives=[]
    def denied(name,fn):
        try: fn()
        except m["Hold"]: negatives.append(name);return
        raise AssertionError(name + " unexpectedly accepted")
    def check(name,cond):
        assert cond,name
        negatives.append(name)
    # These use genuine but incorrect retained files, not constructed false receipts.
    v=copy.deepcopy(inputs);v["providers"]["pg_cron|15"]=v["providers"]["pg_cron|16"]
    r=m["historical_review"](c,v)
    check("real cross-PG provider original rejected and both shared downstream edges unbound",
          r["providerInputs"]["pg_cron|15"]["status"]=="HOLD_RETAINED_PROVIDER" and
          r["centralHistoricalActualMemberJoins"]==10 and r["providerOriginalsVerified"]==11)
    v=copy.deepcopy(inputs);v["consumers"]["pgfr_analyze|15"]=v["consumers"]["pgfr_analyze|16"]
    r=m["historical_review"](c,v)
    check("real cross-PG consumer receipt rejected",r["consumerReceipts"]["pgfr_analyze|15"]["status"]=="HOLD_HISTORICAL_CONSUMER_RECEIPT" and
          r["centralHistoricalActualMemberJoins"]==10 and r["selectedSdkHistoricalRuntimeObserved"]==7)
    v=copy.deepcopy(inputs);del v["providers"]["pgfr_record|18"]
    r=m["historical_review"](c,v)
    check("missing actual provider cannot be replaced by its locked historical map",
          r["providerInputs"]["pgfr_record|18"]["status"]=="MISSING_RETAINED_PROVIDER" and r["centralHistoricalActualMemberJoins"]==11)
    v=copy.deepcopy(inputs);del v["consumers"]["pgfr_record|16"]
    r=m["historical_review"](c,v)
    check("missing consumer readback prevents member/SDK join",r["centralHistoricalActualMemberJoins"]==11 and
          r["selectedSdkHistoricalRuntimeObserved"]==7)
    v=copy.deepcopy(inputs);v["sdkArchives"]["15"]=v["providers"]["pg_cron|15"]
    r=m["historical_review"](c,v)
    check("genuine provider ZIP is not the SDK archive",r["sdkArchives"]["15"]["status"]=="HOLD_WHOLE_SDK_ARCHIVE" and r["actualSdkWholeArchivesVerified"]==0)
    v=copy.deepcopy(inputs);v["providers"]["pg_cron|19"]=v["providers"]["pg_cron|15"]
    denied("noncentral provider slot cannot extend 28-edge graph",lambda:m["historical_review"](c,v))
    denied("duplicate JSON input key",lambda:m["parse"](b'{"providers":{},"providers":{}}'))
    empty=m["final_review"](c,{"providers":{},"consumers":{},"sdkReceipts":{}})
    check("absent final inputs leave all 28 HOLD",len(empty["edges"])==28 and empty["actualFinalReviewableEdges"]==0 and
          all(x["status"]=="HOLD_ACTUAL_FINAL_EDGE" for x in empty["edges"]))
    v={"providers":{},"consumers":{},"sdkReceipts":{"15":inputs["providers"]["pg_cron|15"]}}
    r=m["final_review"](c,v)
    check("retained provider ZIP is not a genuine host intake receipt",r["sdkReceipts"]["15"]["status"]=="HOLD_SDK_RECEIPT" and r["actualFinalReviewableEdges"]==0)
    old=inputs["providers"]["pg_cron|15"]
    v={"providers":{"pg_cron|15":{"package":old,"producerReadback":old,"producerApproval":old,"producerReview":old,"genuineApprovalSha256":"0"*64}},
       "consumers":{},"sdkReceipts":{}}
    r=m["final_review"](c,v)
    check("retained provider archive cannot substitute for reviewed new producer evidence",
          r["providerInputs"]["pg_cron|15"]["status"]=="HOLD_ACTUAL_PROVIDER" and r["actualFinalReviewableEdges"]==0)
    return {"providerOriginalsVerified":base["providerOriginalsVerified"],
            "providerInstallMembersVerified":base["providerInstallMembersVerified"],"consumerReceiptsReviewed":base["consumerReceiptsReviewed"],
            "centralHistoricalActualMemberJoins":base["centralHistoricalActualMemberJoins"],
            "selectedSdkHistoricalRuntimeObserved":base["selectedSdkHistoricalRuntimeObserved"],
            "selectedSdkHistoricalWholeArchiveJoins":base["selectedSdkHistoricalWholeArchiveJoins"],
            "actualSdkWholeArchivesVerified":base["actualSdkWholeArchivesVerified"],
            "ordinaryTimeseriesSdkRuntimeObserved":base["ordinaryTimeseriesSdkRuntimeObserved"],
            "actualFinalReviewableEdges":0,"formalBindingCount":0,
            "negativeDenials":negatives,"negativeDenialsCount":len(negatives)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--script",type=pathlib.Path,required=True)
    p.add_argument("--reviewed-inputs",type=pathlib.Path,required=True)
    p.add_argument("--historical-files",type=pathlib.Path,required=True)
    q=p.parse_args()
    m=runpy.run_path(str(q.script))
    c=m["contract"](q.reviewed_inputs)
    inputs=m["parse"](m["read"](q.historical_files,m["MAX_JSON"]))
    # Same actual reviewed code and raw pins consumed in historical/final entry.
    raw={n:m["read"](q.reviewed_inputs/n,m["MAX_JSON"]) for n in m["PIN"]}
    changed=dict(raw);name="provider-sdk-lock.json";changed[name]+=b" "
    try:m["contract_bytes"](changed)
    except m["Hold"]:pin_denied=True
    else:raise AssertionError("mutated reviewed lock accepted")
    result=run_tests(m,c,inputs)
    result["mutatedReviewedLockDenied"]=pin_denied
    result["negativeDenialsCount"]+=1
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=="__main__":raise SystemExit(main())
