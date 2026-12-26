#!/usr/bin/env python3
"""Five exact ordinary credcheck BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, tempfile, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="credcheck"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"HexaCluster/credcheck","ref":"v6.0","version":"6.0","commit":"ac9127dfe0892579a42bd2255638f9948074a151"}
URL="https://github.com/HexaCluster/credcheck.git"
MANIFEST={"bytes":3401,"sha256":"1fe9abe5051664d8bdcebe5de4f50cb7291deb08e61e430eb05b18850b8ede58"}
LICENSE={"bytes":1033,"sha256":"a9913edeb0f5ba1f52b1ddaaaceea3a734c2e77db687fad304eb48526df396ba"}
README={"bytes":396,"sha256":"4c333f6fe8c5adbe3fc35e4e437d0cd4f150a8c0d7ad19ebad6ae49e442db126"}
ADAPTER={"bytes":6880,"sha256":"7994b0cf0426512ec76e01935851bf45bb7391ba951ec3b0a336354a3c421add"}
PATCH={"bytes":4485,"sha256":"c81d181631c7355906761669750d98b004dc3e07fa94aecccdbf18a3fe8c473b"}
DLL="lib/credcheck.dll"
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
    need(slot in SLOTS,"EXACT_REVIEWED_CREDCHECK_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_CREDCHECK_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_CREDCHECK{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"CREDCHECK_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][5+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/credcheck/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_CREDCHECK_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_CREDCHECK_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-credcheck-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_CREDCHECK_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[15,16,17,18,19]
        and m["adapter"]=={"path":"adapter.ps1"} and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]},
        "EXACT_CREDCHECK_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER and fact(local(d/"patches/win32-msvc-compat.patch"))==PATCH,
        "EXACT_CREDCHECK_NATIVE_ADAPTER_AND_PATCH")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
        "README.md":{"origin":"packaging",**fact(local(d/"README.md"))}}
    need(fact(local(d/"licenses/LICENSE"))==LICENSE and fact(local(d/"README.md"))==README,"EXACT_CREDCHECK_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.credcheck.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidatePatch":PATCH,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_CREDCHECK_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_CREDCHECK_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
CONTROL="share/extension/credcheck.control"
LIBS=("lib/postgres.lib",)
UNITS=("credcheck.c",)
PATCH_TARGETS=UNITS
EXPLICIT=("Pg_magic_func","_PG_init","_PG_fini","lastlog_bgworker_main")
FUNCTIONS=("credcheck_lastlog","pg_password_history_reset","pg_password_history","pg_password_history_timestamp",
    "pg_check_password","credcheck_record_auth_failure","credcheck_is_banned","pg_banned_role_reset","pg_banned_role")
def required_exports(raw):
    # Same existing MSVC adapter ABI only. No authentication execution or
    # credential access, extra cracklib tool, or change of policy behavior.
    code=raw.decode("utf-8-sig")
    names=set(re.findall(r"\bPG_FUNCTION_INFO_V1\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",code))
    need(names==set(FUNCTIONS),"CREDCHECK_EXISTING_NINE_REQUIRED_FUNCTIONS")
    need(re.search(r"\bPG_MODULE_MAGIC(?:_EXT)?\b",code,re.I) and re.search(r"\b_PG_init\s*\(",code,re.I)
        and re.search(r"\b_PG_fini\s*\(",code,re.I) and re.search(r"\blastlog_bgworker_main\s*\(",code,re.I),
       "CREDCHECK_EXISTING_MODULE_EXPORTS")
    return sorted(set(EXPLICIT)|{n for f in names for n in (f,"pg_finfo_"+f)})
def expected_adapter_postimages(d,up,source,git):
    # Apply the SAME fixed existing adapter patch to an owned throwaway
    # mirror of the already verified actual Git members. No source mutation,
    # additional fetch, patch synthesis, or alternate adapter.
    patch=d/"patches/win32-msvc-compat.patch";need(fact(local(patch))==PATCH,"EXACT_CREDCHECK_PATCH")
    with tempfile.TemporaryDirectory(prefix="credcheck-patch-reference-",dir=pathlib.Path(up).parent) as td:
        t=pathlib.Path(td)
        for name in source:
            p=t/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(source[name])
        git(t,"init","--quiet")
        git(t,"apply","--ignore-space-change",str(patch.resolve()))
        return {name:fact(local(t/name)) for name in source}
def package_source_facts(root,up,roster,slot,git):
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"CREDCHECK_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"CREDCHECK_ACTUAL_GIT_MEMBER_BYTES")
        return raw
    need(observed("LICENSE")==local(d/"licenses/LICENSE") and fact(observed("LICENSE"))==LICENSE,"CREDCHECK_UPSTREAM_LICENSE")
    docs={"LICENSE":LICENSE,"UPSTREAM-README.md":fact(observed("README.md")),"PGEXTWIN-README.md":README}
    source={n:observed(n) for n in UNITS}
    control=observed("credcheck.control").decode("utf-8-sig")
    need(re.search(r"(?m)^default_version\s*=\s*'6\.0\.0'\s*$",control),"CREDCHECK_EXISTING_CONTROL_VERSION")
    r=next(x for x in m["packaging"]["files"] if x["path"]=="updates/credcheck--*--*.sql")
    names=sorted(n for n in roster if re.fullmatch(r"updates/credcheck--[^/]+--[^/]+\.sql",n))
    need(len(names)==r["expectedCount"]==26 and set(r["requiredMatches"]).issubset({pathlib.PurePosixPath(n).name for n in names}),
       "CREDCHECK_EXACT_DECLARED_SQL_ROSTER")
    sql={CONTROL:fact(observed("credcheck.control")),"share/extension/credcheck--6.0.0.sql":fact(observed("sql/credcheck--6.0.0.sql")),
         **{"share/extension/"+pathlib.PurePosixPath(n).name:fact(observed(n)) for n in names}}
    post=expected_adapter_postimages(d,up,source,git)
    required=required_exports(source["credcheck.c"])
    need(len(required)==22,"CREDCHECK_EXISTING_22_REQUIRED_EXPORTS")
    return {"sourcePreimages":{n:fact(value) for n,value in source.items()},"expectedAdapterPostimages":post,
       "requiredExports":required,"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"CREDCHECK_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledCredcheckBeforeBuild":True,"targetImportLibraries":{n:fact(local(p/n)) for n in LIBS}}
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
       "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":facts,"candidateAdapter":ADAPTER,"candidatePatch":PATCH,"formalBindingCount":0}
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before,upstream):
    r=route(slot);manifest(root);s=readback["stage"];result=readback["result"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot
         and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
         and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],
         "ACTUAL_CREDCHECK_UNSIGNED_DIAGNOSTIC_IDENTITY")
    # Existing dedicated driver has succeeded and bound exact stage/SDK.
    # Independently join the actual installed owned DLL to the actual new ZIP.
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    observed_post={n:fact(local(pathlib.Path(upstream)/n)) for n in facts["expectedAdapterPostimages"]}
    need(observed_post==facts["expectedAdapterPostimages"],"CREDCHECK_ACTUAL_EXISTING_ADAPTER_POSTIMAGE")
    need(before["noInstalledCredcheckBeforeBuild"] is True and before["targetImportLibraries"]=={n:fact(local(p/n)) for n in LIBS},
         "CREDCHECK_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"CREDCHECK_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"CREDCHECK_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "CREDCHECK_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"CREDCHECK_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_CREDCHECK_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualTargetImportLibraries":before["targetImportLibraries"],"candidateAdapter":ADAPTER,
       "actualSourcePreimages":facts["sourcePreimages"],"actualAdapterPostimages":observed_post,
       "candidatePatch":PATCH,
       "verifiedInstallMemberCount":29,"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "generationComparisonClaimed":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
