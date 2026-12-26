#!/usr/bin/env python3
"""Five exact ordinary pgaudit BUILD_COMPARE routes (PG15-19) using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pgaudit"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
URL="https://github.com/pgaudit/pgaudit.git"
PER_PG={
 15:{"ref":"1.7.2","version":"1.7.2","commit":"aa1b7f37869564fb3a51d281ebd5666da940dcd5","sqlCount":3},
 16:{"ref":"16.2","version":"16.2","commit":"25c56a8c778e63f320bb0ff813197dbb7a0eb8fa","sqlCount":3},
 17:{"ref":"17.2","version":"17.2","commit":"0ba8e31123ee511850c78ab678de7f7706ba79dd","sqlCount":3},
 18:{"ref":"18.1","version":"18.1","commit":"91b7db030d44c1b5585f851de1923eeec1b2d625","sqlCount":2},
 19:{"ref":"19.0","version":"19.0","commit":"ee057ae20ec67997746aa10771d696c6406d7270","sqlCount":1},
}
MANIFEST={"bytes":5303,"sha256":"e90b711f5d9d415c602e335da1d270fd43a7e93a6035f68afe99911baca1cb4d"}
ADAPTER={"bytes":2861,"sha256":"d5dc93d0d402fe4db8205dd7536ea818a83baeaab8b57010b168cd036ad731c4"}
LICENSE={"bytes":171,"sha256":"c745a77476e6196a048f4d1e0c7bd75d3d59fcf2264427315a8aeb2f41fdf9e8"}
DLL="lib/pgaudit.dll"
CONTROL="share/extension/pgaudit.control"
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
    need(slot in SLOTS,"EXACT_REVIEWED_PGAUDIT_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PGAUDIT_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PGAUDIT{n}_SOURCE",
            "source_url":URL,"source_commit":PER_PG[n]["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n];pg_pin=PER_PG[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PGAUDIT_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][142+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==pg_pin["commit"] and x["ref"]==pg_pin["ref"]
         and x["manifest"]=="extensions/pgaudit/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PGAUDIT_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PGAUDIT_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pgaudit-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":pg_pin["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PGAUDIT_SELECTED_MANIFEST")
    m=parse(raw)
    expected_per_pg={str(k):{"ref":v["ref"],"version":v["version"],"commit":v["commit"]} for k,v in PER_PG.items()}
    need(m.get("name")==EXT and m.get("upstream")=={"repository":"pgaudit/pgaudit","perPostgresql":expected_per_pg}
        and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[15,16,17,18,19]
        and m["adapter"]=={"path":"adapter.ps1"}
        and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]},
        "EXACT_PGAUDIT_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_PGAUDIT_NATIVE_ADAPTER")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))}}
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE,"EXACT_PGAUDIT_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pgaudit.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PGAUDIT_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PGAUDIT_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def package_source_facts(root,up,roster,slot):
    r=route(slot);n=r["major"];pg_pin=PER_PG[n];d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"PGAUDIT_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PGAUDIT_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    src_raw,src_fact=observed("pgaudit.c")
    wanted={"Pg_magic_func","_PG_init"}
    wanted.update(re.findall(r"PG_FUNCTION_INFO_V1\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",src_raw.decode("utf-8-sig")))
    ctrl_raw,ctrl_fact=observed("pgaudit.control")
    need(re.search(r"default_version\s*=\s*'([^']+)'",ctrl_raw.decode("utf-8-sig")) is not None,"PGAUDIT_CONTROL_VERSION")
    sql_files=sorted(k for k in roster if re.fullmatch(r"pgaudit--[^/]+\.sql",k))
    need(len(sql_files)==pg_pin["sqlCount"],"PGAUDIT_DECLARED_SQL_COUNT")
    sql={CONTROL:ctrl_fact}
    for name in sql_files:
        _,sf=observed(name)
        sql["share/extension/"+name]=sf
    lic_raw,lic_fact=observed("LICENSE")
    need(lic_fact==LICENSE and lic_raw==local(d/"licenses/LICENSE"),"PGAUDIT_UPSTREAM_LICENSE")
    _,rm_fact=observed("README.md")
    docs={"LICENSE":LICENSE,"UPSTREAM-README.md":rm_fact}
    if "pgaudit.conf" in roster:
        _,cf=observed("pgaudit.conf")
        docs["UPSTREAM-pgaudit.conf"]=cf
    return {"translationUnits":{"pgaudit.c":src_fact},"requiredExports":sorted(wanted),"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"PGAUDIT_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledPgauditBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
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
         "ACTUAL_PGAUDIT_UNSIGNED_DIAGNOSTIC_IDENTITY")
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    need(before["noInstalledPgauditBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "PGAUDIT_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PGAUDIT_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"PGAUDIT_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "PGAUDIT_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"PGAUDIT_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_PGAUDIT_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualPostgresImportLibrary":before["postgresImportLibrary"],"candidateAdapter":ADAPTER,
       "actualTranslationUnits":facts["translationUnits"],
       "verifiedInstallMemberCount":len(install),"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "sharedPreloadRequired":True,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
