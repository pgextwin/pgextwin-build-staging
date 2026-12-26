#!/usr/bin/env python3
"""Five exact ordinary pg_ivm BUILD_COMPARE routes (PG15-19) using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pg_ivm"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"sraoss/pg_ivm","ref":"v1.17","version":"1.17","commit":"678c37861080aa221b859cefaca98725646dbf7c"}
URL="https://github.com/sraoss/pg_ivm.git"
SQL_VERSION="1.17"
SQL_COUNT=19
MANIFEST={"bytes":2687,"sha256":"cc596e24d78eb086c771fd22e7b98cd2e4be4f52ed9ed19500410d670a8f394f"}
ADAPTER={"bytes":19374,"sha256":"3cbf9fcd92bbf2d473514e10af37105060cf19d1911528303906a24ecc553500"}
LICENSE={"bytes":1015,"sha256":"f395253af7c50689bdfcd7df4ea247dc2fc39fa0627100699f006639df406d2b"}
DLL="lib/pg_ivm.dll"
CONTROL="share/extension/pg_ivm.control"
AUDITED_FUNCS=(
 "IVM_immediate_before","IVM_immediate_maintenance","IVM_prevent_immv_change",
 "create_immv","get_immv_def","ivm_visible_in_prestate","refresh_immv","restore_immv",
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
    need(slot in SLOTS,"EXACT_REVIEWED_PG_IVM_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PG_IVM_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PG_IVM{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PG_IVM_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][71+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pg_ivm/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PG_IVM_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PG_IVM_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pg-ivm-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PG_IVM_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"}
        and m["postgresql"]["majors"]==[15,16,17,18,19] and m["adapter"]=={"path":"adapter.ps1"}
        and m["packaging"].get("sqlVersion")==SQL_VERSION
        and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]},
        "EXACT_PG_IVM_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_PG_IVM_NATIVE_ADAPTER")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))}}
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE,"EXACT_PG_IVM_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pg_ivm.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PG_IVM_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PG_IVM_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def package_source_facts(root,up,roster,slot):
    route(slot);d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"PG_IVM_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PG_IVM_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    c_files=sorted(k for k in roster if "/" not in k and k.endswith(".c"))
    need("pg_ivm.c" in c_files,"PG_IVM_ROOT_C_SOURCES_REQUIRED")
    tus={}; funcs=[]
    for name in c_files:
        s_raw,s_fact=observed(name)
        tus[name]=s_fact
        s_text=s_raw.decode("utf-8-sig")
        funcs.extend(re.findall(r"PG_FUNCTION_INFO_V1\(\s*([A-Za-z0-9_]+)\s*\)",s_text))
        if name=="pg_ivm.c":
            need(re.search(r"\bPG_MODULE_MAGIC\b",s_text) and re.search(r"void\s+_PG_init\s*\(",s_text),"PG_IVM_MODULE_MAGIC_AND_INIT")
    need(len(funcs)==len(set(funcs)) and set(funcs)==set(AUDITED_FUNCS),"PG_IVM_AUDITED_EXPORTS")
    wanted={"Pg_magic_func","_PG_init"}
    for fn in AUDITED_FUNCS:
        wanted.add(fn);wanted.add("pg_finfo_"+fn)
    ctrl_raw,ctrl_fact=observed("pg_ivm.control")
    need(re.search(r"(?m)^default_version\s*=\s*'"+re.escape(SQL_VERSION)+r"'\s*$",ctrl_raw.decode("utf-8-sig")) is not None,"PG_IVM_CONTROL_VERSION")
    sql_files=sorted(k for k in roster if re.fullmatch(r"pg_ivm--[^/]+\.sql",k))
    need(len(sql_files)==SQL_COUNT,"PG_IVM_DECLARED_SQL_COUNT")
    sql={CONTROL:ctrl_fact}
    for name in sql_files:
        _,sf=observed(name)
        sql["share/extension/"+name]=sf
    lic_raw,lic_fact=observed("LICENSE")
    need(lic_fact==LICENSE and lic_raw==local(d/"licenses/LICENSE"),"PG_IVM_UPSTREAM_LICENSE")
    _,rm_fact=observed("README.md")
    docs={"LICENSE":LICENSE,"UPSTREAM-README.md":rm_fact}
    return {"translationUnits":tus,"requiredExports":sorted(wanted),"noticeMembers":docs,"installSqlControl":sql}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"PG_IVM_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledPgIvmBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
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
         "ACTUAL_PG_IVM_UNSIGNED_DIAGNOSTIC_IDENTITY")
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    need(before["noInstalledPgIvmBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "PG_IVM_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PG_IVM_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"PG_IVM_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "PG_IVM_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(set(exports)==set(facts["requiredExports"]) and all(exports[n] is True for n in facts["requiredExports"]),"PG_IVM_ACTUAL_EXACT_NATIVE_EXPORTS")
    return {"status":"MATCH_PG_IVM_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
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
