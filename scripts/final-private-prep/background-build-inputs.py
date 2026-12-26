#!/usr/bin/env python3
"""Five exact ordinary pg_background BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pg_background"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"vibhorkum/pg_background","ref":"v2.0.5","version":"2.0.5","commit":"989b0b453a7c8d98ed07f6bc7baf95bc96bbee93"}
URL="https://github.com/vibhorkum/pg_background.git"
MANIFEST={"bytes":2554,"sha256":"8dd88b711c5e65348ae5f78e48192dbb7492a6fb26540777831676c527e0a049"}
LICENSE={"bytes":1072,"sha256":"25e64c90eb8221599e613b091d7dd0b0ee31898a0f6a46f8c560177807ee398b"}
README={"bytes":362,"sha256":"efd5a80cc7110ca0cadcc3662ee54f17e254bc127ae632cfa2d42909f6568e05"}
ADAPTER={"bytes":3456,"sha256":"ca4f2704bedfbf0af110ee33a204fbfe29cfca7e87fe1a067789b8f992ed0156"}
SPEC={"bytes":1931,"sha256":"d98ff09d89d2c51c895ba0024dd73012e6b10764aba0336d5dace0255e097386"}
DLL="lib/pg_background.dll"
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
    need(slot in SLOTS,"EXACT_REVIEWED_PG_BACKGROUND_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PG_BACKGROUND_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PG_BACKGROUND{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PG_BACKGROUND_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][45+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pg_background/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PG_BACKGROUND_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PG_BACKGROUND_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pg-background-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PG_BACKGROUND_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[15,16,17,18,19]
        and m["adapter"]=={"path":"adapter.ps1"} and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]},
        "EXACT_PG_BACKGROUND_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_PG_BACKGROUND_NATIVE_ADAPTER")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
       "README.md":{"origin":"packaging",**fact(local(d/"README.md"))}}
    for n,value in (("licenses/LICENSE",LICENSE),("README.md",README)):
        need({k:notice[n][k] for k in value}==value,"EXACT_PG_BACKGROUND_CANDIDATE_NOTICE")
    selected_spec(d)
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pg_background.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidateBuildInputs":SPEC,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PG_BACKGROUND_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PG_BACKGROUND_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
CONTROL="share/extension/pg_background.control"
SQL="share/extension/pg_background--2.0.sql"
UNITS=("src/pg_background.c","src/pg_background_worker.c")
HEADERS=("include/server/storage/proc.h","include/server/utils/guc.h")
def selected_spec(d):
    raw=local(pathlib.Path(d)/"build-inputs.json")
    need(fact(raw)==SPEC,"EXACT_PG_BACKGROUND_BUILD_INPUTS")
    s=parse(raw)
    need(s["name"]==EXT and tuple(s["translationUnits"])==UNITS and s["localIncludeDirs"]==["src","windows"] and s["targetLibraries"]==["postgres.lib"]
         and len(s["exports"])==35 and len(set(s["exports"]))==35 and len(s["sqlBindings"])==16
         and all(f in s["exports"] and "pg_finfo_"+f in s["exports"] for f in s["sqlBindings"]),
         "EXACT_PG_BACKGROUND_SELECTED_NATIVE_INPUT_ROSTER")
    return s
def install_sql_rules(m):
    sql={r["destination"]:r["path"] for r in m["packaging"]["files"] if r["source"]=="upstream" and "install" in r["targets"]}
    need(sql=={CONTROL:"pg_background.control",SQL:"extension/pg_background--2.0.sql"},"PG_BACKGROUND_EXACT_DECLARED_SQL_ROSTER")
    return sql
def package_source_facts(root,up,roster,slot):
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"PG_BACKGROUND_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PG_BACKGROUND_ACTUAL_GIT_MEMBER_BYTES")
        return raw
    need(observed("LICENSE")==local(d/"licenses/LICENSE") and fact(observed("LICENSE"))==LICENSE,"PG_BACKGROUND_UPSTREAM_LICENSE")
    docs={"LICENSE":LICENSE,"PGEXTWIN-README.md":README,"UPSTREAM-README.md":fact(observed("README.md")),"UPSTREAM-WINDOWS.md":fact(observed("windows/ReadMe.md"))}
    units={n:fact(observed(n)) for n in UNITS}
    sql={dest:fact(observed(src)) for dest,src in install_sql_rules(m).items()}
    return {"sourceTranslationUnits":units,"requiredExports":selected_spec(d)["exports"],"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"PG_BACKGROUND_NO_PREEXISTING_OWN_INSTALL")
    hdr={n:local(p/n) for n in HEADERS}
    need(re.search(r"(?m)^\s*extern\s+PGDLLIMPORT\s+int\s+StatementTimeout\s*;","\r\n".join(x.decode("utf-8-sig") for x in hdr.values())),"PG_BACKGROUND_EXISTING_IMPORTED_STATEMENT_TIMEOUT")
    return {"noInstalledPgBackgroundBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib")),"standardSdkHeaders":{n:fact(v) for n,v in hdr.items()}}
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
         "ACTUAL_PG_BACKGROUND_UNSIGNED_DIAGNOSTIC_IDENTITY")
    # Existing dedicated driver has succeeded and bound exact stage/SDK.
    # Independently join the actual installed owned DLL to the actual new ZIP.
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    observed_post={n:fact(local(pathlib.Path(upstream)/n)) for n in UNITS}
    need(observed_post==facts["sourceTranslationUnits"],"PG_BACKGROUND_ACTUAL_SOURCE_TRANSLATION_UNITS_UNCHANGED")
    need(before["noInstalledPgBackgroundBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib"))
         and before["standardSdkHeaders"]=={n:fact(local(p/n)) for n in HEADERS},
         "PG_BACKGROUND_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PG_BACKGROUND_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"PG_BACKGROUND_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "PG_BACKGROUND_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"PG_BACKGROUND_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_PG_BACKGROUND_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualPostgresImportLibrary":before["postgresImportLibrary"],"candidateAdapter":ADAPTER,
       "actualSourceTranslationUnits":observed_post,"actualStandardSdkHeaders":before["standardSdkHeaders"],"candidateBuildInputs":SPEC,
       "verifiedInstallMemberCount":3,"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "generationComparisonClaimed":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
