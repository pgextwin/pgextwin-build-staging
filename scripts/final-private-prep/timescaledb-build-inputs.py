#!/usr/bin/env python3
"""Three exact ordinary timescaledb BUILD_COMPARE routes (PG16-18, Apache-2.0 only) using existing private intake.
No other ordinary slots, TSL artifacts, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="timescaledb"
SLOTS=tuple(EXT+"|"+str(n) for n in (16,17,18))
UPSTREAM={"repository":"timescale/timescaledb","ref":"2.32.2","version":"2.32.2","commit":"7cd6caa4ba4916c2d22cade9c55fbef3035ee770"}
URL="https://github.com/timescale/timescaledb.git"
SQL_VERSION="2.32.2"
SQL_COUNT=79
REQUIRED_SQL=(
 "share/extension/timescaledb--2.32.2.sql",
 "share/extension/timescaledb--2.32.1--2.32.2.sql",
 "share/extension/timescaledb--2.9.0--2.32.2.sql",
)
MANIFEST={"bytes":4088,"sha256":"3d2f4c12ea4d53349ebc51be644cc3e2eeaf6492d668befa0c7175587c5c019e"}
ADAPTER={"bytes":12413,"sha256":"e868e0cf0b2af4cc189abfefef4c68649dcce98ca524e68e6dfeffa072865e67"}
LICENSE={"bytes":10174,"sha256":"0d542e0c8804e39aa7f37eb00da5a762149dc682d7829451287e11b938e94594"}
NOTICE={"bytes":2468,"sha256":"662ab6f419fbb458ca8802ad8fc8da7b2a79d850f4d0b5194dab78accb581e04"}
PGEXTWIN_README={"bytes":393,"sha256":"06e8d338c747ce29c1734d157b283d34024e7b5c3dcf37f3b1370b84ee66457a"}
LOADER_DLL="lib/timescaledb.dll"
VERSIONED_DLL="lib/timescaledb-2.32.2.dll"
DLLS=(LOADER_DLL,VERSIONED_DLL)
CONTROL="share/extension/timescaledb.control"
TSL_RE=re.compile(r"(?:^|[-_/])tsl(?:[-_.]|$)",re.IGNORECASE)
SDK={
 16:("16.16",378074150,21980,"0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96"),
 17:("17.12",386261230,22222,"a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08"),
 18:("18.7",389514203,22285,"c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347")}
def _load():
    s=importlib.util.spec_from_file_location("bridge_first_inputs",BASE/"bridge-first-inputs.py")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=_load()
need=b.need; fact=b.fact; sha=b.sha; local=b.local; canon=b.canon; parse=b.parse
def route(slot):
    need(slot in SLOTS,"EXACT_REVIEWED_TIMESCALEDB_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_TIMESCALEDB_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_TIMESCALEDB{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"TIMESCALEDB_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][231+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/timescaledb/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_TIMESCALEDB_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_TIMESCALEDB_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-timescaledb-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_TIMESCALEDB_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"}
        and m["postgresql"]["majors"]==[16,17,18] and m["adapter"]=={"path":"adapter.ps1"}
        and m["packaging"].get("sqlVersion")==SQL_VERSION
        and m["license"]=={"verifyAgainstUpstream":True,"files":[
            {"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE-APACHE"},
            {"repositoryPath":"licenses/NOTICE","upstreamPath":"NOTICE"},
        ]},
        "EXACT_TIMESCALEDB_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_TIMESCALEDB_NATIVE_ADAPTER")
    need(fact(local(d/"README.md"))==PGEXTWIN_README,"EXACT_TIMESCALEDB_PACKAGING_README")
    notice={
        "licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
        "licenses/NOTICE":{"origin":"upstream",**fact(local(d/"licenses/NOTICE"))},
    }
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE,"EXACT_TIMESCALEDB_CANDIDATE_LICENSE")
    need({k:notice["licenses/NOTICE"][k] for k in NOTICE}==NOTICE,"EXACT_TIMESCALEDB_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.timescaledb.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_TIMESCALEDB_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_TIMESCALEDB_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def package_source_facts(root,up,roster,slot):
    route(slot);d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"TIMESCALEDB_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"TIMESCALEDB_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    _,cm_fact=observed("CMakeLists.txt")
    lic_raw,lic_fact=observed("LICENSE-APACHE")
    need(lic_fact==LICENSE and lic_raw==local(d/"licenses/LICENSE"),"TIMESCALEDB_UPSTREAM_LICENSE")
    not_raw,not_fact=observed("NOTICE")
    need(not_fact==NOTICE and not_raw==local(d/"licenses/NOTICE"),"TIMESCALEDB_UPSTREAM_NOTICE")
    _,rm_fact=observed("README.md")
    docs={"LICENSE":LICENSE,"NOTICE":NOTICE,"UPSTREAM-README.md":rm_fact,"PGEXTWIN-README.md":PGEXTWIN_README}
    return {"cmakeRoot":cm_fact,"apacheOnlyRequired":True,"expectedSqlCount":SQL_COUNT,
            "requiredSqlMembers":list(REQUIRED_SQL),"noticeMembers":docs}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot)
    for n in list(DLLS)+[CONTROL]:
        need(not (p/n).exists() and not (p/n).is_symlink(),"TIMESCALEDB_NO_PREEXISTING_OWN_INSTALL")
    ext_dir=p/"share/extension"
    if ext_dir.is_dir():
        need(not any(ext_dir.glob("timescaledb--*.sql")),"TIMESCALEDB_NO_PREEXISTING_SQL")
    lib_dir=p/"lib"
    if lib_dir.is_dir():
        need(not any(TSL_RE.search(x.name) for x in lib_dir.iterdir()),"TIMESCALEDB_NO_PREEXISTING_TSL")
    return {"noInstalledTimescaledbBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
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
         "ACTUAL_TIMESCALEDB_UNSIGNED_DIAGNOSTIC_IDENTITY")
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];p=pathlib.Path(pgroot)
    need(before["noInstalledTimescaledbBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "TIMESCALEDB_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"TIMESCALEDB_ACTUAL_ZIP_CRC")
        need(not any(TSL_RE.search(n) for n in names),"TIMESCALEDB_ZERO_TSL_ARTIFACTS")
        payload_names=set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}
        need(set(expected).issubset(payload_names),"TIMESCALEDB_DOCUMENTATION_MEMBERS_REQUIRED")
        install_names=sorted(payload_names-set(expected))
        sql_names=[n for n in install_names if re.fullmatch(r"share/extension/timescaledb--[^/]+\.sql",n)]
        need(len(sql_names)==SQL_COUNT and set(REQUIRED_SQL).issubset(sql_names),"TIMESCALEDB_GENERATED_SQL_COUNT_AND_REQUIRED")
        need(set(install_names)==set(DLLS)|{CONTROL}|set(sql_names),"TIMESCALEDB_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install_names}
    need(notices==expected,"TIMESCALEDB_ACTUAL_NOTICE_BYTES")
    ctrl_text=packaged[CONTROL].decode("utf-8-sig")
    need(re.search(r"(?m)^\s*default_version\s*=\s*'"+re.escape(SQL_VERSION)+r"'\s*$",ctrl_text) is not None
         and re.search(r"(?m)^\s*module_pathname\s*=\s*'\$libdir/timescaledb-"+re.escape(UPSTREAM["version"])+r"'\s*$",ctrl_text) is not None,
         "TIMESCALEDB_CONTROL_IDENTITY")
    need(all(len(packaged[n])>0 for n in sql_names),"TIMESCALEDB_NONEMPTY_SQL")
    installed={n:local(p/n) for n in install_names}
    need(installed==packaged,"TIMESCALEDB_ACTUAL_OWNED_INSTALL_BYTES")
    lib_dir=p/"lib"
    need(not any(TSL_RE.search(x.name) for x in lib_dir.iterdir()),"TIMESCALEDB_ZERO_INSTALLED_TSL")
    dll_exports={}
    for dll_name in DLLS:
        ex=b.bigm_named_exports(packaged[dll_name])
        need(ex.get("Pg_magic_func") is True,"TIMESCALEDB_DLL_PG_MAGIC_EXPORT")
        dll_exports[dll_name]=len(ex)
    return {"status":"MATCH_TIMESCALEDB_APACHE_ONLY_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDlls":{n:fact(packaged[n]) for n in DLLS},"actualNamedExportCounts":dll_exports,
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","apacheOnlyEnforced":True,"tslArtifactCount":0,
       "verifiedDocumentationMembers":notices,"actualPostgresImportLibrary":before["postgresImportLibrary"],
       "candidateAdapter":ADAPTER,"verifiedInstallMemberCount":len(install_names),"verifiedSqlMemberCount":len(sql_names),
       "verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "sharedPreloadRequired":True,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
