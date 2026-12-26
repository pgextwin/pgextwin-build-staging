#!/usr/bin/env python3
"""Five exact ordinary vector BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="vector"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"pgvector/pgvector","ref":"v1.0.0","version":"1.0.0","commit":"5ffa949c3f286ec8fe3b37ec4c17dd24d2522afc"}
URL="https://github.com/pgvector/pgvector.git"
MANIFEST={"bytes":3436,"sha256":"0445c43ec62dd3b62149872e3e251eaccf94f0ca7406e77f7a55d4dc4de326f9"}
LICENSE={"bytes":1104,"sha256":"6bba9ebeb73e27477463b05e5ef1bf303bccbddb3db9bbc95905d351604d6a87"}
README={"bytes":391,"sha256":"80aef17a1cac7622f1b198466c6d6bc7dd03b8de7f207069ed2ac869a06f0933"}
ADAPTER={"bytes":7145,"sha256":"af01519a434822578e03edaeee8b03b40a5f2f6d4b6e7919e25b0301a2f90bbc"}
DLL="lib/vector.dll"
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
    need(slot in SLOTS,"EXACT_REVIEWED_VECTOR_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_VECTOR_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_VECTOR{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"VECTOR_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][234+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/vector/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_VECTOR_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_VECTOR_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-vector-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_VECTOR_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[15,16,17,18,19]
        and m["adapter"]=={"path":"adapter.ps1"} and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]},
        "EXACT_VECTOR_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_VECTOR_NATIVE_ADAPTER")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
       "README.md":{"origin":"packaging",**fact(local(d/"README.md"))}}
    for n,value in (("licenses/LICENSE",LICENSE),("README.md",README)):
        need({k:notice[n][k] for k in value}==value,"EXACT_VECTOR_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.vector.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_VECTOR_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_VECTOR_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
CONTROL="share/extension/vector.control"
SQL="share/extension/vector--1.0.0.sql"
TEMPLATE="sql/vector.sql"
UNITS=tuple("src/"+n+".c" for n in ("bitutils","bitvec","halfutils","halfvec","hnsw","hnswbuild","hnswinsert","hnswscan","hnswutils","hnswvacuum","ivfbuild","ivfflat","ivfinsert","ivfkmeans","ivfscan","ivfutils","ivfvacuum","sparseutils","sparsevec","vector","vecutils"))
LIBS=("lib/postgres.lib",)
EXPLICIT=("Pg_magic_func","_PG_init","HnswParallelBuildMain","IvfflatParallelBuildMain")
def required_exports(units):
    names=set()
    for u in UNITS:
        t=units[u].decode("utf-8-sig")
        names.update(re.findall(r"\bPG_FUNCTION_INFO_V1\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",t))
    need(len(names)==105,"VECTOR_EXISTING_REQUIRED_SOURCE_FUNCTION_COUNT")
    module=units["src/vector.c"].decode("utf-8-sig")
    need(re.search(r"\bPG_MODULE_MAGIC(?:_EXT)?\b",module,re.I) and re.search(r"\b_PG_init\s*\(",module,re.I),"VECTOR_EXISTING_MODULE_MAGIC_INITIALIZER")
    return sorted(set(EXPLICIT)|{n for f in names for n in (f,"pg_finfo_"+f)})
def install_sql_rules(m,roster):
    r=next(x for x in m["packaging"]["files"] if x["path"]=="sql/vector--*--*.sql")
    upgrades=sorted(n for n in roster if re.fullmatch(r"sql/vector--[^/]+--[^/]+\.sql",n))
    need(len(upgrades)==r["expectedCount"]==42 and set(r["requiredMatches"]).issubset({pathlib.PurePosixPath(n).name for n in upgrades}),"VECTOR_EXACT_DECLARED_UPGRADE_SQL_ROSTER")
    # Preserve the existing adapter's literal copy of sql/vector.sql to
    # the selected build output; no source transformation or wildcard extras.
    return {CONTROL:"vector.control",SQL:TEMPLATE,**{"share/extension/"+pathlib.PurePosixPath(n).name:n for n in upgrades}}
def package_source_facts(root,up,roster,slot):
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"VECTOR_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"VECTOR_ACTUAL_GIT_MEMBER_BYTES")
        return raw
    need(observed("LICENSE")==local(d/"licenses/LICENSE") and fact(observed("LICENSE"))==LICENSE,"VECTOR_UPSTREAM_LICENSE")
    docs={"LICENSE":LICENSE,"PGEXTWIN-README.md":README,"UPSTREAM-README.md":fact(observed("README.md"))}
    units={n:observed(n) for n in UNITS}
    control=observed("vector.control").decode("utf-8-sig")
    need(re.search(r"(?m)^default_version\s*=\s*'1\.0\.0'\s*$",control)
        and re.search(r"(?m)^relocatable\s*=\s*true\s*$",control)
        and re.search(r"(?m)^module_pathname\s*=\s*'\$libdir/vector'\s*$",control),"VECTOR_EXISTING_CONTROL_FIELDS")
    sql={dest:fact(observed(src)) for dest,src in install_sql_rules(m,roster).items()}
    return {"sourceTranslationUnits":{n:fact(v) for n,v in units.items()},"requiredExports":required_exports(units),"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"VECTOR_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledVectorBeforeBuild":True,"targetImportLibraries":{n:fact(local(p/n)) for n in LIBS}}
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
         "ACTUAL_VECTOR_UNSIGNED_DIAGNOSTIC_IDENTITY")
    # Existing dedicated driver has succeeded and bound exact stage/SDK.
    # Independently join the actual installed owned DLL to the actual new ZIP.
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    observed_post={n:fact(local(pathlib.Path(upstream)/n)) for n in UNITS}
    need(observed_post==facts["sourceTranslationUnits"],"VECTOR_ACTUAL_SOURCE_TRANSLATION_UNITS_UNCHANGED")
    need(before["noInstalledVectorBeforeBuild"] is True and before["targetImportLibraries"]=={n:fact(local(p/n)) for n in LIBS},
         "VECTOR_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"VECTOR_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"VECTOR_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "VECTOR_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"VECTOR_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_VECTOR_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualTargetImportLibraries":before["targetImportLibraries"],"candidateAdapter":ADAPTER,
       "actualSourceTranslationUnits":observed_post,
       "verifiedInstallMemberCount":45,"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "generationComparisonClaimed":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
