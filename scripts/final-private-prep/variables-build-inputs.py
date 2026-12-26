#!/usr/bin/env python3
"""Four exact ordinary pg_variables BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pg_variables"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18))
UPSTREAM={"repository":"postgrespro/pg_variables","ref":"v1.2.1","version":"1.2.1","commit":"1d1bfe26a5e2eec6dda761565e1307d679b1072b"}
URL="https://github.com/postgrespro/pg_variables.git"
MANIFEST={"bytes":2455,"sha256":"53c2a3f42b6b87e425ede32a9be1cb81bcfc76c6035f2d285b7bd5bceaa53d80"}
LICENSE={"bytes":1244,"sha256":"777ae4c199f0c96c3c28f2dde9229d68fa90266852724d219849cd931cc951fb"}
README={"bytes":400,"sha256":"85c62fda141f37fe760e900cf587cef397fe5cbd15d37cd15ed677470403609f"}
ADAPTER={"bytes":9246,"sha256":"ba727514c77edb71956b94f0f204daf49cbd29a80b10c8d754097b7b0626b24a"}
DLL="lib/pg_variables.dll"
FUNCTIONS=[f"variable_{op}_{t}" for t in ("int","text","numeric","timestamp","timestamptz","date","jsonb","any","array") for op in ("get","set")]+["get_packages_and_variables","get_packages_stats","package_exists","remove_package","remove_packages","remove_variable","variable_delete","variable_exists","variable_insert","variable_select","variable_select_by_value","variable_select_by_values","variable_update"]
EXPORTS=sorted(set(["Pg_magic_func","_PG_init","_PG_fini"]+[x for f in FUNCTIONS for x in (f,"pg_finfo_"+f)]))
REPLACEMENTS={
 "pg_variables.c":[("(*context->methods->stats) (context, NULL, NULL, &totals);","(*context->methods->stats) (context, NULL, NULL, &totals, false);"),("AssertArg(MemoryContextIsValid(context));","Assert(MemoryContextIsValid(context));")],
 "pg_variables_record.c":[('#include "access/tuptoaster.h"','#include "access/heaptoast.h"')]
}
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
    need(slot in SLOTS,"EXACT_REVIEWED_VARIABLES_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_VARIABLES_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_VARIABLES{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"VARIABLES_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][133+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pg_variables/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_VARIABLES_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_VARIABLES_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pg-variables-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_VARIABLES_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[15,16,17,18]
        and m["adapter"]=={"path":"adapter.ps1"} and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]},
        "EXACT_VARIABLES_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER and len(EXPORTS)==65 and m["packaging"]["sqlVersion"]=="1.2","EXACT_VARIABLES_ADAPTER_AND_SQL_RECIPE")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
       "README.md":{"origin":"packaging",**fact(local(d/"README.md"))}}
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE and {k:notice["README.md"][k] for k in README}==README,"EXACT_VARIABLES_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.variables.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_VARIABLES_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_VARIABLES_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
SQL_PARTS=["pg_variables--1.0.sql","pg_variables--1.0--1.1.sql","pg_variables--1.1--1.2.sql"]
CONTROL="share/extension/pg_variables.control"
GENERATED="share/extension/pg_variables--1.2.sql"
INSTALL=[DLL,CONTROL,GENERATED]
def exact_adapter_postimage(name,raw):
    need(name in REPLACEMENTS,"VARIABLES_EXACT_TRANSLATION_UNIT")
    text=raw.decode("utf-8-sig")
    for old,new in REPLACEMENTS[name]:
        need(text.count(old)==1,"VARIABLES_EXACT_ADAPTER_SOURCE_REPLACEMENT")
        text=text.replace(old,new)
    return text.encode("utf-8")
def package_source_facts(root,up,roster,slot):
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"VARIABLES_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"VARIABLES_ACTUAL_GIT_MEMBER_BYTES")
        return raw
    sources={n:observed(n) for n in REPLACEMENTS}
    needs=[observed(n) for n in SQL_PARTS]
    generated="\n".join(x.decode("utf-8-sig") for x in needs).encode("utf-8")
    need(generated,"VARIABLES_GENERATED_SQL_NONEMPTY")
    need(observed("LICENSE")==local(d/"licenses/LICENSE") and LICENSE==fact(local(d/"licenses/LICENSE")),"VARIABLES_UPSTREAM_LICENSE")
    docs={"LICENSE":LICENSE,"UPSTREAM-README.md":fact(observed("README.md")),"PGEXTWIN-README.md":README}
    return {"sourceTranslationUnitsBefore":{n:fact(v) for n,v in sources.items()},
       "expectedAdapterSourceAfter":{n:fact(exact_adapter_postimage(n,v)) for n,v in sources.items()},
       "sqlInputParts":{n:fact(v) for n,v in zip(SQL_PARTS,needs)},"noticeMembers":docs,
       "installSqlControl":{CONTROL:fact(observed("pg_variables.control")),GENERATED:fact(generated)}}
def sdk_before(pgroot,slot):
    route(slot);p=pathlib.Path(pgroot)
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in INSTALL),"VARIABLES_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledVariablesBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
def acquire_source(root,work,prior,slot,git):
    r=route(slot);source_reference(root,prior,slot)
    up=pathlib.Path(work)/"upstream";up.mkdir(exist_ok=False)
    git(up,"init","--quiet")
    git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",r["source_url"],r["source_commit"],timeout=180)
    git(up,"checkout","--quiet","--detach",r["source_commit"])
    tree,roster=b.verify_git_tree(up,r["source_commit"],git)
    facts=package_source_facts(root,up,roster,slot)
    return up,{"status":"ACTUAL_PINNED_GIT_TREE_CHECKOUT_MATCH","actualGitCheckoutVerified":True,
       "actualCommit":r["source_commit"],"actualTree":tree,"matchedSourceFiles":len(roster),"sourceRosterSha256":sha(canon(roster)),
       "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":facts,"candidateAdapter":ADAPTER,"formalBindingCount":0}
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before,upstream):
    r=route(slot);manifest(root);s=readback["stage"];result=readback["result"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot
         and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
         and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],
         "ACTUAL_VARIABLES_UNSIGNED_DIAGNOSTIC_IDENTITY")
    # Existing dedicated driver has succeeded and bound exact stage/SDK.
    # Independently join the actual installed owned DLL to the actual new ZIP.
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    observed_post={n:fact(local(pathlib.Path(upstream)/n)) for n in REPLACEMENTS}
    need(observed_post==facts["expectedAdapterSourceAfter"],"VARIABLES_ACTUAL_ADAPTER_SOURCE_POSTIMAGE")
    need(before["noInstalledVariablesBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "VARIABLES_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    installed={n:local(p/n) for n in INSTALL}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"VARIABLES_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(INSTALL),"VARIABLES_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in INSTALL}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "VARIABLES_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in EXPORTS),"VARIABLES_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_VARIABLES_NATIVE_GENERATED_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":EXPORTS,
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualPostgresImportLibrary":before["postgresImportLibrary"],"candidateAdapter":ADAPTER,
       "actualSourceBefore":facts["sourceTranslationUnitsBefore"],"actualAdapterSourceAfter":observed_post,"actualSqlInputParts":facts["sqlInputParts"],
       "actualGeneratedSql":fact(packaged[GENERATED]),"verifiedInstallMemberCount":3,"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "generationComparisonClaimed":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
