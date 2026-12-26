#!/usr/bin/env python3
"""Five exact ordinary pgsentinel BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pgsentinel"
SLOTS=tuple(EXT+"|"+str(n) for n in (16,17,18,19))
UPSTREAM={"repository":"pgsentinel/pgsentinel","ref":"v1.5.2","version":"1.5.2","commit":"145e73f738821b1fe36575c728635dd7aba26a6a"}
URL="https://github.com/pgsentinel/pgsentinel.git"
MANIFEST={"bytes":4276,"sha256":"e6e9e48a8fb0d65221c12a10e899e0d0a06b7565eaf711c500709935f9f77d3b"}
LICENSE={"bytes":923,"sha256":"a2fbd75cd672aaaabeb1979506c1c166a3910edb45348c9938c26ed31e8a9138"}
SOURCE_COPYRIGHT={"bytes":349,"sha256":"0ca999909435303359256886c1ad3035bb425981ea854b00d853d370af195f6c"}
README={"bytes":210,"sha256":"d56aac261ed7cda4c89fca7f3497c107eef56480fc8ddb1c7ba2d5078bee86dd"}
ADAPTER={"bytes":2783,"sha256":"0a8b9052c7b069472cd8002237505b6e9c61dd5448f9dabfe612e2fc33784d00"}
INPUTS={"bytes":725,"sha256":"4db86a523f1ecee8fe297b799b5c610b9e6105155efafb61048e0b55c5845670"}
DLL="lib/pgsentinel.dll"
SDK={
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
    need(slot in SLOTS,"EXACT_REVIEWED_PGSENTINEL_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PGSENTINEL_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PGSENTINEL{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PGSENTINEL_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][173+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pgsentinel/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PGSENTINEL_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PGSENTINEL_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pgsentinel-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PGSENTINEL_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[16,17,18,19]
        and m["adapter"]=={"path":"adapter.ps1"} and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"},{"origin":"packaging","repositoryPath":"licenses/SOURCE-COPYRIGHT","sha256":SOURCE_COPYRIGHT["sha256"]}]},
        "EXACT_PGSENTINEL_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER and fact(local(d/"build-inputs.json"))==INPUTS,"EXACT_PGSENTINEL_NATIVE_ADAPTER_AND_INPUTS")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
       "licenses/SOURCE-COPYRIGHT":{"origin":"packaging",**fact(local(d/"licenses/SOURCE-COPYRIGHT"))},
       "README.md":{"origin":"packaging",**fact(local(d/"README.md"))}}
    for n,value in (("licenses/LICENSE",LICENSE),("licenses/SOURCE-COPYRIGHT",SOURCE_COPYRIGHT),("README.md",README)):
        need({k:notice[n][k] for k in value}==value,"EXACT_PGSENTINEL_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pgsentinel.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidateBuildInputs":INPUTS,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PGSENTINEL_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PGSENTINEL_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
CONTROL="share/extension/pgsentinel.control"
UNITS=("src/get_parsedinfo.c","src/pgsentinel.c")
LIBS=("lib/postgres.lib",)
SQL=("pgsentinel--1.0--1.3.1.sql","pgsentinel--1.0.sql","pgsentinel--1.3.1--1.4.0.sql","pgsentinel--1.4.0--1.4.1.sql",
    "pgsentinel--1.4.1--1.5.0.sql","pgsentinel--1.5.0--1.5.1.sql","pgsentinel--1.5.1--1.5.2.sql")
def required_exports(spec):
    # Use exactly the existing v2 PG16–19 adapter's fixed recipe, not PG15 v1
    # or an inferred source export inventory.
    ex=spec["exports"]
    need(spec["name"]==EXT and spec["translationUnits"]==list(UNITS) and spec["localIncludeDirs"]==["src"]
         and spec["targetLibraries"]==["postgres.lib"] and len(ex)==len(set(ex))==12 and len(spec["sqlBindings"])==4
         and all(n in ex and "pg_finfo_"+n in ex for n in spec["sqlBindings"]),"PGSENTINEL_EXISTING_FIXED_EXPORT_SPEC")
    return sorted(ex)
def package_source_facts(root,up,roster,slot):
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"PGSENTINEL_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PGSENTINEL_ACTUAL_GIT_MEMBER_BYTES")
        return raw
    need(observed("LICENSE")==local(d/"licenses/LICENSE") and fact(observed("LICENSE"))==LICENSE,"PGSENTINEL_UPSTREAM_LICENSE")
    docs={"LICENSE":LICENSE,"LICENSES/SOURCE-COPYRIGHT":SOURCE_COPYRIGHT,"PGEXTWIN-README.md":README,"UPSTREAM-README.md":fact(observed("README.md"))}
    units={n:observed(n) for n in UNITS}
    control=observed("src/pgsentinel.control").decode("utf-8-sig")
    need(re.search(r"(?m)^default_version\s*=\s*'1\.5\.2'\s*$",control),"PGSENTINEL_EXISTING_CONTROL_VERSION")
    sql={CONTROL:fact(observed("src/pgsentinel.control")),**{"share/extension/"+n:fact(observed("src/"+n)) for n in SQL}}
    return {"sourceTranslationUnits":{n:fact(v) for n,v in units.items()},"requiredExports":required_exports(parse(local(d/"build-inputs.json"))),"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"PGSENTINEL_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledPgsentinelBeforeBuild":True,"targetImportLibraries":{n:fact(local(p/n)) for n in LIBS}}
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
       "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":facts,"candidateAdapter":ADAPTER,"candidateBuildInputs":INPUTS,"formalBindingCount":0}
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before,upstream):
    r=route(slot);manifest(root);s=readback["stage"];result=readback["result"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot
         and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
         and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],
         "ACTUAL_PGSENTINEL_UNSIGNED_DIAGNOSTIC_IDENTITY")
    # Existing dedicated driver has succeeded and bound exact stage/SDK.
    # Independently join the actual installed owned DLL to the actual new ZIP.
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    observed_post={n:fact(local(pathlib.Path(upstream)/n)) for n in UNITS}
    need(observed_post==facts["sourceTranslationUnits"],"PGSENTINEL_ACTUAL_SOURCE_TRANSLATION_UNITS_UNCHANGED")
    need(before["noInstalledPgsentinelBeforeBuild"] is True and before["targetImportLibraries"]=={n:fact(local(p/n)) for n in LIBS},
         "PGSENTINEL_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PGSENTINEL_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"PGSENTINEL_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "PGSENTINEL_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"PGSENTINEL_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_PGSENTINEL_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualTargetImportLibraries":before["targetImportLibraries"],"candidateAdapter":ADAPTER,
       "actualSourceTranslationUnits":observed_post,
       "verifiedInstallMemberCount":9,"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "generationComparisonClaimed":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
