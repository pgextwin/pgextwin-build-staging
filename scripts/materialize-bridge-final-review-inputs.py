#!/usr/bin/env python3
"""Private, read-only intake of original step-4 bridge bundles; no dispatch.

Use the original #814 receipt index as locator only. Do not alter any existing
reviewer or evidence. In particular two-member producer artifacts cannot be
repacked into the historical sole-readback format expected by #622/#662.
"""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

PIN = "c6197ba426a6a426517a62207f0e23982f45d3b5"  # #814 receipts.json Git blob
MAJORS = (16, 15, 17, 18)
BUILDS = ("pg_cron", "pg_partman", "pgfr_record")
RUNTIMES = ("pgfr_record", "pgfr_analyze", "timeseries")
MAX_BUNDLE = 64 * 1024 * 1024
MAX_JSON = 2 * 1024 * 1024
MAX_PACKAGE = 64 * 1024 * 1024

class Hold(ValueError):
    pass

def need(condition, reason):
    if not condition:
        raise Hold(reason)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git_blob(raw):
    return hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest()

def read(path, bound):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ORIGINAL_REGULAR_FILE_REQUIRED")
    with path.open("rb") as f:
        raw = f.read(bound + 1)
    need(0 < len(raw) <= bound, "ORIGINAL_FILE_SIZE_LIMIT")
    return raw

def json_object(raw):
    def unique(items):
        result = {}
        for k, v in items:
            need(k not in result, "DUPLICATE_JSON_KEY")
            result[k] = v
        return result
    d = json.loads(raw, object_pairs_hook=unique)
    need(type(d) is dict, "JSON_OBJECT_REQUIRED")
    return d

def matching(raw, expected_sha, expected_size=None):
    need(isinstance(expected_sha, str) and re.fullmatch("[0-9a-f]{64}", expected_sha)
         and sha(raw) == expected_sha and (expected_size is None or len(raw) == expected_size),
         "ORIGINAL_BYTES_SHA_MISMATCH")

def save(path, raw):
    # Only our own fixed filenames, never an archive-controlled output path.
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("xb") as f:
        f.write(raw)
    return str(path.resolve())

def save_json(path, obj):
    return save(path, (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode())

def archive(raw, limit):
    """Return named regular members as bytes, never extract arbitrary paths."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = z.infolist()
        need(0 < len(entries) <= 128 and sum(e.file_size for e in entries) <= limit,
             "ARCHIVE_MEMBER_LIMIT")
        names = [e.filename for e in entries]
        need(len(set(names)) == len(names) and z.testzip() is None,
             "ARCHIVE_CRC_OR_DUPLICATE")
        return {e.filename: z.read(e) for e in entries if not e.is_dir()}

def load_index(path):
    raw = read(path, MAX_JSON)
    need(git_blob(raw) == PIN, "REVIEWED_814_RECEIPTS_BLOB")
    data = json_object(raw)
    need(data["formalBindingCount"] == 0 and len(data["builds"]) == 12
         and len(data["runtime"]) == 12, "REVIEWED_814_INDEX")
    return data

def layout(index, major):
    p = str(major)
    data = []
    for kind, exts in (("builds", BUILDS), ("runtime", RUNTIMES)):
        for ext in exts:
            slot = ext + "|" + p
            d = index[kind][slot]
            loc = d["locator"] if kind == "builds" else d["identity"]
            data.append({"kind":kind, "slot":slot, "run":str(loc["run"]),
                         "artifactId":str(loc["artifactId"]),
                         "outerBytes":loc["outerBytes"] if kind == "builds" else loc["artifactBytes"],
                         "outerSha256":loc["outerSha256"] if kind == "builds" else loc["artifactSha256"],
                         "readbackSha256":loc["readbackSha256"] if kind == "builds" else loc["expectedReadbackSha256"],
                         "head":loc["head"], "approvalSha256":d["approvalRecordSha256"],
                         "frameSha256":d["manifestSha256"], "recipeSha256":d["effectiveRecipeSha256"],
                         "packageSha256":d["innerSha256"] if kind == "builds" else d["ownSha256"],
                         "packageBytes":d["innerBytes"] if kind == "builds" else d["ownBytes"]})
    return data

def edges(major):
    p = "|" + str(major)
    return [(c+p+"<-provider:"+d+p, c+p, d+p) for c,d in
            (("pgfr_record","pg_cron"),("pgfr_analyze","pg_cron"),
             ("pgfr_analyze","pgfr_record"),("timeseries","pg_cron"),
             ("timeseries","pg_partman"))] + [
            (c+p+"<-sdk:"+str(major),c+p,None) for c in ("pgfr_record","pgfr_analyze")]

def role_files(kind, slot):
    names={"sdk","isolation","source","notice"}
    if kind == "builds":
        if slot.startswith("pgfr_record|"):
            names |= {"provider","producer-frame","producer-approval"}
    elif slot.startswith("timeseries|"):
        names |= {"cron","cron-frame","cron-approval","partman","partman-frame","partman-approval"}
    else:
        names |= {"provider","producer-frame","producer-approval","record-output","record-frame","record-approval"}
    return {"private-frame.json","approval.json"} | {"receipts/"+name+".json" for name in names}

def decode_dispatch(raw, spec):
    doc = json_object(raw)
    inp = doc.get("inputs",doc)
    need(type(inp) is dict and inp.get("expected_commit")==spec["head"] and inp.get("slot")==spec["slot"]
         and inp.get("mode")==("build_compare" if spec["kind"]=="builds" else "runtime_witness"),
         "ORIGINAL_DISPATCH_RUN_SLOT_HEAD_MODE")
    payload = inp["private_input_envelope"]
    need(type(payload) is str and payload.isascii() and len(payload)<=MAX_JSON,
         "PRIVATE_ENVELOPE_ENCODING")
    env = json_object(payload)
    expected = role_files(spec["kind"],spec["slot"])
    # These are the existing per-Run exact names; an optional separately
    # retained historical receipt can be supplied below, not fabricated here.
    need(set(env)==expected, "EXACT_ORIGINAL_DISPATCH_RECEIPT_NAMES")
    result={}
    for name,b64 in env.items():
        need(type(b64) is str and b64.isascii(),"PRIVATE_RECEIPT_ENCODING")
        val=base64.b64decode(b64,validate=True)
        need(0<len(val)<=MAX_JSON and base64.b64encode(val).decode()==b64,"PRIVATE_RECEIPT_BYTES")
        json_object(val)
        result[name]=val
    matching(result["private-frame.json"],spec["frameSha256"])
    matching(result["approval.json"],spec["approvalSha256"])
    fr=json_object(result["private-frame.json"])
    need(fr["slot_key"]==spec["slot"] and fr["candidate_source_head"]==spec["head"]
         and fr["effective_recipe_sha256"]==spec["recipeSha256"],"ORIGINAL_FRAME_RECIPE_POINTERS")
    return result,fr

def hold_reason(exc):
    # Do not print private paths, arbitrary values or exception text.
    return str(exc) if type(exc) is Hold else type(exc).__name__

def optional(path, bound):
    return read(path,bound) if Path(path).exists() else None

def find_original(blobs, spec):
    same=[b for b in blobs.values() if len(b)==spec["outerBytes"] and sha(b)==spec["outerSha256"]]
    need(len(same)<=1,"DUPLICATE_ORIGINAL_OUTER")
    return same[0] if same else None

def prove_outer(raw,spec):
    matching(raw,spec["outerSha256"],spec["outerBytes"])
    parts=archive(raw,MAX_PACKAGE+MAX_JSON)
    want={"readback.json","unsigned-inner.zip"} if spec["kind"]=="builds" else {"readback.json"}
    need(set(parts)==want,"EXACT_ORIGINAL_ACTIONS_ARTIFACT_MEMBERS")
    matching(parts["readback.json"],spec["readbackSha256"])
    json_object(parts["readback.json"])
    if spec["kind"]=="builds":
        matching(parts["unsigned-inner.zip"],spec["packageSha256"],spec["packageBytes"])
    return parts

def original_receipts(raws,fr,spec,sdk_pin,sidecars):
    matching(raws["receipts/sdk.json"],sdk_pin["receiptSha256"])
    need(fr["sdk"]["actual_intake_receipt_sha256"]==sdk_pin["receiptSha256"],
         "ORIGINAL_COMMON_SDK_FRAME_POINTER")
    matching(raws["receipts/isolation.json"],fr["host"]["approved_isolation_preflight_sha256"])
    checks={}
    pointers={"reviewed_workflow":fr["workflow"]["reviewed_workflow_raw_sha256"],
              "source":fr.get("actual_source_archive_or_checkout_receipt_sha256"),
              "toolchain":fr.get("actual_toolchain_receipt_sha256"),
              "transport":fr["host"].get("private_transport_receipt_sha256"),
              "isolation":fr["host"]["approved_isolation_preflight_sha256"],
              "winflex":fr["host"].get("winflex_host_intake_receipt_sha256")}
    for key,pin in pointers.items():
        if pin is None:
            checks[key]="SAME_RUN_NOT_A_SEPARATE_BOUND_RAW_RECEIPT"
            continue
        if key=="reviewed_workflow":
            data=optional(sidecars/"workflow.yml",MAX_JSON)
        else:
            data=raws.get("receipts/"+key+".json")
            if data is None:
                data=optional(sidecars/(key+".json"),MAX_JSON)
        if data is None:
            checks[key]="MISSING_ORIGINAL_BOUND_FILE"
            continue
        matching(data,pin)
        if key=="reviewed_workflow":
            need(git_blob(data)==fr["workflow"]["reviewed_workflow_git_blob"],
                 "ORIGINAL_WORKFLOW_BLOB")
        checks[key]="ORIGINAL_BOUND_FILE_MATCH"
    return checks

def descriptor_pointers(raws, index, spec):
    slot=spec["slot"]
    if spec["kind"]=="builds":
        d=index["builds"][slot]
        pins={"provider":d["cronDescriptorSha256"]} if slot.startswith("pgfr_record|") else {}
    else:
        d=index["runtime"][slot]
        if slot.startswith("timeseries|"):
            p=slot.rsplit("|",1)[1]
            pins={"cron":d["providerDescriptors"]["pg_cron|"+p],
                  "partman":d["providerDescriptors"]["pg_partman|"+p]}
        else:
            pins={"provider":d["cronDescriptorSha256"],"record-output":d["recordDescriptorSha256"]}
    for key,pin in pins.items():
        matching(raws["receipts/"+key+".json"],pin)
    # The originals copied into each subsequent envelope must match the same
    # #814 producer frame/ticket raw bytes, not merely its descriptor digest.
    p=slot.rsplit("|",1)[1]
    if slot.startswith("timeseries|"):
        pairs=(("cron","pg_cron"),("partman","pg_partman"))
    elif spec["kind"]=="runtime":
        pairs=(("producer","pg_cron"),("record","pgfr_record"))
    elif slot.startswith("pgfr_record|"):
        pairs=(("producer","pg_cron"),)
    else:
        pairs=()
    for prefix,ext in pairs:
        producer=index["builds"][ext+"|"+p]
        matching(raws["receipts/"+prefix+"-frame.json"],producer["manifestSha256"])
        matching(raws["receipts/"+prefix+"-approval.json"],producer["approvalRecordSha256"])
    return sorted(pins)

def producer_observation(raw,spec):
    # Actual original independently measured observation; #814's abbreviated
    # build locator does not contain its guard/start clock, so cannot supply it.
    rec=json_object(raw)
    need(rec["schema"]=="pgextwin.private-single-slot-run-observation/v1"
         and rec["repository"]=="pgextwin/private-prep"
         and rec["ref"]=="refs/heads/candidate/final-296-v1"
         and rec["head"]==spec["head"] and str(rec["run"])==spec["run"]
         and str(rec["artifactId"])==spec["artifactId"] and rec["attempt"]==1
         and rec["status"]=="completed" and rec["conclusion"]=="success"
         and rec["artifactBytes"]==spec["outerBytes"] and rec["artifactSha256"]==spec["outerSha256"]
         and rec["expectedReadbackSha256"]==spec["readbackSha256"],
         "ORIGINAL_BUILD_OBSERVATION_TUPLE")
    return raw

def stage(index, major, bundle_raw, bundle_sha, sidecars, out, host_outer=None):
    # Nothing is sent to GitHub; output lives only in a new user-private dir.
    matching(bundle_raw,bundle_sha)
    blobs=archive(bundle_raw,MAX_BUNDLE)
    out=Path(out).resolve()
    out.mkdir(mode=0o700,exist_ok=False)
    host=index["host"];sdk=index["host"]["receipts"][str(major)]
    if host_outer is None:
        host_outer=find_original(blobs,{"outerBytes":host["outerBytes"],"outerSha256":host["outerSha256"]})
    sdk_path=None
    if host_outer is not None:
        matching(host_outer,host["outerSha256"],host["outerBytes"])
        parts=archive(host_outer,MAX_JSON)
        name="sdk-"+str(major)+".json"
        need(name in parts,"ORIGINAL_HOST_SDK_RECEIPT_MEMBER")
        matching(parts[name],sdk["receiptSha256"])
        save(out/"host"/"artifact.zip",host_outer)
        sdk_path=save(out/"host"/name,parts[name])
    report={}
    prepared={"providers":{},"consumers":{},"sdkReceipts":{}}
    if sdk_path:
        prepared["sdkReceipts"][str(major)]=sdk_path
    material={}
    originals=layout(index,major)
    for spec in originals:
        key=spec["kind"]+"/"+spec["slot"];run=spec["run"]
        base=out/run;orig=Path(sidecars)/run
        item={"run":run,"artifactId":spec["artifactId"],"outerMatch":False,"dispatchOriginalMatch":False,
              "independentApprovalRehashMatch":False,"packageBytesMatch":False,"boundReceipts":{},
              "descriptorMatches":[],"missing":[],"legacy662WireCompatible":False}
        m={}
        report[key]=item;material[key]=m
        try:
            raw=find_original(blobs,spec)
            if raw is None:
                item["missing"].append("ORIGINAL_ACTIONS_OUTER")
            else:
                parts=prove_outer(raw,spec)
                m["outer"]=save(base/"artifact.zip",raw)
                m["readback"]=save(base/"readback.json",parts["readback.json"])
                item["outerMatch"]=True
                if "unsigned-inner.zip" in parts:
                    m["package"]=save(base/"unsigned-inner.zip",parts["unsigned-inner.zip"])
                    item["packageBytesMatch"]=True
            envelope_raw=optional(orig/"dispatch.json",MAX_JSON)
            if envelope_raw is None:
                item["missing"].append("ORIGINAL_DISPATCH_JSON")
            else:
                raws,fr=decode_dispatch(envelope_raw,spec)
                item["boundReceipts"]=original_receipts(raws,fr,spec,sdk,orig)
                item["descriptorMatches"]=descriptor_pointers(raws,index,spec)
                m["dispatch"]=save(base/"dispatch.json",envelope_raw)
                for name,val in raws.items():
                    # fixed role file names from the original dispatch schema
                    m[name]=save(base/name,val)
                item["dispatchOriginalMatch"]=True
                independent=optional(orig/"approval.sha256",4096)
                if independent is None:
                    item["missing"].append("INDEPENDENT_MUSE_APPROVAL_REHASH")
                else:
                    token=independent.decode("ascii").split()[0]
                    need(token==spec["approvalSha256"]==sha(raws["approval.json"]),
                         "INDEPENDENT_APPROVAL_REHASH_MISMATCH")
                    item["independentApprovalRehashMatch"]=True
                # Exact raw copies for the existing #662 shape; no fabricated
                # source/toolchain/transport receipt for a null same-run pin.
                for name,status in item["boundReceipts"].items():
                    if status!="ORIGINAL_BOUND_FILE_MATCH":
                        continue
                    if name=="reviewed_workflow":
                        m["receipt:"+name]=save(base/"workflow.yml",read(orig/"workflow.yml",MAX_JSON))
                    elif "receipts/"+name+".json" in m:
                        m["receipt:"+name]=m["receipts/"+name+".json"]
                    else:
                        m["receipt:"+name]=save(base/"bound"/(name+".json"),read(orig/(name+".json"),MAX_JSON))
        except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,IndexError) as exc:
            item["hold"]=hold_reason(exc)
        # #622 expects sole readback, but actual old producer outer is a pair.
        # Preserve it, never create a replacement ZIP or invent a run identity.
        if spec["kind"]=="builds":
            item["missing"].append("LEGACY_622_SOLE_READBACK_VS_ORIGINAL_PAIR")
            try:
                obs=optional(orig/"observation.json",MAX_JSON)
                if obs is None:
                    item["missing"].append("ORIGINAL_PRODUCER_RUN_OBSERVATION")
                else:
                    m["observation"]=save(base/"producer-observation.json",producer_observation(obs,spec))
            except (OSError,ValueError,KeyError,TypeError) as exc:
                item["hold"]=hold_reason(exc)
        else:
            # Record's own package is the exact existing provider bytes.
            if spec["slot"].startswith("pgfr_record|"):
                provider_key="builds/"+spec["slot"]
                if report[provider_key]["packageBytesMatch"]:
                    pkg=material[provider_key]["package"]
                    try:
                        matching(read(pkg,MAX_PACKAGE),spec["packageSha256"],spec["packageBytes"])
                        m["package"]=pkg;item["packageBytesMatch"]=True
                    except (OSError,ValueError) as exc:
                        item["hold"]=hold_reason(exc)
            else:
                try:
                    pkg=optional(orig/"own.zip",MAX_PACKAGE)
                    if pkg is not None:
                        matching(pkg,spec["packageSha256"],spec["packageBytes"])
                        m["package"]=save(base/"own.zip",pkg);item["packageBytesMatch"]=True
                except (OSError,ValueError) as exc:
                    item["hold"]=hold_reason(exc)
                if not item["packageBytesMatch"]:
                    item["missing"].append("ORIGINAL_SAME_RUN_OWN_ZIP_DELETED")
                item["missing"].append("LEGACY_662_SEPARATE_OWN_PRODUCER_FRAME_NOT_SAME_RUN")
                if spec["slot"].startswith("timeseries|"):
                    item["missing"].append("LEGACY_662_DERIVED_LIBPQ_MEMBER_WIRE_GAP")
            if not item["packageBytesMatch"] and spec["slot"].startswith("pgfr_record|"):
                item["missing"].append("ORIGINAL_RECORD_OWN_PACKAGE")
            # #814 recorded the actual observed runtime locator. This is a
            # local copy of those measured fields, not a fabricated API receipt.
            m["runtimeIdentity"]=save_json(base/"runtime-observation-from-814.json",
                                          index["runtime"][spec["slot"]]["identity"])
        if not sdk_path:
            item["missing"].append("ORIGINAL_HOST_OUTER_FOR_SDK_RECEIPT")
        if not item["boundReceipts"].get("reviewed_workflow")=="ORIGINAL_BOUND_FILE_MATCH":
            item["missing"].append("ORIGINAL_WORKFLOW_BYTES")
        # Feed only known paths to the existing manifest. Even a complete
        # original pair is expected to HOLD under the old reviewer: this is a
        # runnable input, not a repack or an attempt to redefine acceptance.
        if not item.get("hold") and sdk_path and item["outerMatch"] and item["dispatchOriginalMatch"] and item["independentApprovalRehashMatch"] and item["packageBytesMatch"]:
            paths={k[len("receipt:"):]:v for k,v in m.items() if k.startswith("receipt:")}
            if spec["kind"]=="builds" and "observation" in m:
                prepared["providers"][spec["slot"]]={"package":m["package"],"producerFrame":m["private-frame.json"],
                    "producerApproval":m["approval.json"],"producerRunRecord":m["observation"],
                    "producerReadbackZip":m["outer"],"genuineApprovalSha256":spec["approvalSha256"],"receiptFiles":paths}
            elif spec["kind"]=="runtime" and spec["slot"].startswith("pgfr_record|"):
                prepared["consumers"][spec["slot"]]={"readback":m["outer"],"identity":m["runtimeIdentity"],
                    "frame":m["private-frame.json"],"approval":m["approval.json"],"package":m["package"],
                    "genuineApprovalSha256":spec["approvalSha256"],"receiptFiles":paths}
    edge_status={}
    for k,consumer,provider in edges(major):
        rr=report["runtime/"+consumer]
        pr=report["builds/"+provider] if provider else None
        edge_status[k]={"consumerRun":rr["run"],"providerRun":pr["run"] if pr else str(host["run"]),
            "consumerOriginalOuterMatched":rr["outerMatch"],
            "consumerTrueApprovalRehashMatched":rr["independentApprovalRehashMatch"],
            "providerOriginalOuterMatched":pr["outerMatch"] if pr else sdk_path is not None,
            "providerTrueApprovalRehashMatched":pr["independentApprovalRehashMatch"] if pr else None,
            "consumerOwnPackageBytesMatched":rr["packageBytesMatch"],
            "actualFinalReviewable":False,
            "status":"HOLD_ORIGINAL_BYTES_OR_EXISTING_REVIEW_WIRE"}
    result={"major":major,"originalBundleSha256":bundle_sha,"originalHostMatched":sdk_path is not None,
            "originalOutersMatched":sum(x["outerMatch"] for x in report.values()),
            "originalDispatchesMatched":sum(x["dispatchOriginalMatch"] for x in report.values()),
            "independentApprovalRehashesMatched":sum(x["independentApprovalRehashMatch"] for x in report.values()),
            "edges":edge_status,"runs":report,"materializedInputs":material,
            "actualFinalReviewableEdges":0,"formalBindingCount":0,"dispatches":0,
            "reason":"ORIGINAL_PAIR_AND_SAME_RUN_WIRE_NOT_LEGACY_622_662"}
    save_json(out/"bridge-review-inputs.json",prepared)
    save_json(out/"intake-result.json",result)
    return {k:result[k] for k in ("major","originalHostMatched","originalOutersMatched","originalDispatchesMatched",
        "independentApprovalRehashesMatched","actualFinalReviewableEdges","formalBindingCount","dispatches","reason")}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reviewed-receipts",required=True,type=Path)
    sub=p.add_subparsers(dest="op",required=True)
    inv=sub.add_parser("inventory");inv.add_argument("--major",choices=MAJORS,type=int)
    st=sub.add_parser("stage");st.add_argument("--major",choices=MAJORS,type=int,required=True)
    for n in ("bundle","sidecars","out"):st.add_argument("--"+n,type=Path,required=True)
    st.add_argument("--bundle-sha256",required=True);st.add_argument("--host-outer",type=Path)
    args=p.parse_args()
    try:
        idx=load_index(args.reviewed_receipts)
        if args.op=="inventory":
            result={str(m):{"originals":layout(idx,m),"edgeKeys":[k for k,_,_ in edges(m)]}
                    for m in ([args.major] if args.major else MAJORS)}
            print(json.dumps(result,indent=2,sort_keys=True));return 0
        result=stage(idx,args.major,read(args.bundle,MAX_BUNDLE),args.bundle_sha256,args.sidecars,args.out,
            read(args.host_outer,MAX_JSON) if args.host_outer else None)
        print(json.dumps(result,sort_keys=True));return 2
    except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,IndexError) as exc:
        print(json.dumps({"status":"HOLD_NOT_RUN","reason":hold_reason(exc),"formalBindingCount":0,"dispatches":0}))
        return 2

if __name__=="__main__":
    raise SystemExit(main())
