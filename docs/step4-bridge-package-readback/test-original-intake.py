#!/usr/bin/env python3
"""Offline test of original bundle intake, synthetic bytes only."""
import base64, copy, importlib.util, io, json, pathlib, tempfile, zipfile
S = pathlib.Path(__file__).resolve().parents[2] / "scripts" / "materialize-bridge-final-review-inputs.py"
spec=importlib.util.spec_from_file_location("intake",S)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def packet(x):return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def zipbytes(d):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:
        for k,v in d.items():z.writestr(k,v)
    return b.getvalue()
def refuse(f):
    try:f()
    except (ValueError,KeyError,zipfile.BadZipFile):return
    raise AssertionError("unexpected acceptance")
def main():
    n=0
    # Shape/inventory over reviewed public #814 exact Git blob only.
    idx=m.load_index(S.parents[1]/"docs/step4-bridge-package-readback/receipts.json")
    assert sum(len(m.layout(idx,major)) for major in m.MAJORS)==24;n+=1
    assert len({k for major in m.MAJORS for k,_,_ in m.edges(major)})==28;n+=1
    for major in m.MAJORS:
        assert len(m.edges(major))==7 and len(m.layout(idx,major))==6;n+=1
    rb=packet({"test":"original-readback"})
    inner=zipbytes({"lib/fake-test.dll":b"TEST NOT REAL DLL"})
    outer=zipbytes({"readback.json":rb,"unsigned-inner.zip":inner})
    sdk=packet({"fixture":"sdk"});iso=packet({"fixture":"isolated"})
    source=packet({"fixture":"source"});notice=packet({"fixture":"notice"})
    wf=b"fixture workflow"
    head="b"*40
    frame=packet({"slot_key":"pg_cron|16","candidate_source_head":head,"effective_recipe_sha256":"a"*64,
        "sdk":{"actual_intake_receipt_sha256":m.sha(sdk)},
        "host":{"approved_isolation_preflight_sha256":m.sha(iso),"private_transport_receipt_sha256":None,
                "winflex_host_intake_receipt_sha256":None},
        "actual_source_archive_or_checkout_receipt_sha256":m.sha(source),"actual_toolchain_receipt_sha256":None,
        "workflow":{"reviewed_workflow_raw_sha256":m.sha(wf),"reviewed_workflow_git_blob":m.git_blob(wf)}})
    approval=packet({"fixture":True,"genuine":False})
    row=dict(kind="builds",slot="pg_cron|16",run="101",artifactId="201",outerBytes=len(outer),outerSha256=m.sha(outer),
             readbackSha256=m.sha(rb),head=head,approvalSha256=m.sha(approval),frameSha256=m.sha(frame),recipeSha256="a"*64,
             packageBytes=len(inner),packageSha256=m.sha(inner))
    roles={"private-frame.json":frame,"approval.json":approval,"receipts/sdk.json":sdk,"receipts/isolation.json":iso,
           "receipts/source.json":source,"receipts/notice.json":notice}
    inp={"expected_commit":head,"slot":"pg_cron|16","mode":"build_compare",
         "private_input_envelope":packet({k:base64.b64encode(v).decode() for k,v in roles.items()}).decode()}
    assert m.prove_outer(outer,row)=={"readback.json":rb,"unsigned-inner.zip":inner};n+=1
    assert m.find_original({"original/abc.zip":outer},row)==outer;n+=1
    assert m.find_original({"other.zip":outer+b"x"},row) is None;n+=1
    refuse(lambda:m.find_original({"one.zip":outer,"two.zip":outer},row));n+=1
    refuse(lambda:m.prove_outer(outer,dict(row,outerSha256="0"*64)));n+=1
    refuse(lambda:m.prove_outer(outer,dict(row,packageSha256="0"*64)));n+=1
    assert m.decode_dispatch(packet(inp),row)[0]==roles;n+=1
    assert m.decode_dispatch(packet({"inputs":inp}),row)[0]==roles;n+=1
    refuse(lambda:m.decode_dispatch(packet(dict(inp,expected_commit="0"*40)),row));n+=1
    refuse(lambda:m.decode_dispatch(packet(inp),dict(row,approvalSha256="0"*64)));n+=1
    refuse(lambda:m.decode_dispatch(packet(dict(inp,private_input_envelope="{}")),row));n+=1
    with tempfile.TemporaryDirectory() as t:
        p=pathlib.Path(t)
        (p/"workflow.yml").write_bytes(wf)
        checks=m.original_receipts(roles,m.json_object(frame),row,{"receiptSha256":m.sha(sdk)},p)
        assert checks["reviewed_workflow"]=="ORIGINAL_BOUND_FILE_MATCH";n+=1
        assert checks["toolchain"]=="SAME_RUN_NOT_A_SEPARATE_BOUND_RAW_RECEIPT";n+=1
        refuse(lambda:m.original_receipts(roles,m.json_object(frame),row,{"receiptSha256":"0"*64},p));n+=1
        (p/"workflow.yml").write_bytes(b"not original workflow")
        refuse(lambda:m.original_receipts(roles,m.json_object(frame),row,{"receiptSha256":m.sha(sdk)},p));n+=1
        # Actual stage path with original pin inventory and no real originals:
        # do not synthesize a producer, frame or approval into the review input.
        empty=zipbytes({"fixture.txt":b"unrelated"})
        result=m.stage(idx,16,empty,m.sha(empty),p,p/"owned-output")
        assert result["originalOutersMatched"]==result["originalDispatchesMatched"]==result["actualFinalReviewableEdges"]==0;n+=1
        full=m.json_object((p/"owned-output/intake-result.json").read_bytes())
        assert len(full["edges"])==7 and all(not x["actualFinalReviewable"] for x in full["edges"].values());n+=1
        assert m.json_object((p/"owned-output/bridge-review-inputs.json").read_bytes())=={"providers":{},"consumers":{},"sdkReceipts":{}};n+=1
        refuse(lambda:m.stage(idx,16,empty,"0"*64,p,p/"bad"));n+=1
        assert not (p/"bad").exists();n+=1
        # Full positive materialization for one synthetic producer while the
        # other real-index locators remain missing. No actual artifact is used.
        idx2=copy.deepcopy(idx)
        host=zipbytes({"sdk-16.json":sdk})
        idx2["host"].update(outerBytes=len(host),outerSha256=m.sha(host))
        idx2["host"]["receipts"]["16"]["receiptSha256"]=m.sha(sdk)
        x=idx2["builds"]["pg_cron|16"]
        x.update(manifestSha256=m.sha(frame),approvalRecordSha256=m.sha(approval),
                 effectiveRecipeSha256="a"*64,innerBytes=len(inner),innerSha256=m.sha(inner))
        x["locator"].update(head=head,run=101,artifactId=201,outerBytes=len(outer),
                            outerSha256=m.sha(outer),readbackSha256=m.sha(rb))
        sc=p/"101";sc.mkdir()
        (sc/"dispatch.json").write_bytes(packet(inp))
        (sc/"approval.sha256").write_text(m.sha(approval)+"\n")
        (sc/"workflow.yml").write_bytes(wf)
        obs={"schema":"pgextwin.private-single-slot-run-observation/v1","repository":"pgextwin/private-prep",
             "ref":"refs/heads/candidate/final-296-v1","head":head,"run":"101","artifactId":"201",
             "attempt":1,"status":"completed","conclusion":"success","artifactBytes":len(outer),
             "artifactSha256":m.sha(outer),"expectedReadbackSha256":m.sha(rb)}
        (sc/"observation.json").write_bytes(packet(obs))
        bundle=zipbytes({"arbitrary-original-name.zip":outer,"actual-host.zip":host})
        r=m.stage(idx2,16,bundle,m.sha(bundle),p,p/"positive")
        assert (r["originalOutersMatched"],r["originalDispatchesMatched"],r["independentApprovalRehashesMatched"])==(1,1,1);n+=1
        final=m.json_object((p/"positive/bridge-review-inputs.json").read_bytes())
        prov=final["providers"]["pg_cron|16"]
        assert pathlib.Path(prov["producerReadbackZip"]).read_bytes()==outer;n+=1
        assert pathlib.Path(prov["package"]).read_bytes()==inner;n+=1
        assert pathlib.Path(prov["producerFrame"]).read_bytes()==frame and pathlib.Path(prov["producerApproval"]).read_bytes()==approval;n+=1
        assert set(prov["receiptFiles"])=={"reviewed_workflow","source","isolation"};n+=1
        assert r["actualFinalReviewableEdges"]==r["formalBindingCount"]==r["dispatches"]==0;n+=1
        # A supplied incompatible independent rehash must not populate the
        # connected manifest even with exactly matching original raw bytes.
        (sc/"approval.sha256").write_text("0"*64+"\n")
        r=m.stage(idx2,16,bundle,m.sha(bundle),p,p/"mismatch")
        assert r["independentApprovalRehashesMatched"]==0 and not m.json_object((p/"mismatch/bridge-review-inputs.json").read_bytes())["providers"];n+=1
    print(f"{n}/{n} fixed inventory and local synthetic original-intake tests, no real bundle or approval; formal=0, dispatch=0")
if __name__=="__main__":main()
