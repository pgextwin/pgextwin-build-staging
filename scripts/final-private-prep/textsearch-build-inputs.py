#!/usr/bin/env python3
"""Three exact ordinary pg_textsearch BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pg_textsearch"
SLOTS=tuple(EXT+"|"+str(n) for n in (17,18,19))
UPSTREAM={"repository":"timescale/pg_textsearch","ref":"v1.6.1","version":"1.6.1","commit":"857aa8e74cee744a7893a19d67281517011c64f8"}
URL="https://github.com/timescale/pg_textsearch.git"
MANIFEST={"bytes":3418,"sha256":"33f3696939d35b49c679a9895699aa29e2c7135075a379f75150afd6161b01b6"}
LICENSE={"bytes":910,"sha256":"d33de21a123ce25b41722a5d10750984cb9c844c4d9b01add9e1b31f3ff452e5"}
NOTICE={"bytes":646,"sha256":"ff70cf4336c579957368a71c6b6b66ee8954011deef2b3d2c7a11f931080851d"}
README={"bytes":396,"sha256":"85be0cc927477b291cfa01fca93db12f0320b0a00a8b2a0c95ae1b0abb106fae"}
ADAPTER={"bytes":11978,"sha256":"16ef8d6b92df68161ec8deaea605195fa8797ae5dbeec3f1a86525b0730dcf39"}
DLL="lib/pg_textsearch.dll"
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
    need(slot in SLOTS,"EXACT_REVIEWED_TEXTSEARCH_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_TEXTSEARCH_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_TEXTSEARCH{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"TEXTSEARCH_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][125+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pg_textsearch/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_TEXTSEARCH_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_TEXTSEARCH_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pg-textsearch-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_TEXTSEARCH_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[17,18,19]
        and m["adapter"]=={"path":"adapter.ps1"} and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"},{"repositoryPath":"licenses/NOTICE","upstreamPath":"NOTICE"}]},
        "EXACT_TEXTSEARCH_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_TEXTSEARCH_NATIVE_ADAPTER")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
       "licenses/NOTICE":{"origin":"upstream",**fact(local(d/"licenses/NOTICE"))},
       "README.md":{"origin":"packaging",**fact(local(d/"README.md"))}}
    for n,value in (("licenses/LICENSE",LICENSE),("licenses/NOTICE",NOTICE),("README.md",README)):
        need({k:notice[n][k] for k in value}==value,"EXACT_TEXTSEARCH_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.textsearch.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_TEXTSEARCH_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_TEXTSEARCH_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
CONTROL="share/extension/pg_textsearch.control"
INSTALLSQL="sql/pg_textsearch--1.6.1.sql"
def makefile_values(raw,name):
    # Existing adapter Get-MakefileVariable: one assignment, joined
    # backslash-continuation lines, literal whitespace-delimited values.
    lines=re.split(r"\r\n|\r|\n",raw.decode("utf-8-sig"))
    indices=[i for i,l in enumerate(lines) if re.match(r"^\s*"+re.escape(name)+r"\s*[:+?]?=",l,re.I)]
    need(len(indices)==1,"TEXTSEARCH_EXACT_MAKEFILE_ASSIGNMENT")
    buf=[]
    for l in lines[indices[0]:]:
        buf.append(re.sub(r"\\\s*$","",l))
        if not l.rstrip().endswith("\\"):break
    vals=re.sub(r"^\s*"+re.escape(name)+r"\s*=\s*",""," ".join(buf),flags=re.I).split()
    need(vals,"TEXTSEARCH_NONEMPTY_MAKEFILE_VALUES")
    return vals
def package_source_facts(root,up,roster,slot):
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"TEXTSEARCH_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"TEXTSEARCH_ACTUAL_GIT_MEMBER_BYTES")
        return raw
    make=observed("Makefile")
    objs=makefile_values(make,"OBJS")
    need(all(n.endswith(".o") for n in objs),"TEXTSEARCH_MAKEFILE_OBJECTS")
    units={n[:-2]+".c":fact(observed(n[:-2]+".c")) for n in objs}
    need(len(units)==len(objs) and "src/layout_check.c" in units,"TEXTSEARCH_LAYOUT_CHECK_SOURCE")
    data=makefile_values(make,"DATA");wanted={"Pg_magic_func","_PG_init","tp_parallel_build_worker_main"}
    sql_data={}
    for n in data:
        raw=observed(n);sql_data[n]=fact(raw);t=raw.decode("utf-8-sig")
        bindings=re.findall(r"MODULE_PATHNAME'\s*,\s*'([A-Za-z0-9_]+)'",t)
        need(t.count("MODULE_PATHNAME")==len(bindings),"TEXTSEARCH_EXPLICIT_SQL_EXPORT_BINDINGS")
        wanted.update(bindings)
    migrations=sorted(n for n in roster if re.fullmatch(r"sql/pg_textsearch--[^/]+--[^/]+\.sql",n))
    need(len(migrations)==24,"TEXTSEARCH_DECLARED_UPGRADE_SQL_COUNT")
    sql={"share/extension/"+pathlib.PurePosixPath(n).name:fact(observed(n)) for n in [INSTALLSQL]+migrations}
    sql[CONTROL]=fact(observed("pg_textsearch.control"))
    need(fact(observed("LICENSE"))==LICENSE and fact(observed("NOTICE"))==NOTICE and
         observed("LICENSE")==local(d/"licenses/LICENSE") and observed("NOTICE")==local(d/"licenses/NOTICE"),"TEXTSEARCH_UPSTREAM_LICENSE_NOTICE")
    docs={"LICENSE":LICENSE,"NOTICE":NOTICE,"UPSTREAM-README.md":fact(observed("README.md")),"PGEXTWIN-README.md":README}
    return {"makefile":fact(make),"translationUnits":units,"makefileData":sql_data,"requiredExports":sorted(wanted),"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"TEXTSEARCH_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledTextsearchBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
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
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before):
    r=route(slot);manifest(root);s=readback["stage"];result=readback["result"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot
         and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
         and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],
         "ACTUAL_TEXTSEARCH_UNSIGNED_DIAGNOSTIC_IDENTITY")
    # Existing dedicated driver has succeeded and bound exact stage/SDK.
    # Independently join the actual installed owned DLL to the actual new ZIP.
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    need(before["noInstalledTextsearchBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "TEXTSEARCH_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"TEXTSEARCH_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"TEXTSEARCH_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "TEXTSEARCH_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"TEXTSEARCH_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_TEXTSEARCH_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualPostgresImportLibrary":before["postgresImportLibrary"],"candidateAdapter":ADAPTER,
       "actualMakefile":facts["makefile"],"actualTranslationUnits":facts["translationUnits"],"actualMakefileData":facts["makefileData"],
       "verifiedInstallMemberCount":27,"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "generationComparisonClaimed":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
