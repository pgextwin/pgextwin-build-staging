#!/usr/bin/env python3
"""Five exact ordinary ip4r BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, tempfile, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="ip4r"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"RhodiumToad/ip4r","ref":"2.4.3","version":"2.4.3","commit":"261341b1a4119226d22c2758f38bf63ac9e3a446"}
URL="https://github.com/RhodiumToad/ip4r.git"
MANIFEST={"bytes":3106,"sha256":"81fbc2d16d35186b31e84ec189e9c4f7fbdc41ad67037c6bab78fd7bac69c5df"}
LICENSE={"bytes":1045,"sha256":"f46b97ed3665caa99bac52e9062c49ade2f73b9ef4d111b03d63afa0e51898e2"}
ADAPTER={"bytes":4198,"sha256":"7703f6b9c4fbe2921adb1e10ebe19d7dead1e7134ff4cc12b1eb77d58ad82e15"}
PATCH={"bytes":35723,"sha256":"dde27dc0b1e0806328ef5de16f7a74fb00a7a42d0f14390929e527f2d53a6ad9"}
EXPORT_SPEC={"bytes":12611,"sha256":"37abc5af700b4d703d66e5272a03dea4614c34667d3ec9586b65a64cc78d8cb2"}
COFF={"bytes":4826,"sha256":"1000f724088483596f0bf94e7458b68c62da5629c10fcc2cf8022962d7248864"}
DLL="lib/ip4r.dll"
SDK={
 15:("15.20",376090444,21876,"7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911"),
 16:("16.16",378074150,21980,"0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96"),
 17:("17.12",386261230,22222,"a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08"),
 18:("18.7",389514203,22285,"c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347"),
 19:("19.0",68540492,4527,"f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80")}
def _load():
    s=importlib.util.spec_from_file_location("bridge_first_inputs",BASE/"bridge-first-inputs.py")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=_load()
need=b.need; fact=b.fact; sha=b.sha; local=b.local; canon=b.canon; parse=b.parse
def route(slot):
    need(slot in SLOTS,"EXACT_REVIEWED_IP4R_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_IP4R_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_IP4R{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"IP4R_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][30+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/ip4r/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_IP4R_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_IP4R_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-ip4r-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_IP4R_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[15,16,17,18,19]
        and m["adapter"]=={"path":"adapter.ps1"} and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]},
        "EXACT_IP4R_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER and fact(local(d/"exports.json"))==EXPORT_SPEC
        and fact(local(d/"patches/win32-msvc-compat.patch"))==PATCH and fact(local(pathlib.Path(root)/"build/scripts/ip4r-coff-def.py"))==COFF,
        "EXACT_IP4R_NATIVE_ADAPTER_PATCH_AND_COFF")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))}}
    need(fact(local(d/"licenses/LICENSE"))==LICENSE,"EXACT_IP4R_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.ip4r.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidatePatch":PATCH,"candidateExportSpec":EXPORT_SPEC,"candidateCoffHelper":COFF,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_IP4R_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_IP4R_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
CONTROL="share/extension/ip4r.control"
LIBS=("lib/postgres.lib",)
UNITS=("src/ip4r_module.c","src/ip4r.c","src/ip6r.c","src/ipaddr.c","src/iprange.c","src/raw_io.c")
PATCH_TARGETS=("src/ip4r.c","src/ip4r_funcs.h","src/ip6r.c","src/ip6r_funcs.h","src/ipaddr.c","src/ipr.h","src/ipr_internal.h","src/iprange.c","src/raw_io.c")
SQL=("ip4r--2.4.sql","ip4r--2.2--2.4.sql","ip4r--2.1--2.2.sql","ip4r--2.0--2.1.sql")
def required_exports(spec):
    # Mirror the existing fixed COFF helper's reviewed ABI, do not infer
    # inactive C preprocessor declarations or demand extra exports.
    functions=spec["functions"];sql=spec["sqlFunctions"]
    need(spec["translationUnits"]==list(UNITS) and len(functions)==len(set(functions))==282 and
        len(sql)==len(set(sql)) and set(sql)<=set(functions) and spec["disabledUpstream"]==["ip6_in_range_numeric"]
        and not set(spec["disabledUpstream"]) & set(functions) and spec["expectedMagic"]=="Pg_magic_func",
        "IP4R_EXISTING_COFF_SPEC")
    return sorted({spec["expectedMagic"]}|{n for f in functions for n in (f,"pg_finfo_"+f)})
def expected_adapter_postimages(d,up,source,git):
    # Apply the SAME fixed existing adapter patch to an owned throwaway
    # mirror of the already verified actual Git members. No source mutation,
    # additional fetch, patch synthesis, or alternate adapter.
    patch=d/"patches/win32-msvc-compat.patch";need(fact(local(patch))==PATCH,"EXACT_IP4R_PATCH")
    with tempfile.TemporaryDirectory(prefix="ip4r-patch-reference-",dir=pathlib.Path(up).parent) as td:
        t=pathlib.Path(td)
        for name in source:
            p=t/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(source[name])
        git(t,"init","--quiet")
        git(t,"apply","--check",str(patch.resolve()))
        git(t,"apply",str(patch.resolve()))
        return {name:fact(local(t/name)) for name in source}
def package_source_facts(root,up,roster,slot,git):
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"IP4R_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"IP4R_ACTUAL_GIT_MEMBER_BYTES")
        return raw
    need(observed("LICENSE")==local(d/"licenses/LICENSE") and fact(observed("LICENSE"))==LICENSE,"IP4R_UPSTREAM_LICENSE")
    docs={"LICENSE":LICENSE,"UPSTREAM-README.ip4r":fact(observed("README.ip4r"))}
    source={n:observed(n) for n in sorted(set(UNITS)|set(PATCH_TARGETS))}
    header=source["src/ipr_internal.h"].decode("utf-8-sig")
    control=observed("ip4r.control").decode("utf-8-sig")
    need(re.search(r'(?m)^#define IP4R_VERSION_STR "2\.4\.3"\r?$',header)
        and re.search(r"(?m)^default_version = '2\.4'\r?$",control),"IP4R_EXISTING_SOURCE_AND_CONTROL_VERSION")
    sql={CONTROL:fact(observed("ip4r.control")),**{"share/extension/"+n:fact(observed("scripts/"+n)) for n in SQL}}
    post=expected_adapter_postimages(d,up,source,git)
    names=required_exports(parse(local(d/"exports.json")));need(len(names)==565,"IP4R_EXISTING_565_REQUIRED_EXPORTS")
    return {"sourcePreimages":{n:fact(value) for n,value in source.items()},"expectedAdapterPostimages":post,
       "requiredExports":names,"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"IP4R_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledIp4rBeforeBuild":True,"targetImportLibraries":{n:fact(local(p/n)) for n in LIBS}}
def acquire_source(root,work,prior,slot,git):
    r=route(slot);source_reference(root,prior,slot)
    up=pathlib.Path(work)/"upstream";up.mkdir(exist_ok=False)
    git(up,"init","--quiet")
    git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",r["source_url"],r["source_commit"],timeout=180)
    git(up,"checkout","--quiet","--detach",r["source_commit"])
    tree,roster=b.verify_git_tree(up,r["source_commit"],git)
    facts=package_source_facts(root,up,roster,slot,git)
    return up,{"status":"ACTUAL_PINNED_GIT_TREE_CHECKOUT_MATCH","actualGitCheckoutVerified":True,
       "actualCommit":r["source_commit"],"actualTree":tree,"matchedSourceFiles":len(roster),"sourceRosterSha256":sha(canon(roster)),
       "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":facts,"candidateAdapter":ADAPTER,"candidatePatch":PATCH,"candidateExportSpec":EXPORT_SPEC,"candidateCoffHelper":COFF,"formalBindingCount":0}
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before,upstream):
    r=route(slot);manifest(root);s=readback["stage"];result=readback["result"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot
         and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
         and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],
         "ACTUAL_IP4R_UNSIGNED_DIAGNOSTIC_IDENTITY")
    # Existing dedicated driver has succeeded and bound exact stage/SDK.
    # Independently join the actual installed owned DLL to the actual new ZIP.
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    observed_post={n:fact(local(pathlib.Path(upstream)/n)) for n in facts["expectedAdapterPostimages"]}
    need(observed_post==facts["expectedAdapterPostimages"],"IP4R_ACTUAL_EXISTING_ADAPTER_POSTIMAGE")
    need(before["noInstalledIp4rBeforeBuild"] is True and before["targetImportLibraries"]=={n:fact(local(p/n)) for n in LIBS},
         "IP4R_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"IP4R_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"IP4R_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "IP4R_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"IP4R_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_IP4R_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualTargetImportLibraries":before["targetImportLibraries"],"candidateAdapter":ADAPTER,
       "actualSourcePreimages":facts["sourcePreimages"],"actualAdapterPostimages":observed_post,
       "candidatePatch":PATCH,"candidateExportSpec":EXPORT_SPEC,"candidateCoffHelper":COFF,
       "verifiedInstallMemberCount":6,"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "generationComparisonClaimed":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
