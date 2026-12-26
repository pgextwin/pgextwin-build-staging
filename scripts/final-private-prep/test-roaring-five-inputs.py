#!/usr/bin/env python3
"""Offline fixed roaring recipes and retained generation checks.
Historical ZIPs and synthetic source-postimage fixtures are not actual new build or runtime evidence."""
import argparse,base64,copy,importlib.util,io,pathlib,tempfile,zipfile
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake");b=module("bridge-first-inputs");w=module("single-slot-final");t=module("test-first-five-same-run")
def need(ok,n):
    if not ok:raise AssertionError(n)
def reject(fn,n):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(n)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--retained-dir",type=pathlib.Path,required=True);args=ap.parse_args()
    plan=w.fixed_plan();_,lock=b.generation_comparator(ROOT);n=0
    need(q.ROARING_SLOTS==b.ROARING_SLOTS==("roaringbitmap|16","roaringbitmap|15","roaringbitmap|17","roaringbitmap|18","roaringbitmap|19"),"exact roaring slots");n+=1
    for seq,slot in enumerate(b.ROARING_SLOTS,24):
        row=next(x for x in plan["actions"] if x["slot_key"]==slot);rt=q.route(slot)
        p,r,f,a,d,_=t.fixture(slot);f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
        need(rt["sequence"]==row["sequence"]==seq and rt["sdk_sha256"]==row["sdk_expected"]["sha256"] and rt["source_commit"]==row["candidate_source"]["upstreamCommit"],"fixed source/SDK");n+=1
        ref=b.planned_reference(ROOT,slot)
        need(ref["candidateManifest"]["sha256"]==row["candidate_source"]["virtualSelectedManifestSha256"] and ref["candidateAdapter"]=={"bytes":b.ROARING_ADAPTER[0],"sha256":b.ROARING_ADAPTER[1]} and ref["candidatePatch"]=={"bytes":b.ROARING_PATCH[0],"sha256":b.ROARING_PATCH[1]} and len(ref["noticeInputRoster"])==3 and ref["sourceArchive"] is None and ref["actualGitCheckoutVerified"] is False,"actual selected manifest/adapter/patch/license");n+=1
        wrong=copy.deepcopy(ref);wrong["candidatePatch"]["sha256"]="0"*64
        reject(lambda:b.source_reference(ROOT,wrong,slot),"wrong selected patch descriptor");n+=1
        v=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)["input_values"]
        need(v["allow_source_get"] is True and not v["allow_prior_artifact"] and not v["allow_winflex_get"] and not v["allow_runtime_witness"],"build-only exact slot authorization");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_source_get=False),d),"true per-slot source grant required");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,sdk_sha256="0"*64),d),"wrong SDK grant");n+=1
        r0=next(x for x in lock["slots"] if x["slot_key"]==slot);outer=(args.retained_dir/("practical2-generation-"+str(r0["artifact_id"])+".zip")).read_bytes()
        need(b.pair(outer)==[r0["outer_bytes"],r0["outer_sha256"]],"actual retained package outer");n+=1
        with zipfile.ZipFile(io.BytesIO(outer)) as z:
            need(z.testzip() is None,"retained CRC");inner=z.read(r0["inner_name"])
        need(b.pair(inner)==[r0["inner_bytes"],r0["inner_sha256"]],"actual retained inner");n+=1
        got=b.compare_roaring(ROOT,slot,inner)
        need(got["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY" and got["candidate_install_member_count"]==12 and got["slot_key"]==slot and "lib/roaringbitmap.dll" in r0["install_members"],"actual retained twelve-member comparison");n+=1
        other=next(x for x in b.ROARING_SLOTS if x!=slot)
        need(b.compare_roaring(ROOT,other,inner)["comparison"]=="INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED","different major not same payload");n+=1
        # Deliberately synthetic postimages: real upstream Git is acquired only by
        # the authorized Run; never present these test text bytes as actual.
        with tempfile.TemporaryDirectory() as tmp:
            up=pathlib.Path(tmp)
            for path in b.ROARING_TRACKED:(up/path).write_text("fixture\n",encoding="utf-8")
            (up/"roaringbitmap.c").write_text("".join("PG_FUNCTION_INFO_V1(f"+str(i)+");\n" for i in range(100)),encoding="utf-8")
            (up/"roaringbitmap64.c").write_text("".join("PG_FUNCTION_INFO_V1(f"+str(i)+");\n" for i in range(100,135)),encoding="utf-8")
            pre={n:b.fact((up/n).read_bytes()) for n in b.ROARING_TRACKED}
            obs={"actualGitCheckoutVerified":True,"actualCommit":rt["source_commit"],"roaringTrackedPreimages":pre}
            paths={"roaringbitmap.c"} if rt["major"]==15 else {"roaringbitmap.c","roaringbitmap64.c"}
            for n0 in paths:(up/n0).write_bytes((up/n0).read_bytes()+b"/* synthetic postimage */\n")
            def git(*unused):return b"\0".join(n0.encode() for n0 in sorted(paths))+b"\0"
            measured=b.roaring_build_observation(ROOT,slot,up,obs,inner,git)
            need(measured["requiredExportCount"]==272 and measured["actualChangedTrackedPaths"]==sorted(paths) and measured["actualDll"]["sha256"]==r0["install_members"]["lib/roaringbitmap.dll"][1] and measured["samePackageLoadedModuleWitness"] is False and measured["actualExportTableIndependentlyRead"] is False,"synthetic postimage/export contract remains non-runtime");n+=1
            prior=(up/"roaring.h").read_bytes();(up/"roaring.h").write_bytes(prior+b"unexpected")
            reject(lambda:b.roaring_build_observation(ROOT,slot,up,obs,inner,git),"unexpected source mutation");n+=1
    reject(lambda:q.route("roaringbitmap|14"),"outside planned slots");n+=1
    print(f"{n}/{n} roaring fixed-source/selected-patch fixtures and retained 5*12 comparisons; no new network, approval, build or runtime")
if __name__=="__main__":main()
