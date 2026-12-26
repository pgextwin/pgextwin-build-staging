#!/usr/bin/env python3
"""Offline same-run output pair/component fixture; no Windows, GET or true approvals."""
import argparse, base64, copy, importlib.util, io, pathlib, tempfile, zipfile
from unittest.mock import patch

BASE=pathlib.Path(__file__).resolve().parent
def mod(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod("own_capture",BASE/"same-run-own-package-artifact.py")

def zipped(files):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:
        for n,raw in files.items():z.writestr(n,raw)
    return b.getvalue()
def hold(fn):
    try:fn()
    except (ValueError,KeyError,OSError,zipfile.BadZipFile):return
    raise AssertionError("unexpected success")

def fixture(slot):
    head="a"*40;scope="fixture-scope";mode="BRIDGE_WITNESS";run="101"
    sdk=m.packet({"fixture":"sdk"});iso=m.packet({"fixture":"pgport"})
    rp={}
    for name in m.retained_members(slot):
        if name.startswith("receipts/"):rp[name]=m.packet({"fixture":name})
    rp.update({"receipts/sdk.json":sdk,"receipts/isolation.json":iso})
    f={"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":slot,"candidate_source_head":head,"scope":scope,"mode":mode,"actual_final_package":None,
       "workflow":{"path":".github/workflows/single-slot-final.yml","repository":"pgextwin/private-prep","ref":"refs/heads/candidate/final-296-v1","head":head,"repository_id":1},
       "sdk":{"sha256":"b"*64,"entry_count":1,"actual_intake_receipt_sha256":m.sha(sdk)},
       "host":{"approved_isolation_preflight_sha256":m.sha(iso)},"effective_recipe_sha256":"c"*64}
    if slot.startswith("pgfr_analyze|"):
        f.update(actual_provider_descriptor_sha256=m.sha(rp["receipts/provider.json"]),
                 actual_record_output_descriptor_sha256=m.sha(rp["receipts/record-output.json"]))
    else:f["timeseries_provider_descriptor_sha256"]=[m.sha(rp["receipts/"+k+".json"]) for k in ("cron","partman")]
    fr=m.packet(f)
    a={"schema":"pgextwin.final-candidate-private-approval/v1","slot_key":slot,"scope":scope,"mode":mode,"workflow_head":head,"workflow_ref":f["workflow"]["ref"],"repository_id":1,
       "candidate_input_manifest_sha256":m.sha(fr),"approved":True,"attempt":1,"recorded_epoch":100,
       "private_diagnostic_output_only":True,"private_dispatch_inputs_only":True,"no_formal_actions":True,
       "no_other_external_get_or_public_output":True,m.FLAG:True}
    ar=m.packet(a);rp.update({"private-frame.json":fr,"approval.json":ar})
    dispatch=m.packet({"expected_commit":head,"slot":slot,"mode":"runtime_witness","sdk_preflight":"fixture-capsule",
            "private_input_envelope":m.packet({n:base64.b64encode(v).decode() for n,v in rp.items()}).decode()})
    inner=zipped({"share/extension/synthetic-fixture.sql":b"-- synthetic; no actual package"})
    member={"bytes":3,"sha256":"d"*64};installed={"share/extension/synthetic-fixture.sql":member}
    s={"candidateSourceHead":head,"candidateInputManifestSha256":m.sha(fr),"effectiveRecipeSha256":f["effective_recipe_sha256"],
       "preflight":{"approvalRecordSha256":m.sha(ar),"issuedEpoch":100,"guardObservedEpoch":101,"sdkPreflight":"fixture-capsule"},
       "sdkSha256":f["sdk"]["sha256"],"sdkEntryCount":1,"packageBytes":len(inner),"packageSha256":m.sha(inner),
       "actualOwnPackageDeleted":True,"installedMembers":installed}
    result={"status":m.PASS[slot.split("|")[0]],"runtimeExecuted":True,"normalServerStopOrNotStarted":True,"cleanupSafe":True,
            "installedBefore":installed,"installedAfter":installed}
    if slot.startswith("pgfr_analyze|"):
        s.update(localSdkDependency=installed,providerInputDescriptorSha256=f["actual_provider_descriptor_sha256"],
                 recordOutputDescriptorSha256=f["actual_record_output_descriptor_sha256"])
        result.update(sdkDependencyBefore=installed,sdkDependencyAfter=installed,moduleBefore={"pid":1,"processCreatedUtcTicks":1},
                      moduleAfter={"pid":1,"processCreatedUtcTicks":1},backendPid=1)
    else:
        s.update(derivedLibpqZipMember=member,providerDescriptorSha256=f["timeseries_provider_descriptor_sha256"])
        result["runnerResult"]={"executed":1,"passed":1,"exitStatus":0}
    d={"schema":"pgextwin.final-private-runtime-readback/v1","stage":s,"result":result,"slot":slot,"scope":scope,"mode":mode,"repo":"pgextwin/private-prep","ref":f["workflow"]["ref"],"commit":head,
       "run":run,"attempt":1,"formalBindingCount":0,**{k:True for k in ("workspaceRemoved","driverWorkspaceRemoved","taskRemoved","egressRulesRemoved","actualPriorOriginalsDeleted")}}
    return a,d,inner,dispatch,m.sha(ar)
def locator(d,outer,rb):
    return {"schema":"pgextwin.private-single-slot-run-observation/v1","status":"completed","conclusion":"success",
        "run":d["run"],"artifactId":"201","head":d["commit"],"repository":d["repo"],"repositoryId":1,
        "ref":d["ref"],"repositoryVisibility":"private","workflowPath":".github/workflows/single-slot-final.yml","event":"workflow_dispatch","attempt":1,"artifactBytes":len(outer),"artifactSha256":m.sha(outer),
        "expectedReadbackSha256":m.sha(rb),"runStartedEpoch":101}
def main():
    a=argparse.ArgumentParser();a.add_argument("--reviewer-662",type=pathlib.Path,required=True);x=a.parse_args()
    assert m.blob(x.reviewer_662.read_bytes())==m.REVIEWER_BLOB
    r=mod("reviewed_662",x.reviewer_662);n=0
    assert not m.requested({}) and not m.requested({m.FLAG:1}) and m.requested({m.FLAG:True});n+=1
    with tempfile.TemporaryDirectory() as td:
        for slot in sorted(m.SLOTS):
            a,d,inner,dispatch,ash=fixture(slot)
            out=pathlib.Path(td)/slot.replace("|","-");out.mkdir()
            m.emit_pair(out,inner,d,a)
            rb=(out/"readback.json").read_bytes()
            assert set(p.name for p in out.iterdir())=={m.MEMBER,"readback.json"}
            assert (out/m.MEMBER).read_bytes()==inner and m.parse(rb)["stage"]["actualOwnPackageWorkCopyDeleted"] is True
            assert m.parse(rb)["stage"]["actualOwnPackageDeleted"] is False;n+=1
            outer=zipped({"readback.json":rb,m.MEMBER:inner});l=locator(d,outer,rb)
            got,raw,readback,raws=m.review_component(r,slot,outer,l,dispatch,ash)
            assert raw==inner and readback==rb and got["strict662ComponentsMatched"] is True and got["actualFinalReviewableEdges"]==0;n+=1
            hold(lambda:m.review_component(r,slot,outer,l,dispatch,"0"*64));n+=1
            hold(lambda:m.review_component(r,slot,outer+b"x",l,dispatch,ash));n+=1
        a,d,inner,dispatch,ash=fixture("pgfr_analyze|16")
        out=pathlib.Path(td)/"unapproved";out.mkdir()
        hold(lambda:m.emit_pair(out,inner,d,dict(a,**{m.FLAG:False})))
        assert not any(out.iterdir());n+=1
        a,d,inner,dispatch,ash=fixture("pgfr_analyze|16")
        out=pathlib.Path(td)/"bad-cleanup";out.mkdir();d["workspaceRemoved"]=False
        hold(lambda:m.emit_pair(out,inner,d,a));assert not any(out.iterdir());n+=1
        a,d,inner,dispatch,ash=fixture("timeseries|16")
        out=pathlib.Path(td)/"interrupted-output";out.mkdir()
        original=m.save
        def fail_readback(p,b):
            if p.name=="readback.json":raise OSError("fixture")
            return original(p,b)
        with patch.object(m,"save",side_effect=fail_readback):hold(lambda:m.emit_pair(out,inner,d,a))
        assert out.is_dir() and not any(out.iterdir()) and not out.with_name(out.name+"-same-run-own-pair-pending").exists();n+=1
    print(f"{n}/{n} synthetic exact pair/approval/component checks, all 8 slot shapes; formal=0, dispatch=0; no real Run evidence")
if __name__=="__main__":main()
