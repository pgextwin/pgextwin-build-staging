#!/usr/bin/env python3
"""Prepare private bridge producer rollover, offline; no GET, dispatch or approvals."""
import argparse, ast, difflib, importlib.util, io, json, pathlib, re, sys, zipfile

MAJORS=(16,15,17,18)
BASE="scripts/final-private-prep/"
MAX=16*1024*1024
def need(ok, why):
    if not ok: raise ValueError(why)

def module(root, name):
    spec=importlib.util.spec_from_file_location(name,root/BASE/(name+".py"))
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj)
    return obj

def read(path, limit=MAX):
    with path.open("rb") as f: raw=f.read(limit+1)
    need(0<len(raw)<=limit,"BOUNDED_LOCAL_ORIGINAL")
    return raw

def original(root, b, q, slot, folder):
    """Preserve actual provenance: use the original dispatch envelope, never rebuild frame/ticket."""
    outer=read(folder/"outer.zip");loc=q.parse(read(folder/"locator.json",65536))
    need(loc["slot"]==slot and loc["repository"]=="pgextwin/private-prep"
         and loc["ref"]=="refs/heads/candidate/final-296-v1" and loc["attempt"]==1
         and loc["status"]=="completed" and loc["conclusion"]=="success"
         and loc["outerBytes"]==len(outer) and loc["outerSha256"]==b.sha(outer),
         "EXACT_LOCAL_PRODUCER_LOCATOR")
    doc=q.parse(read(folder/"dispatch.json",2*1024*1024));d=doc.get("inputs",doc)
    need(d["expected_commit"]==loc["head"] and d["slot"]==slot and d["mode"]=="build_compare",
         "ORIGINAL_BUILD_DISPATCH")
    f=q.read_files(d["private_input_envelope"],slot)
    ar=f["approval.json"];fr=f["private-frame.json"];frame=q.parse(fr);approval=q.parse(ar)
    true_sha=read(folder/"approval.sha256",256).decode("ascii").strip().split()[0]
    need(re.fullmatch("[0-9a-f]{64}",true_sha) and b.sha(ar)==true_sha,
         "MUSE_INDEPENDENT_ORIGINAL_APPROVAL_REHASH")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        members=z.infolist()
        need(len(members)==2 and {x.filename for x in members}=={"unsigned-inner.zip","readback.json"}
             and sum(x.file_size for x in members)<=MAX and z.testzip() is None,"EXACT_LOCAL_BUILD_PAIR")
        rb=z.read("readback.json")
    r=q.parse(rb);pre=r["stage"]["preflight"]
    need(b.sha(rb)==loc["readbackSha256"] and r["slot"]==slot and r["commit"]==loc["head"]
         and r["run"]==str(loc["run"]) and r["attempt"]==1
         and pre["approvalRecordSha256"]==true_sha and pre["issuedEpoch"]==approval["recorded_epoch"]
         and r["stage"]["candidateInputManifestSha256"]==b.sha(fr)==approval["candidate_input_manifest_sha256"],
         "ACTUAL_BUILD_READBACK_FRAME_APPROVAL")
    sdk=f["receipts/sdk.json"];isolation=f["receipts/isolation.json"];notice=f["receipts/notice.json"]
    q.prior_host_receipt(q.parse(sdk),"sdk:"+slot.split("|")[1]);q.observed_isolation(q.parse(isolation))
    need(b.sha(sdk)==frame["sdk"]["actual_intake_receipt_sha256"]
         and b.sha(isolation)==frame["host"]["approved_isolation_preflight_sha256"]
         and b.sha(notice)==frame["actual_notice_input_roster_sha256"],
         "ACTUAL_PRODUCER_ORIGINAL_RECEIPT_JOIN")
    # Existing #622/#662 replay fields. Probe old original without inventing absent values.
    guard=pre.get("guardObservedEpoch")
    capsule=pre.get("sdkPreflight")
    wire={"guardObservedEpochPresent":type(guard) is int and guard>0,
          "sdkPreflightMatchesOriginalDispatch":isinstance(capsule,str) and capsule==d["sdk_preflight"]}
    return {"outer":outer,"locator":loc,"frame":fr,"approval":ar,"true":true_sha,
            "wire":wire,"sdk":sdk,"isolation":isolation,"notice":notice,"run":loc["run"]}

def require_wire(o):
    need(all(o["wire"].values()),"PRODUCER_PREFLIGHT_WIRE_NEEDS_ACTUAL_NEW_BUILD")
def reference(root,b,o,major):
    return b.provider_reference(root,o["outer"],o["locator"],o["frame"],o["approval"],o["true"],f"pgfr_record|{major}")
def record_reference(root,b,o,provider,major):
    return b.record_output_reference(root,o["outer"],o["locator"],o["frame"],o["approval"],o["true"],provider,f"pgfr_record|{major}")
def time_reference(root,t,o,major,provider):
    return t.provider_reference(root,f"timeseries|{major}",provider,o["outer"],o["locator"],o["frame"],o["approval"],o["true"])
def provider_pair(o):
    return (o["locator"]["run"],o["locator"]["artifactId"])

def literal_delta(src,var,key,new):
    """Edit exactly one reviewed Python dict value, never a condition or GET path."""
    tree=ast.parse(src)
    values=[v.value for v in tree.body if isinstance(v,ast.Assign)
            and len(v.targets)==1 and isinstance(v.targets[0],ast.Name)
            and v.targets[0].id==var and isinstance(v.value,ast.Dict)]
    need(len(values)==1,"PIN_DICTIONARY_PREIMAGE")
    matches=[v for k,v in zip(values[0].keys,values[0].values)
             if isinstance(k,ast.Constant) and k.value==key]
    need(len(matches)==1,"PIN_ROW_PREIMAGE")
    row=matches[0];old=ast.literal_eval(row)
    def is_pair(x):
        return type(x) is tuple and len(x)==2 and all(type(v) is tuple and len(v)==2 and all(type(n) is int and n>0 for n in v) for v in x)
    need(is_pair(old) and is_pair(new),"EXACT_RUN_ARTIFACT_PAIR")
    need(row.lineno==row.end_lineno,"ONE_LITERAL_PAIR_ROW")
    lines=src.splitlines(keepends=True);line=lines[row.lineno-1]
    lines[row.lineno-1]=line[:row.col_offset]+repr(new)+line[row.end_col_offset:]
    changed="".join(lines);ast.parse(changed)
    return changed,old

def pin_patch(root,major,kind,new):
    if kind=="record":
        file,var,key=(("analyze-runtime.py","PAIRS","pgfr_analyze|16") if major==16 else
                      ("record16-runtime.py","NEW_BUILD_PAIRS",f"pgfr_record|{major}"))
    else:file,var,key="timeseries-inputs.py","PAIRS",major
    path=BASE+file;before=read(root/path).decode("utf-8")
    after,old=literal_delta(before,var,key,new)
    patch="".join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),
                                      fromfile="a/"+path,tofile="b/"+path))
    return patch,old,path

def canonical(b,obj):return b.canon(obj)+b"\n"
def originals_for(prefix,o):
    return {prefix+"-frame.json":o["frame"],prefix+"-approval.json":o["approval"]}
def evidence(root,major,kind,cron,record=None,partman=None):
    """Return private files only; validate against existing descriptor builders."""
    b=module(root,"bridge-first-inputs");q=module(root,"seq1-same-run-intake")
    cs=f"pg_cron|{major}";rs=f"pgfr_record|{major}";ps=f"pg_partman|{major}"
    co=original(root,b,q,cs,cron);require_wire(co)
    cdesc=reference(root,b,co,major)
    files={"provider.json":canonical(b,cdesc),**originals_for("producer",co),
           "sdk.json":co["sdk"],"isolation.json":co["isolation"]}
    rows={cs:co["wire"]};patch="";old=None;path=None;new=None
    if kind=="record":
        ro=original(root,b,q,rs,record);require_wire(ro)
        rdesc=record_reference(root,b,ro,cdesc,major)
        files.update({"record-output.json":canonical(b,rdesc),
                      **originals_for("record",ro),"notice.json":ro["notice"]})
        rows[rs]=ro["wire"];new=(provider_pair(co),provider_pair(ro))
        patch,old,path=pin_patch(root,major,kind,new)
    elif kind=="timeseries":
        po=original(root,b,q,ps,partman);require_wire(po)
        t=module(root,"timeseries-inputs")
        new=(provider_pair(co),provider_pair(po));patch,old,path=pin_patch(root,major,kind,new)
        need(t.PAIRS[major]==old,"CURRENT_TIMESERIES_FIXED_PAIR")
        # This is ONLY an offline descriptor-building input.  The checked-in/runtime
        # code remains unchanged; the proposed literal patch must be applied and
        # reviewed in the private tree.  Existing provider_reference does full ZIP,
        # source, manifest, true ticket, member, cleanup and locator verification.
        t.PAIRS={**t.PAIRS,major:new}
        cd=time_reference(root,t,co,major,cs);pd=time_reference(root,t,po,major,ps)
        files={"cron.json":canonical(b,cd),**originals_for("cron",co),
               "partman.json":canonical(b,pd),**originals_for("partman",po),
               "sdk.json":co["sdk"],"isolation.json":co["isolation"]}
        rows[ps]=po["wire"]
    if patch:files["fixed-pair.patch"]=patch.encode("utf-8")
    files["local-input-status.json"]=canonical(b,{"major":major,"operation":kind,
      "producerPreflight":rows,"fixedPairPath":path,"oldPair":old,"proposedPair":new,
      "literalPatchRequired":bool(patch),"approvalCreated":False,"dispatchReady":False,
      "actualFinalBridgeBindings":0,"formalBindingCount":0})
    return files

def write_private(out,files):
    out.mkdir(mode=0o700,parents=False,exist_ok=False)
    for name,data in files.items():
        p=out/name
        with p.open("xb") as f:f.write(data)
        p.chmod(0o600)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate",type=pathlib.Path,required=True)
    ap.add_argument("--expected-commit",required=True)
    ap.add_argument("--major",type=int,choices=MAJORS,required=True)
    sub=ap.add_subparsers(dest="kind",required=True)
    p=sub.add_parser("probe");p.add_argument("--producer",choices=("pg_cron","pgfr_record","pg_partman"),required=True);p.add_argument("--original",type=pathlib.Path,required=True)
    for k in ("cron","record","timeseries"):
        p=sub.add_parser(k);p.add_argument("--cron",type=pathlib.Path,required=True);p.add_argument("--out",type=pathlib.Path,required=True)
        if k=="record":p.add_argument("--record",type=pathlib.Path,required=True)
        if k=="timeseries":p.add_argument("--partman",type=pathlib.Path,required=True)
    a=ap.parse_args()
    prep=module(a.candidate,"prepare-seq1-dispatch");prep.current_head(a.expected_commit)
    if a.kind=="probe":
        b=module(a.candidate,"bridge-first-inputs");q=module(a.candidate,"seq1-same-run-intake")
        o=original(a.candidate,b,q,f"{a.producer}|{a.major}",a.original)
        print(json.dumps({"run":o["run"],**o["wire"],"formalBindingCount":0}));return 0
    files=evidence(a.candidate,a.major,a.kind,a.cron,getattr(a,"record",None),getattr(a,"partman",None))
    need(not a.out.resolve().is_relative_to(a.candidate.resolve()),"OUTPUT_PRIVATE_OUTSIDE_CANDIDATE_CHECKOUT")
    write_private(a.out,files)
    print(json.dumps({"major":a.major,"operation":a.kind,"privateFilesPrepared":len(files),
      "producerEvidenceOnly":True,"approvalCreated":False,"dispatchReady":False,"formalBindingCount":0}))
    return 0

if __name__=="__main__":sys.exit(main())
