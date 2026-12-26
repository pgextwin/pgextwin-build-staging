#!/usr/bin/env python3
"""Private local transport assembler for the fourteen existing #834 witness routes.

Consume original saved dispatch JSON and producer artifact bytes. Delegate all
package/receipt/approval validation to the existing #820/#826 helpers. Never
create a genuine approval, fetch any artifact/source/SDK, upload or dispatch.
"""
import argparse, importlib.util, io, json, pathlib, re, sys, types, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def mod(name):
    p=BASE/(name+".py");s=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=mod("seq1-same-run-intake")
need=q.need
ROARING=mod("roaring-runtime-inputs")
PACKAGE=mod("plpgsql-http-runtime-inputs")
SLOTS=ROARING.SLOTS+PACKAGE.SLOTS
LIMIT=16*1024*1024

def select(slot):
    need(slot in SLOTS,"EXACT_EXISTING_FOURTEEN_WITNESS_SLOTS")
    return (ROARING,"roaring-runtime") if slot in ROARING.SLOTS else (PACKAGE,"plpgsql-http-runtime")

def contract(slot):
    t,name=select(slot);c=t.contract(ROOT,slot);run,artifact=c["ids"]
    return t,name,c,run,artifact,(t.BUILD_HEAD if t is ROARING else c["producerHead"])

def inventory_row(slot):
    t,name,c,run,artifact,head=contract(slot)
    result={"slot":slot,"runtimeHelper":name+".py","producerRepository":t.REPO,
            "producerRef":t.REF,"producerHead":head,"producerRun":run,"producerArtifactId":artifact,
            "producerArtifactName":f"single-slot-final-{run}-a1","producerAttempt":1,
            "sourceCommit":c["sourceCommit"],"buildScope":c["buildScope"],"runtimeScope":c["scope"],
            "sameMajorSdk":{"url":c["sdk"]["url"],"sha256":c["sdk"]["sha256"],
                            "bytes":c["sdk"]["bytes"],"entryCount":c["sdk"]["entryCount"]},
            "requiredLocalBundle":["producer-outer.zip","producer-dispatch.json","producer-approval.sha256"],
            "locatorChoice":[["locator.json"],["producer-run.json","producer-artifact.json"]],
            "commonReceiptFiles":[f"sdk-{c['major']}.json","pgport-readback.json"],
            "freshPerSlotInputFiles":["fresh-live.json","new-genuine-runtime-approval.json"],
            "artifactGrantKey":"roaring_artifact_grant" if t is ROARING else "package_artifact_grant",
            "approvalFlag":"allow_pinned_roaring_artifact_get" if t is ROARING else "allow_pinned_package_artifact_get",
            "sourceGet":False,"actualOuterBytes":None,"actualOuterSha256":None,
            "actualRuntimeCertified":False,"formalBindingCount":0}
    if t is PACKAGE:
        result["reviewedInner"]={"bytes":c["packageBytes"],"sha256":c["packageSha256"]}
        result["reviewedReadback"]={"bytes":c["readbackBytes"],"sha256":c["readbackSha256"]}
    return result

def local(path,limit=LIMIT):
    p=pathlib.Path(path);need(p.is_file() and not p.is_symlink() and not getattr(p.lstat(),"st_file_attributes",0)&0x400
                 and 0<p.stat().st_size<=limit,"LOCAL_ORIGINAL_FILE_REQUIRED")
    return p.read_bytes()
def packet(obj):return q.canonical(obj)+b"\n"
def put(path,raw):
    with path.open("xb") as f:f.write(raw)

def original_dispatch(bundle,slot,head):
    # Raw original producer event input bytes (not a newly reconstructed ticket).
    dispatch=q.parse(local(bundle/"producer-dispatch.json",65535))
    need(dispatch["slot"]==slot and dispatch["expected_commit"]==head
         and dispatch["mode"]=="build_compare","EXACT_ORIGINAL_BUILD_DISPATCH_SLOT_HEAD_MODE")
    files=q.read_files(dispatch["private_input_envelope"],slot)
    fr=files["private-frame.json"];ar=files["approval.json"];notice=files["receipts/notice.json"]
    # Independently recorded hash of the original genuinely issued approval.
    # Never derive a supposed true original from any new fixture/template.
    true_hash=local(bundle/"producer-approval.sha256",512).decode("ascii").strip()
    match=re.fullmatch(r"([a-f0-9]{64})(?:[ \t]+\*?[^\r\n]+)?",true_hash)
    need(match is not None and match.group(1)==q.sha(ar),"INDEPENDENT_ORIGINAL_APPROVAL_REHASH_REQUIRED")
    return fr,ar,notice,match.group(1)

def measured_locator(bundle,slot,t,run,artifact,head,outer):
    # Reuse Muse's actual separately measured locator if it already exists.
    # Otherwise transform the original REST run/artifact metadata into the
    # existing helper's locator; bytes/SHA are measured from the unchanged ZIP.
    lp=bundle/"locator.json"
    if lp.is_file():
        return q.parse(local(lp,65535))
    rr=q.parse(local(bundle/"producer-run.json",65535))
    aa=q.parse(local(bundle/"producer-artifact.json",65535))
    need(rr["id"]==run and rr["head_sha"]==head and rr["head_branch"]=="candidate/final-296-v1"
         and rr["run_attempt"]==1 and rr["status"]=="completed" and rr["conclusion"]=="success"
         and rr["repository"]["full_name"]==t.REPO
         and aa["id"]==artifact and aa["name"]==f"single-slot-final-{run}-a1"
         and aa["workflow_run"]["id"]==run and aa["workflow_run"]["head_sha"]==head,
         "EXACT_SAVED_BUILD_RUN_ARTIFACT_METADATA")
    digest=aa.get("digest")
    if digest is not None:need(digest=="sha256:"+q.sha(outer),"SAVED_ARTIFACT_DIGEST_MISMATCH")
    need(aa["size_in_bytes"]==len(outer),"SAVED_ARTIFACT_BYTE_COUNT_MISMATCH")
    # The unchanged producer helper independently checks both members, CRC,
    # identity, install roster and readback before creating a descriptor.
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        rb=z.getinfo("readback.json")
        need(0<rb.file_size<=LIMIT,"BOUNDED_PRODUCER_READBACK")
        rb_sha=q.sha(z.read(rb))
    return {"repository":t.REPO,"ref":t.REF,"slot":slot,"head":head,"run":run,
            "artifactId":artifact,"attempt":1,"status":"completed","conclusion":"success",
            "outerBytes":len(outer),"outerSha256":q.sha(outer),"readbackSha256":rb_sha}

def prepare(a):
    t,name,c,run,artifact,head=contract(a.slot);bundle=pathlib.Path(a.bundle)
    fr,ar,notice,true_hash=original_dispatch(bundle,a.slot,head)
    outer=local(bundle/"producer-outer.zip")
    locator=measured_locator(bundle,a.slot,t,run,artifact,head,outer)
    # Actual existing verifier: no second acceptor and no synthetic replacement.
    desc=t.output_reference(ROOT,a.slot,outer,locator,fr,ar,true_hash)
    runtime=mod(name)
    out=pathlib.Path(a.out);out.mkdir(exist_ok=False)
    producer=out/"producer";producer.mkdir()
    paths={"producer_frame":producer/"producer-frame.json",
           "producer_approval":producer/"producer-approval.json",
           "notice":producer/"producer-notice.json",
           "producer_output":producer/"producer-output.json"}
    for k,v in (("producer_frame",fr),("producer_approval",ar),("notice",notice),("producer_output",t.packet(desc))):
        put(paths[k],v)
    put(producer/"locator.json",packet(locator))
    # Existing frame checks fresh candidate HEAD and actual SDK/PGPORT receipts.
    frame_path=out/"frame"
    runtime.frame(types.SimpleNamespace(slot=a.slot,expected_commit=a.expected_commit,
                  live_preflight=a.live_preflight,out=frame_path,sdk=a.sdk,isolation=a.isolation,**paths))
    mf_raw=local(frame_path/"private-frame.json",65535);mf=q.parse(mf_raw)
    grant=t.grant(desc)
    flag="allow_pinned_roaring_artifact_get" if t is ROARING else "allow_pinned_package_artifact_get"
    key="roaring_artifact_grant" if t is ROARING else "package_artifact_grant"
    # Binding worksheet ONLY. It intentionally has no 'approved' or
    # 'recorded_epoch'; it is not a genuine approval or dispatch envelope.
    request={"schema":"pgextwin.private-runtime14-approval-request/v1",
             "status":"NEEDS_SEPARATELY_ISSUED_GENUINE_APPROVAL",
             "approval_must_be_issued_separately":True,"formalBindingCount":0,
             "binding_values":{
                 "schema":"pgextwin.final-candidate-private-approval/v1",
                 "slot_key":a.slot,"scope":c["scope"],"mode":"BOUNDED_RUNTIME_WITNESS",
                 "workflow_head":mf["workflow"]["head"],"workflow_ref":t.REF,
                 "repository_id":mf["workflow"]["repository_id"],
                 "candidate_input_manifest_sha256":q.sha(mf_raw),"attempt":1,
                 "source_intake_mode":c["intake"],"allow_pinned_source_get":False,
                 "source_git_url":None,"source_commit":None,
                 "allow_pinned_winflex_get":False,"winflex_url":None,
                 "allow_pinned_curl_get":False,"allow_pinned_get":True,
                 "sdk_url":c["sdk"]["url"],"sdk_sha256":c["sdk"]["sha256"],
                 flag:True,key:grant,"private_dispatch_inputs_only":True,
                 "private_diagnostic_output_only":True,"no_other_external_get_or_public_output":True,
                 "no_formal_actions":True},
             "required_fresh_fields":["approved","recorded_epoch"]}
    put(out/"approval-request.json",packet(request))
    print(json.dumps({"slot":a.slot,"producerRun":run,"producerArtifactId":artifact,
                      "privateFrameSha256":q.sha(mf_raw),"status":"NEEDS_GENUINE_APPROVAL",
                      "formalBindingCount":0,"dispatchPerformed":False}))

def pack(a):
    t,name=select(a.slot);runtime=mod(name)
    mf=q.parse(local(pathlib.Path(a.prepared)/"frame"/"private-frame.json",65535))
    need(mf["slot_key"]==a.slot,"EXACT_PREPARED_RUNTIME_SLOT")
    # The existing pack checks all receipt/descriptor/true approval bindings.
    # It is given a separately supplied genuine file, never our worksheet.
    runtime.pack(types.SimpleNamespace(expected_commit=a.expected_commit,
                 inputs=pathlib.Path(a.prepared)/"frame",approval=a.approval,output=a.output))

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="op",required=True)
    x=sub.add_parser("inventory");x.add_argument("--slot",choices=SLOTS)
    f=sub.add_parser("prepare");f.add_argument("--slot",choices=SLOTS,required=True)
    f.add_argument("--expected-commit",required=True)
    for n in ("bundle","out","sdk","isolation","live-preflight"):f.add_argument("--"+n,type=pathlib.Path,required=True)
    k=sub.add_parser("pack");k.add_argument("--slot",choices=SLOTS,required=True);k.add_argument("--expected-commit",required=True)
    for n in ("prepared","approval","output"):k.add_argument("--"+n,type=pathlib.Path,required=True)
    a=p.parse_args()
    if a.op=="inventory":print(json.dumps([inventory_row(s) for s in ((a.slot,) if a.slot else SLOTS)],indent=2));return
    {"prepare":prepare,"pack":pack}[a.op](a)
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile) as exc:
        code=str(exc)
        print(json.dumps({"status":"HOLD_RUNTIME14_BUNDLE_NOT_READY",
                          "reason":code if re.fullmatch("[A-Z0-9_]{1,120}",code) else type(exc).__name__,
                          "formalBindingCount":0,"dispatchPerformed":False}))
        sys.exit(2)
