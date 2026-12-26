#!/usr/bin/env python3
"""Exact five ordinary plpgsql_check diagnostic build routes.
No acquisition without new genuine slot approval, no ordinary finalizer,
and no final admission. Existing #651 component comparator is reused only
after the actual unsigned diagnostic ZIP/readback identity is verified.
"""
import argparse,importlib.util,io,json,pathlib,zipfile
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
SLOTS=tuple("plpgsql_check|"+str(n) for n in (15,16,17,18,19))
COMMIT="12c9e748218eac6c04a5dd57b4a6974826fbbf6d"
SOURCE="https://github.com/okbob/plpgsql_check.git"
MANIFEST_SHA="7fd30de7c192e622c4d68ee939c1a89c1f06a0ff0c69d07d6d8d8068e23da877"
ADAPTER_SHA="2174bf2280c6c88b0f956e7fc1f3b6f0d68cf16546e64c8b4a8f7df440d3888f"
READER_SHA="fbba02af516d27955f0a556efd4e62aa829bf8f33eb2bfdde6ba6549f8204c1e"
RECEIPT_SHA="2ceeae73a22a17051a79448658df2ce5c132ebbb25226897a04733b53c977751"
WHEELS=[
 {"filename":"meson-1.8.3-py3-none-any.whl","bytes":1014616,"sha256":"ef02b806ce0c5b6becd5bb5dc9fa67662320b29b337e7ace73e4354500590233","url":"https://files.pythonhosted.org/packages/4b/bf/1a2f345a6e8908cd0b17c2f0a3c4f41667f724def84276ff1ce87d003594/meson-1.8.3-py3-none-any.whl"},
 {"filename":"ninja-1.11.1.4-py3-none-win_amd64.whl","bytes":296461,"sha256":"4617b3c12ff64b611a7d93fd9e378275512bb36eff8babff7c83f5116b4f8d66","url":"https://files.pythonhosted.org/packages/5b/10/9b8fe9ac004847490cc7b54896124c01ce2d87d95dc60aabd0b8591addff/ninja-1.11.1.4-py3-none-win_amd64.whl"},
]
def mod(path):
    s=importlib.util.spec_from_file_location(path.stem,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=mod(BASE/"bridge-first-inputs.py")
need=b.need;sha=b.sha;fact=b.fact;local=b.local;parse=b.parse
def route(slot):
    need(slot in SLOTS,"EXACT_FIVE_PLPGSQL_CHECK_SLOTS")
    major=int(slot.split("|")[1]);u,s=b.PROVIDER_SDK_PINS[major]
    return {"slot":slot,"extension":"plpgsql_check","major":major,"mode":"SAME_RUN_PINNED_PLPGSQL_CHECK"+str(major)+"_SOURCE_SDK_AND_TOOL_WHEELS","source_url":SOURCE,"source_commit":COMMIT,"source_tar_sha256":None,"sdk_url":u,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot):
    r=route(slot);n=r["major"];matches=[x for x in plan["otherSlots"] if x["slot_key"]==slot]
    need(len(matches)==1,"EXACT_PLPGSQL_CHECK_ORDINARY_PLAN_SLOT");x=matches[0];sdk=specs["sdk:"+str(n)]
    need(x["extension"]=="plpgsql_check" and x["pgMajor"]==n and x["pgVersion"]==sdk["version"] and x["sourceCommit"]==COMMIT and x["ref"]=="v2.12.1" and x["manifest"]=="extensions/plpgsql_check/extension.json" and x["knownAdditionalHOLD"] is None and sdk["sha256"]==r["sdk_sha256"],"EXACT_PLPGSQL_CHECK_PLAN_SOURCE_SDK")
    return {"slot_key":slot,"extension":"plpgsql_check","pg_major":n,"pg_version":sdk["version"],"kind":"BUILD_COMPARE","planned_scope":"build-final-plpgsql-check-pg"+sdk["version"].replace(".","-")+"-private-compare-v1","selected_SDK_edge":False,"candidate_source":{"upstreamCommit":COMMIT},"sdk_expected":{"bytes":sdk["bytes"],"sha256":sdk["sha256"],"entryCount":sdk["entryCount"]},"depends_on_provider_slots":[]}
def wheel_approved(a,slot):
    r=route(slot)
    return (a.get("slot_key")==slot and a.get("mode")=="BUILD_COMPARE" and a.get("source_intake_mode")==r["mode"] and a.get("allow_pinned_plpgsql_tool_wheels_get") is True and a.get("plpgsql_tool_wheels")==WHEELS)
def review(root,major):
    p=root/"scripts/final-private-prep/reviewed/verify-plpgsql-check-final-metadata.py";r=root/"metadata/final-private-prep/plpgsql-check-review-receipt.json"
    need(sha(local(p))==READER_SHA and sha(local(r))==RECEIPT_SHA,"EXACT_EXISTING_651_COMPONENT_REVIEW")
    m=mod(p);return m,m.read_locked_review(local(r),major)
def planned_reference(root,slot):
    r=route(slot);_,old=review(root,r["major"]);ext=root/"build/extensions/plpgsql_check";manifest=local(ext/"extension.json");adapter=local(ext/"adapter.ps1");lic=local(ext/"licenses/LICENSE");m=parse(manifest)
    need(sha(manifest)==MANIFEST_SHA==old["recipeSha256"] and sha(adapter)==ADAPTER_SHA and m["upstream"]=={"repository":"okbob/plpgsql_check","ref":"v2.12.1","version":"2.12.1","commit":COMMIT} and m["build"]=={"distribution":"dll-sql"} and m["adapter"]=={"path":"adapter.ps1"} and m["license"]["verifyAgainstUpstream"] is True and fact(lic)==old["unchangedMembers"]["LICENSE"],"EXACT_SELECTED_PLPGSQL_CHECK_RECIPE")
    return {"schema":"pgextwin.plpgsql-check.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED","slot":slot,"sourceGitUrl":SOURCE,"sourceCommit":COMMIT,"candidateManifest":fact(manifest),"candidateAdapter":fact(adapter),"noticeInputRoster":{"licenses/LICENSE":{"origin":"upstream",**fact(lic)}},"fixedToolWheels":WHEELS,"reviewReceiptSha256":RECEIPT_SHA,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PLPGSQL_CHECK_PLANNED_SOURCE_REFERENCE");return obj
def notice_reference(root,source,notice,slot):
    obs=source_reference(root,source,slot)["noticeInputRoster"]
    need(notice["members"]==obs and notice["slot"]==slot and notice["sourceCommit"]==COMMIT and notice["actualFinalZipClosure"] is False,"EXACT_PLPGSQL_CHECK_NOTICE_INPUT");return obs
def acquire_source(root,work,prior,slot,git):
    source_reference(root,prior,slot);r=route(slot);up=work/"upstream";up.mkdir(exist_ok=False)
    git(up,"init","--quiet");git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",SOURCE,COMMIT,timeout=180);git(up,"checkout","--quiet","--detach",COMMIT)
    tree,roster=b.verify_git_tree(up,COMMIT,git);_,old=review(root,r["major"])
    facts={"LICENSE":fact(local(up/"LICENSE")),"UPSTREAM-README.md":fact(local(up/"README.md")),"share/extension/plpgsql_check.control":fact(local(up/"plpgsql_check.control")),"share/extension/plpgsql_check--2.12.sql":fact(local(up/"plpgsql_check--2.12.sql"))}
    need(all(facts[n]==old["unchangedMembers"][n] for n in facts) and local(up/"LICENSE")==local(root/"build/extensions/plpgsql_check/licenses/LICENSE"),"EXACT_EXISTING_PLPGSQL_CHECK_SOURCE_NOTICE_AND_SQL")
    return up,{"status":"ACTUAL_PINNED_GIT_TREE_CHECKOUT_MATCH","actualGitCheckoutVerified":True,"actualCommit":COMMIT,"actualTree":tree,"matchedSourceFiles":len(roster),"sourceRosterSha256":sha(b.canon(roster)),"plannedSourceReferenceSha256":sha(b.canon(prior)+b"\n"),"actualSourceFacts":facts,"formalBindingCount":0}
def acquire_wheels(host,work,slot,approval):
    need(wheel_approved(approval,slot),"PLPGSQL_CHECK_EXACT_WHEEL_APPROVAL_REQUIRED")
    directory=work/"plpgsql-tool-wheels";directory.mkdir(exist_ok=False)
    records=[]
    for spec in WHEELS:
        p=directory/spec["filename"]
        rec=host.download({**spec,"key":spec["filename"],"kind":"wheel","officialOrigin":spec["url"]},p)
        need(fact(local(p))=={"bytes":spec["bytes"],"sha256":spec["sha256"]},"EXACT_PLPGSQL_CHECK_WHEEL_BYTES")
        records.append({"filename":spec["filename"],"download":rec})
    return {"ownedRoot":str(directory),"records":records}
def remove_wheels(x):
    d=pathlib.Path(x["ownedRoot"])
    for spec in WHEELS:
        p=d/spec["filename"];need(fact(local(p))=={"bytes":spec["bytes"],"sha256":spec["sha256"]},"EXACT_WHEEL_BYTES_AFTER_BUILD");p.unlink()
        need(not p.exists(),"OWNED_WHEEL_RAW_DELETE")
    return {"downloads":x["records"],"originalsDeleted":True,"rawOriginalsUploaded":False,"formalBindingCount":0}
def compare_diagnostic(root,slot,raw,source,readback):
    c=route(slot);m,old=review(root,c["major"]);s=readback["stage"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw) and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==COMMIT,"ACTUAL_PLPGSQL_CHECK_UNSIGNED_DIAGNOSTIC_IDENTITY")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=m.archive_member_names(z)
        need(names==set(old["unchangedMembers"])|{"PACKAGE-INFO.txt"} and z.testzip() is None,"ACTUAL_PLPGSQL_CHECK_DECLARED_PACKAGE_ROSTER")
        info=m.parse_json(z.read("PACKAGE-INFO.json"))
        need(info=={"schema":"pgextwin.unsigned-diagnostic-package/v1","extension":"plpgsql_check","upstreamCommit":COMMIT,"postgresql":{"major":c["major"],"version":old["pgVersion"],"distribution":"EDB binaries","archiveSha256":s["sdkSha256"]},"candidateHead":readback["commit"],"formalBindingCount":0,"runtimeExecuted":False},"ACTUAL_PLPGSQL_CHECK_DIAGNOSTIC_METADATA_IDENTITY")
        obs=m.compare_plpgsql(z,old,names)
        for n,f in source["actualSourceFacts"].items():
            need(fact(z.read(n))==f,"ACTUAL_PLPGSQL_CHECK_CURRENT_SOURCE_PACKAGE_BYTES")
    return {**obs,"status":"MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE_DIAGNOSTIC_ONLY","actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},"diagnosticPackageMetadataVerified":True,"actualOrdinaryPackageMetadataAndSbomValidatedByThisTool":False,"actualFinalMetadataBinding":False,"actualRuntimeCertified":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser();a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True);a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args();obj=planned_reference(ROOT,v.slot);raw=b.canon(obj)+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"status":obj["status"],"sha256":sha(raw),"requiredToolWheels":WHEELS,"formalBindingCount":0}))
if __name__=="__main__":main()
