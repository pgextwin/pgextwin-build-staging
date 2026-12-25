"""Fixture-only cross-contract regressions. No generated approval is real.
All outputs remain memory only; no PostgreSQL, sockets, network, dispatch.
"""
import copy
import hashlib
import io
import json
import time
import zipfile

def retie(mod,t,case,role,new_receipt):
    """Change only the synthetic input and all its synthetic digest pointers."""
    f=json.loads(case["frame_raw"]);a=json.loads(case["approval_raw"])
    if role=="isolation":
        case["receipt_raws"][role]=new_receipt
        f["host"]["approved_isolation_preflight_sha256"]=mod.sha(new_receipt)
    elif role=="sdk":
        case["sdk_raw"]=new_receipt
        f["sdk"]["actual_intake_receipt_sha256"]=mod.sha(new_receipt)
    else:raise AssertionError(role)
    case["frame_raw"]=t.raw(f);fsha=mod.sha(case["frame_raw"])
    a["candidate_input_manifest_sha256"]=fsha
    case["approval_raw"]=t.raw(a);ash=mod.sha(case["approval_raw"])
    case["genuine_approval_sha"]=ash
    def change(d):
        s=d["stage"];p=s["preflight"]
        s["candidateInputManifestSha256"]=fsha
        if role=="isolation":s["isolationPreflightSha256"]=mod.sha(new_receipt)
        else:s["sdkIntakeReceiptSha256"]=mod.sha(new_receipt)
        p["approvalRecordSha256"]=ash
        p["sdkPreflight"]=f"v1:{f['scope']}:{f['workflow']['head']}:{a['recorded_epoch']}:{ash}:{f['sdk']['sha256']}"
    t.replace_readback(case,change)
    return case

def cross(old,new,t,p619,p609,contract,summary,details):
    now=int(time.time());row=next(r for r in contract[3]["actions"] if r["slot_key"]=="rum|16")
    testzip=t.archive([("lib/fixture.dll",b"fixture"),("share/extension/fixture.control",b"fixture")])
    base=t.make_case(old,contract,row,testzip,now)
    snapshot={"platform":"Windows","family":"IPv4","protocol":"TCP","dynamicIntervals":[[49152,65535]],
              "excludedIntervals":[],"localTcpPorts":[]}
    port_proofs=[
        ("619_static_summary",summary),("619_static_details",details),
        ("619_candidate_pass",t.raw(p619.evaluate_port(15432))),
        ("619_candidate_reject",t.raw(p619.evaluate_port(65535))),
        ("619_invalid_port",t.raw(p619.evaluate_port(1023))),
        ("609_candidate_only",t.raw(p609.select([15432],snapshot,[]))),
        ("609_no_candidate",t.raw(p609.select([49152],snapshot,[]))),
        ("609_invalid_observation",t.raw({"status":"HOLD_PGPORT_OBSERVATION_OR_CANDIDATE_INVALID",
                                         "candidate":None,"actualBindPerformed":False,"actualPostgresStarted":False,"formalBindingCount":0})),
    ]
    findings=[]
    for k,receipt in port_proofs:
        case=retie(old,t,copy.deepcopy(base),"isolation",receipt)
        ro=old.review(contract,**case)
        assert ro["status"]=="BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL"
        try:new.review(contract,**case)
        except new.Hold as e:assert str(e)=="STATIC_PGPORT_REPORT_IS_NOT_ACTUAL_ISOLATION_RECEIPT"
        else:raise AssertionError("static plan admitted: "+k)
        findings.append(k)
    # A legitimate existing *opaque* actual-isolation receipt need not use a
    # new schema or supply a port witness in build-only mode.
    assert new.review(contract,**base)["runtimeCertified"] is False
    nested=t.raw({"schema":"fixture.existing-isolation-receipt",
                  "staticPortScreen":p619.evaluate_port(15432),"fixtureOnly":True})
    assert new.review(contract,**retie(old,t,copy.deepcopy(base),"isolation",nested))["runtimeCertified"] is False
    typed=[]
    for value in (False,0.0):
        sdk=json.loads(base["sdk_raw"]);sdk["formalBindingCount"]=value
        case=retie(old,t,copy.deepcopy(base),"sdk",t.raw(sdk))
        assert old.review(contract,**case)["status"]=="BUILD_RECEIPT_AND_COMPARISON_REVIEWABLE_NOT_FORMAL"
        try:new.review(contract,**case)
        except new.Hold as e:assert str(e)=="ACTUAL_SDK_INTAKE_RECEIPT"
        else:raise AssertionError("wrong JSON numeric type accepted")
        typed.append(type(value).__name__)
    freshness=[]
    for age,expect in ((0,True),(899,True),(900,True),(901,False),(-60,True),(-61,False)):
        x=t.make_case(new,contract,row,testzip,now-age)
        x["record"]["runStartedEpoch"]=now
        t.replace_readback(x,lambda d:d["stage"]["preflight"].update(guardObservedEpoch=now))
        try:new.review(contract,**x);got=True
        except new.Hold:got=False
        assert got==expect,(age,got,expect)
        freshness.append({"age":age,"accepted":got})
    return {"oldStaticSubstitutionReviewable":len(findings),"newStaticSubstitutionRejected":len(findings),
            "staticCases":findings,"opaqueOrNestedPortReferenceAllowed":2,
            "oldSdkNonIntegerZeroAccepted":len(typed),"newSdkNonIntegerZeroRejected":len(typed),
            "freshnessBoundaryChecks":len(freshness),"freshness":freshness,"fixtureOnly":True,
            "actualOutput":0,"actualBind":0,"dispatches":0,"formalBindingCount":0}

def main():
    import argparse
    import pathlib
    import types
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--reviewed-inputs",required=True,type=pathlib.Path)
    a.add_argument("--comparison-inputs",required=True,type=pathlib.Path)
    q=a.parse_args()
    root=pathlib.Path(__file__).resolve().parents[2]
    def mod(name,raw):
        m=types.ModuleType(name);exec(compile(raw,name,"exec"),m.__dict__);return m
    current=mod("current_review",(root/"scripts"/"review-final-private-build-output.py").read_bytes())
    def fixed_public(path,expected):
        b=current.read(path,current.MAX_JSON)
        assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==expected,"wrong fixed comparison input"
        return b
    # Exact public donor code; give the unmodified #618 code a separate basename.
    old=mod("old618",fixed_public(q.comparison_inputs/"review-final-private-build-output-618.py","c1b3515585a087f5775abc49319f5fadd7885e6d"))
    t=mod("fixture618",fixed_public(root/"docs"/"private-single-slot-build-review-v1"/"test-offline.py","3ba0a39244065d01d62e0839442b6970abb93379"))
    p619=mod("port619",fixed_public(q.comparison_inputs/"validate-pgport-smoke-guard.py","179cd1dd050dbefe14711ee48953d7ca37254ad1"))
    p609=mod("port609",fixed_public(q.comparison_inputs/"check-pgport-policy.py","2272249f128ec74d360bd839117b07a5d6feda2f"))
    summary=fixed_public(q.comparison_inputs/"summary-619.json","17bf772fac5e79d1f4294be89356aae808bc0baf")
    details=fixed_public(q.comparison_inputs/"scan-results-619.json","6be3d8f656dabeb0bc38a8b5226826814e28274a")
    c=current.load_contract(q.reviewed_inputs)
    current.inventory(c[0],c[3],c[4],c[5],c[6])
    result=cross(old,current,t,p619,p609,c,summary,details)
    print(json.dumps(result,sort_keys=True))

if __name__=="__main__":main()
