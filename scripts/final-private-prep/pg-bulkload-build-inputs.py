#!/usr/bin/env python3
"""One exact ordinary pg_bulkload BUILD_COMPARE route (PG18) using existing private intake.
No other ordinary slots, unpinned tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, struct, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pg_bulkload"
SLOTS=("pg_bulkload|18",)
UPSTREAM={"repository":"ossc-db/pg_bulkload","ref":"VERSION3_1_23","version":"3.1.23","commit":"7e12cbee7afabf3a0fbdf12d62d6989e294d160e"}
URL="https://github.com/ossc-db/pg_bulkload.git"
SQL_VERSION="3.1.23"
MANIFEST={"bytes":2997,"sha256":"06977c41b91c6520e5b17d6158f7fa13681c811a1e192ed2c42140293add4614"}
ADAPTER={"bytes":29673,"sha256":"d8fc9f59a9d015ecbbdb19adbf8a8fa017c26564b342f5094f453334e5d7df59"}
BUILD_INPUTS={"bytes":932,"sha256":"6aea167828a838c4847b15216ba879151a4f3351a1461ddd19daf5a2042e7d31"}
PG_SOURCES={"bytes":191,"sha256":"fe59f3e6bda394ee1b83172966c676447ef11f567c4e45eac9a0162e0bf39fa4"}
PGEXTWIN_README={"bytes":203,"sha256":"20c203f815cf72ff805b9d1dca6c72a6cef8b30bf5fe2edfd50b4e7a069742fb"}
LICENSE={"bytes":1515,"sha256":"c3d00282974d88228bb78e6ca21efa15909310f074706e3e923d097b60b676e1"}
PG_COPYRIGHT={"bytes":1198,"sha256":"3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd"}
GENERATED_CONTROL={"bytes":187,"sha256":"7c63ffedf7c70f63766e90762abcef0e5a8d98e329c83dc733b86c871265bc82"}
GENERATED_SQL={"bytes":629,"sha256":"37ec18b5b2a159260eb49fb5c100a7388fcb933e9c1d8f534ca9ce855e6fa858"}
DLL="lib/pg_bulkload.dll"
CLI_EXE="bin/pg_bulkload.exe"
CONTROL="share/extension/pg_bulkload.control"
INSTALL_SQL="share/extension/pg_bulkload--3.1.23.sql"
REQUIRED_EXPORTS=("Pg_magic_func","pg_bulkload","pg_finfo_pg_bulkload")
CLIENT_UNITS=("bin/pg_bulkload.c","bin/recovery.c","bin/pgut/pgut.c","bin/pgut/pgut-fe.c","bin/pgut/pgut-list.c")
SERVER_UNITS=(
 "lib/binary.c","lib/logger.c","lib/parser_binary.c","lib/parser_csv.c","lib/parser_function.c",
 "lib/parser_tuple.c","lib/pg_btree.c","lib/pg_bulkload.c","lib/pg_strutil.c","lib/reader.c",
 "lib/source.c","lib/writer.c","lib/writer_binary.c","lib/writer_buffered.c","lib/writer_direct.c",
 "lib/writer_parallel.c","lib/pgut/pgut-be.c","lib/pgut/pgut-ipc.c","lib/pgut/pgut-pthread.c",
)
SDK={18:("18.7",389514203,22285,"c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347")}
def _load():
    s=importlib.util.spec_from_file_location("bridge_first_inputs",BASE/"bridge-first-inputs.py")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=_load()
need=b.need; fact=b.fact; sha=b.sha; local=b.local; canon=b.canon; parse=b.parse
def route(slot):
    need(slot in SLOTS,"EXACT_REVIEWED_PG_BULKLOAD_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PG_BULKLOAD_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PG_BULKLOAD{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PG_BULKLOAD_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][250]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pg_bulkload/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PG_BULKLOAD_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PG_BULKLOAD_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pg-bulkload-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PG_BULKLOAD_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"}
        and m["postgresql"]["majors"]==[18] and m["adapter"]=={"path":"adapter.ps1"}
        and m["packaging"].get("sqlVersion")==SQL_VERSION
        and m["license"]=={"verifyAgainstUpstream":True,"files":[
            {"repositoryPath":"licenses/COPYRIGHT","upstreamPath":"COPYRIGHT"},
            {"repositoryPath":"licenses/POSTGRESQL-COPYRIGHT","origin":"packaging","sha256":PG_COPYRIGHT["sha256"]},
        ]},
        "EXACT_PG_BULKLOAD_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_PG_BULKLOAD_NATIVE_ADAPTER")
    need(fact(local(d/"build-inputs.json"))==BUILD_INPUTS,"EXACT_PG_BULKLOAD_BUILD_INPUTS")
    need(fact(local(d/"postgresql-sources.json"))==PG_SOURCES,"EXACT_PG_BULKLOAD_PG_SOURCES")
    need(fact(local(d/"README.md"))==PGEXTWIN_README,"EXACT_PG_BULKLOAD_PACKAGING_README")
    need(fact(local(d/"generated/pg_bulkload.control"))==GENERATED_CONTROL,"EXACT_PG_BULKLOAD_GENERATED_CONTROL")
    need(fact(local(d/"generated/pg_bulkload--3.1.23.sql"))==GENERATED_SQL,"EXACT_PG_BULKLOAD_GENERATED_SQL")
    notice={
        "licenses/COPYRIGHT":{"origin":"upstream",**fact(local(d/"licenses/COPYRIGHT"))},
        "licenses/POSTGRESQL-COPYRIGHT":{"origin":"packaging",**fact(local(d/"licenses/POSTGRESQL-COPYRIGHT"))},
    }
    need({k:notice["licenses/COPYRIGHT"][k] for k in LICENSE}==LICENSE,"EXACT_PG_BULKLOAD_CANDIDATE_LICENSE")
    need({k:notice["licenses/POSTGRESQL-COPYRIGHT"][k] for k in PG_COPYRIGHT}==PG_COPYRIGHT,"EXACT_PG_BULKLOAD_CANDIDATE_PG_COPYRIGHT")
    return d,m,notice
def extra_approved(a):
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pg_bulkload.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidateBuildInputs":BUILD_INPUTS,
       "candidatePgSources":PG_SOURCES,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PG_BULKLOAD_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PG_BULKLOAD_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def _check_amd64_pe_exe(raw):
    need(len(raw)>=0x100 and raw[0:2]==b"MZ","PG_BULKLOAD_CLI_MZ_HEADER")
    pe=struct.unpack_from("<I",raw,0x3C)[0]
    need(pe+24<=len(raw) and raw[pe:pe+4]==b"PE\0\0","PG_BULKLOAD_CLI_PE_HEADER")
    machine=struct.unpack_from("<H",raw,pe+4)[0]
    need(machine==0x8664,"PG_BULKLOAD_CLI_AMD64")
def package_source_facts(root,up,roster,slot):
    route(slot);d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"PG_BULKLOAD_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PG_BULKLOAD_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    tus={}
    for name in CLIENT_UNITS+SERVER_UNITS:
        s_raw,s_fact=observed(name)
        tus[name]=s_fact
        if name=="lib/pg_bulkload.c":
            s_text=s_raw.decode("utf-8-sig")
            need(re.search(r"\bPG_MODULE_MAGIC\b",s_text) and re.search(r"\bPG_FUNCTION_INFO_V1\s*\(\s*pg_bulkload\s*\)",s_text),"PG_BULKLOAD_MODULE_MAGIC_AND_FUNC")
    lic_raw,lic_fact=observed("COPYRIGHT")
    need(lic_fact==LICENSE and lic_raw==local(d/"licenses/COPYRIGHT"),"PG_BULKLOAD_UPSTREAM_LICENSE")
    _,rm_fact=observed("README.md")
    sql={CONTROL:GENERATED_CONTROL,INSTALL_SQL:GENERATED_SQL}
    docs={"LICENSE":LICENSE,"LICENSES/POSTGRESQL-COPYRIGHT":PG_COPYRIGHT,"UPSTREAM-README.md":rm_fact,"PGEXTWIN-README.md":PGEXTWIN_README}
    return {"translationUnits":tus,"requiredExports":list(REQUIRED_EXPORTS),"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL,CLI_EXE]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"PG_BULKLOAD_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledPgBulkloadBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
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
         "ACTUAL_PG_BULKLOAD_UNSIGNED_DIAGNOSTIC_IDENTITY")
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    need(before["noInstalledPgBulkloadBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "PG_BULKLOAD_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL,CLI_EXE]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PG_BULKLOAD_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"PG_BULKLOAD_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "PG_BULKLOAD_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(set(exports)==set(facts["requiredExports"]) and all(exports[n] is True for n in facts["requiredExports"]),"PG_BULKLOAD_ACTUAL_EXACT_NATIVE_EXPORTS")
    exe=packaged[CLI_EXE];_check_amd64_pe_exe(exe)
    return {"status":"MATCH_PG_BULKLOAD_NATIVE_CLI_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualPackagedCliExe":fact(exe),
       "actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualPostgresImportLibrary":before["postgresImportLibrary"],"candidateAdapter":ADAPTER,
       "actualTranslationUnits":facts["translationUnits"],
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
