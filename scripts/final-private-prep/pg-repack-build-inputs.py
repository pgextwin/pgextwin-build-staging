#!/usr/bin/env python3
"""Five exact ordinary pg_repack BUILD_COMPARE routes (PG15-19) using existing private intake.
No other ordinary slots, unpinned tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, struct, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pg_repack"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"reorg/pg_repack","ref":"ceda969343edc6884cb7e12af157b1e72eace3d5","version":"1.5.3","commit":"ceda969343edc6884cb7e12af157b1e72eace3d5"}
URL="https://github.com/reorg/pg_repack.git"
SQL_VERSION="1.5.3"
MANIFEST={"bytes":3188,"sha256":"1f43cf65e183cbef81158e1d3ce7a46db6a8cdc6369ad7c466ef55d784447fa2"}
ADAPTER={"bytes":27957,"sha256":"cb2981313e49afcf5c5e2bc2a51ae6906c135fd83bf63ded32ebf73bd877438c"}
PG_SOURCES={"bytes":949,"sha256":"dfc94adf620d3cdadcb6fd921271d7ad8bfc0bb0ca99b7bee40f90a02b4f0543"}
LICENSE={"bytes":1662,"sha256":"f9a17efcfc958fa7707aa2cdd541de3e98920358ccf41fded0566278e90dc38c"}
PG_COPYRIGHT={"bytes":1198,"sha256":"3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd"}
DLL="lib/pg_repack.dll"
CLI_EXE="bin/pg_repack.exe"
CONTROL="share/extension/pg_repack.control"
INSTALL_SQL="share/extension/pg_repack--1.5.3.sql"
AUDITED_FUNCS=(
 "repack_apply","repack_disable_autovacuum","repack_drop","repack_get_order_by",
 "repack_get_table_and_inheritors","repack_index_swap","repack_indexdef",
 "repack_swap","repack_trigger","repack_version",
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
    need(slot in SLOTS,"EXACT_REVIEWED_PG_REPACK_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PG_REPACK_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PG_REPACK{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PG_REPACK_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][96+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pg_repack/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PG_REPACK_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PG_REPACK_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pg-repack-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PG_REPACK_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"}
        and m["postgresql"]["majors"]==[15,16,17,18,19] and m["adapter"]=={"path":"adapter.ps1"}
        and m["packaging"].get("sqlVersion")==SQL_VERSION
        and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/COPYRIGHT","upstreamPath":"COPYRIGHT"}]},
        "EXACT_PG_REPACK_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_PG_REPACK_NATIVE_ADAPTER")
    need(fact(local(d/"postgresql-sources.json"))==PG_SOURCES,"EXACT_PG_REPACK_PG_SOURCES")
    need(fact(local(d/"licenses/COPYRIGHT.postgresql"))==PG_COPYRIGHT,"EXACT_PG_REPACK_PG_COPYRIGHT")
    notice={"licenses/COPYRIGHT":{"origin":"upstream",**fact(local(d/"licenses/COPYRIGHT"))}}
    need({k:notice["licenses/COPYRIGHT"][k] for k in LICENSE}==LICENSE,"EXACT_PG_REPACK_CANDIDATE_LICENSE")
    return d,m,notice
def extra_approved(a):
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pg_repack.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidatePgSources":PG_SOURCES,
       "actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PG_REPACK_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PG_REPACK_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def _check_amd64_pe_exe(raw):
    need(len(raw)>=0x100 and raw[0:2]==b"MZ","PG_REPACK_CLI_MZ_HEADER")
    pe=struct.unpack_from("<I",raw,0x3C)[0]
    need(pe+24<=len(raw) and raw[pe:pe+4]==b"PE\0\0","PG_REPACK_CLI_PE_HEADER")
    machine=struct.unpack_from("<H",raw,pe+4)[0]
    need(machine==0x8664,"PG_REPACK_CLI_AMD64")
def package_source_facts(root,up,roster,slot):
    route(slot);d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"PG_REPACK_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PG_REPACK_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    repack_raw,repack_fact=observed("lib/repack.c")
    repack_text=repack_raw.decode("utf-8-sig")
    need(re.search(r"\bPG_MODULE_MAGIC\b",repack_text) is not None,"PG_REPACK_MODULE_MAGIC")
    funcs=re.findall(r"PG_FUNCTION_INFO_V1\(\s*([A-Za-z0-9_]+)\s*\)",repack_text)
    need(len(funcs)==len(set(funcs)) and set(funcs)==set(AUDITED_FUNCS),"PG_REPACK_AUDITED_EXPORTS")
    wanted={"Pg_magic_func"}
    for fn in AUDITED_FUNCS:
        wanted.add(fn);wanted.add("pg_finfo_"+fn)
    exp_raw,_=observed("lib/exports.txt")
    exp_syms=[ln.strip() for ln in exp_raw.decode("utf-8-sig").splitlines() if ln.strip() and not ln.strip().startswith("#")]
    need(set(exp_syms)==wanted,"PG_REPACK_EXPORTS_TXT_MATCH")
    _,ctrl_in=observed("lib/pg_repack.control.in")
    _,sql_in=observed("lib/pg_repack.sql.in")
    lic_raw,lic_fact=observed("COPYRIGHT")
    need(lic_fact==LICENSE and lic_raw==local(d/"licenses/COPYRIGHT"),"PG_REPACK_UPSTREAM_LICENSE")
    _,rm_fact=observed("README.rst")
    docs={"COPYRIGHT":LICENSE,"UPSTREAM-README.rst":rm_fact,"POSTGRESQL-COPYRIGHT":PG_COPYRIGHT}
    return {"serverSource":repack_fact,"controlTemplate":ctrl_in,"sqlTemplate":sql_in,
            "requiredExports":sorted(wanted),"noticeMembers":docs}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[CLI_EXE,DLL,CONTROL,INSTALL_SQL]
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"PG_REPACK_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledPgRepackBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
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
         "ACTUAL_PG_REPACK_UNSIGNED_DIAGNOSTIC_IDENTITY")
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];p=pathlib.Path(pgroot)
    need(before["noInstalledPgRepackBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "PG_REPACK_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[CLI_EXE,DLL,CONTROL,INSTALL_SQL];installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PG_REPACK_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"PG_REPACK_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged,"PG_REPACK_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    ctrl_text=packaged[CONTROL].decode("utf-8-sig")
    need(re.search(r"(?m)^\s*default_version\s*=\s*'"+re.escape(SQL_VERSION)+r"'\s*$",ctrl_text) is not None
         and len(packaged[INSTALL_SQL])>0,"PG_REPACK_CONTROL_AND_SQL")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(set(exports)==set(facts["requiredExports"]) and all(exports[n] is True for n in facts["requiredExports"]),"PG_REPACK_ACTUAL_EXACT_NATIVE_EXPORTS")
    exe=packaged[CLI_EXE];_check_amd64_pe_exe(exe)
    return {"status":"MATCH_PG_REPACK_NATIVE_CLI_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualPackagedCliExe":fact(exe),
       "actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualPostgresImportLibrary":before["postgresImportLibrary"],"candidateAdapter":ADAPTER,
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
