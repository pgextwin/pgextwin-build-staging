#!/usr/bin/env python3
"""Five exact ordinary duckdb_fdw BUILD_COMPARE routes (PG15-19) using existing private intake.
No other ordinary slots, unpinned runtime GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="duckdb_fdw"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"alitrack/duckdb_fdw","ref":"v2.0.2","version":"2.0.2","commit":"4c444d19f80eace50bc09fa3ec766e8ca2cf667d"}
URL="https://github.com/alitrack/duckdb_fdw.git"
DUCKDB_RUNTIME={
 "tag":"v2.0.1",
 "asset":"duckdb-shared-libs-windows-amd64.tar.gz",
 "url":"https://github.com/duckdb/duckdb/releases/download/v2.0.1/duckdb-shared-libs-windows-amd64.tar.gz",
 "sha256":"d51f23831423b82418ee1d5bae324484f9fbe4a2c2424fa5b6be3392453c62ce",
}
SQL_VERSION="2.0.2"
SQL_COUNT=11
REQUIRED_SQL=("duckdb_fdw--1.0.0.sql","duckdb_fdw--2.0.1--2.0.2.sql","duckdb_fdw--2.0.2.sql")
MANIFEST={"bytes":3728,"sha256":"b641895f36e39eb4234ba21068f6b86317529d2057312353d77ead7d8f7e04a7"}
ADAPTER={"bytes":9675,"sha256":"ec05fcaf3f0bb2978133056594afc1bd5ba608e328cb50c9fb921db220d9bb4e"}
LICENSE={"bytes":1067,"sha256":"8e5677216194baf8c7e9089dae6df93d261bcef0319a2d74354599da93afac03"}
LICENSE_DUCKDB={"bytes":1072,"sha256":"075c33400ffcb0c586dd106a029d3e733e9da3693f8fcb9cebfc651c8a2f14e3"}
PGEXTWIN_README={"bytes":397,"sha256":"a7825021e0f237e19b8f43af053db56dbcde72dc991d40a28876d04d09def803"}
PATCHES={
 "patches/pg19-compat.patch":{"bytes":314,"sha256":"0cd8694e8253982a74f0fa3037e7205b4f46af5ebf5617a40e482bfdb08de0e2"},
 "patches/win32-delayload-duckdb.patch":{"bytes":1292,"sha256":"8261ea4c9113735a61aea81036bfb745973c2acaca2d38700fb5381bb891f152"},
 "patches/win32-pgdllexport.patch":{"bytes":1652,"sha256":"cb0b45a33b5af58145b43ba3fca9ef5f86754912d6a50f6821952f1fa40c1145"},
}
DLL="lib/duckdb_fdw.dll"
RUNTIME_DLL="lib/duckdb.dll"
DLLS=(DLL,RUNTIME_DLL)
CONTROL="share/extension/duckdb_fdw.control"
SOURCES=("connection.c","option.c","deparse.c","duckdb_fdw.c","import.c","sql_utils.c","runtime_guard.c")
AUDITED_FUNCS=(
 "duckdb_fdw_handler","duckdb_fdw_validator","duckdb_fdw_version",
 "duckdb_fdw_runtime_compatibility_status","duckdb_fdw_runtime_fingerprint",
 "duckdb_fdw_preflight","duckdb_execute","duckdb_create_s3_secret",
)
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
    need(slot in SLOTS,"EXACT_REVIEWED_DUCKDB_FDW_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_DUCKDB_FDW_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_DUCKDB_FDW{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"DUCKDB_FDW_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][10+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/duckdb_fdw/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_DUCKDB_FDW_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_DUCKDB_FDW_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-duckdb-fdw-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_DUCKDB_FDW_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"}
        and m["postgresql"]["majors"]==[15,16,17,18,19] and m["adapter"]=={"path":"adapter.ps1"}
        and m["packaging"].get("sqlVersion")==SQL_VERSION
        and m["license"]=={"verifyAgainstUpstream":True,"files":[
            {"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"},
            {"repositoryPath":"licenses/LICENSE-duckdb","origin":"packaging","sha256":LICENSE_DUCKDB["sha256"]},
        ]},
        "EXACT_DUCKDB_FDW_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_DUCKDB_FDW_NATIVE_ADAPTER")
    need(fact(local(d/"README.md"))==PGEXTWIN_README,"EXACT_DUCKDB_FDW_PACKAGING_README")
    for rel,exp in PATCHES.items():
        need(fact(local(d/rel))==exp,"EXACT_DUCKDB_FDW_PATCHES")
    notice={
        "licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
        "licenses/LICENSE-duckdb":{"origin":"packaging",**fact(local(d/"licenses/LICENSE-duckdb"))},
    }
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE,"EXACT_DUCKDB_FDW_CANDIDATE_LICENSE")
    need({k:notice["licenses/LICENSE-duckdb"][k] for k in LICENSE_DUCKDB}==LICENSE_DUCKDB,"EXACT_DUCKDB_FDW_CANDIDATE_RUNTIME_LICENSE")
    return d,m,notice
def extra_approved(a):
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.duckdb_fdw.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidatePatches":PATCHES,"pinnedDuckdbRuntime":DUCKDB_RUNTIME,
       "actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_DUCKDB_FDW_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_DUCKDB_FDW_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def package_source_facts(root,up,roster,slot):
    route(slot);d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"DUCKDB_FDW_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"DUCKDB_FDW_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    tus={}; funcs=[]
    for name in SOURCES:
        s_raw,s_fact=observed(name)
        tus[name]=s_fact
        s_text=s_raw.decode("utf-8-sig")
        funcs.extend(re.findall(r"\bPG_FUNCTION_INFO_V1\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",s_text))
        if name=="duckdb_fdw.c":
            need((re.search(r"\bPG_MODULE_MAGIC\b",s_text) or re.search(r"\bPG_MODULE_MAGIC_EXT\b",s_text))
                 and re.search(r"\b_PG_init\s*\(",s_text),"DUCKDB_FDW_MODULE_MAGIC_AND_INIT")
    need(len(funcs)==len(set(funcs)) and set(funcs)==set(AUDITED_FUNCS),"DUCKDB_FDW_AUDITED_EXPORTS")
    wanted={"Pg_magic_func","_PG_init"}
    for fn in AUDITED_FUNCS:
        wanted.add(fn);wanted.add("pg_finfo_"+fn)
    ctrl_raw,ctrl_fact=observed("duckdb_fdw.control")
    need(re.search(r"(?m)^default_version\s*=\s*'"+re.escape(SQL_VERSION)+r"'\s*$",ctrl_raw.decode("utf-8-sig")) is not None,"DUCKDB_FDW_CONTROL_VERSION")
    sql_files=sorted(k for k in roster if re.fullmatch(r"duckdb_fdw--[^/]+\.sql",k))
    need(len(sql_files)==SQL_COUNT and set(REQUIRED_SQL).issubset(sql_files),"DUCKDB_FDW_DECLARED_SQL_COUNT")
    sql={CONTROL:ctrl_fact}
    for name in sql_files:
        _,sf=observed(name)
        sql["share/extension/"+name]=sf
    lic_raw,lic_fact=observed("LICENSE")
    need(lic_fact==LICENSE and lic_raw==local(d/"licenses/LICENSE"),"DUCKDB_FDW_UPSTREAM_LICENSE")
    _,rm_fact=observed("README.md")
    docs={"LICENSE":LICENSE,"LICENSE-duckdb":LICENSE_DUCKDB,"UPSTREAM-README.md":rm_fact,"PGEXTWIN-README.md":PGEXTWIN_README}
    return {"translationUnits":tus,"requiredExports":sorted(wanted),"noticeMembers":docs,"installSqlControl":sql,"pinnedDuckdbRuntime":DUCKDB_RUNTIME}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=list(DLLS)+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"DUCKDB_FDW_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledDuckdbFdwBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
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
         "ACTUAL_DUCKDB_FDW_UNSIGNED_DIAGNOSTIC_IDENTITY")
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    need(before["noInstalledDuckdbFdwBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "DUCKDB_FDW_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=list(DLLS)+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"DUCKDB_FDW_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"DUCKDB_FDW_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "DUCKDB_FDW_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(set(exports)==set(facts["requiredExports"]) and all(exports[n] is True for n in facts["requiredExports"]),"DUCKDB_FDW_ACTUAL_EXACT_NATIVE_EXPORTS")
    rt_dll=packaged[RUNTIME_DLL];rt_exports=b.bigm_named_exports(rt_dll)
    need(len(rt_exports)>=1,"DUCKDB_FDW_ACTUAL_RUNTIME_DLL_EXPORTS")
    return {"status":"MATCH_DUCKDB_FDW_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualPackagedRuntimeDll":fact(rt_dll),
       "actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualPostgresImportLibrary":before["postgresImportLibrary"],"candidateAdapter":ADAPTER,"candidatePatches":PATCHES,
       "pinnedDuckdbRuntime":DUCKDB_RUNTIME,"actualTranslationUnits":facts["translationUnits"],
       "verifiedInstallMemberCount":len(install),"verifiedDocumentationMemberCount":len(notices),"actualRuntimeCertified":False,
       "sharedPreloadRequired":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
