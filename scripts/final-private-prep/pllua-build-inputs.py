#!/usr/bin/env python3
"""One exact PL/Lua PG16 BUILD_COMPARE route with explicit fixed Lua archive grant."""
import argparse, importlib.util, io, json, pathlib, re, shutil, zipfile
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
EXT="pllua";SLOTS=("pllua|16",);COMMIT="92fe71f07a1ce82e0b75d61167f22b502e758cce";URL="https://github.com/pllua/pllua.git"
SDK_SHA="0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96"
LUA={"url":"https://www.lua.org/ftp/lua-5.4.9.tar.gz","bytes":373429,"sha256":"2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6"}
FILES={
 "extension.json":(3948,"a4890efb93302ce6e41be317b1195eff13f4eda8f5151e21b9082f8d9a855242"),
 "adapter.ps1":(8194,"d3af9793b13d1026dcc0c7062ebae14112e1e8806ecaff485b248f53c67524a4"),
 "build-inputs.json":(7362,"a2e6cea5a2562f2ae67ae270ef405de700a45c84e23be3692fcfab5d3a3411ac"),
 "prepare-inputs.py":(2417,"a69d1f187010fa19e49734367fca2affd16c0ad285afe05fe769bacaf21225ee"),
 "README.md":(176,"b9f8ef58c0bc6d3d6243c811867e170a1db8a0d0e42ce07d3ceff4072ac2e4af"),
 "dependency/postgresql-16.16-errcodes.txt":(33558,"9f95161e1438d3f06db7e5a81514b4e59b7ddb221f1f2eac63a804a2c225177f"),
 "patches/msvc-export-pending-error.patch":(838,"491b2908779aaf062dd0d8795e00fd6fe16c51baca222953509552792eac353c"),
 "licenses/LICENSE":(1070,"fa59488d44e88ea380ce39f00b02d5952c31afb7d6ed5cf5dac05c73853666e5"),
 "licenses/LUA-5.4.9-COPYRIGHT":(1263,"fe7591799d3e229b3c9640314215dd085777889df9a35d4ea78d1c7aa5c351c6"),
 "licenses/POSTGRESQL-COPYRIGHT":(1198,"3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd")}
HEADER_PRE="9d40a29c2dfa14aec1df4ca078c7189d6aaab2525d7ba487a9f6129931d78bf3"
HEADER_POST="25dd9517bfe3a3f93257572e19c550014615731cdb558a36ff81016d3617d406"
DLL="lib/pllua.dll"
def mod(path):
    s=importlib.util.spec_from_file_location(path.stem,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=mod(BASE/"bridge-first-inputs.py")
need=b.need;fact=b.fact;sha=b.sha;local=b.local;canon=b.canon;parse=b.parse
def route(slot):
    need(slot in SLOTS,"EXACT_ORDINARY_PLLUA_SLOT")
    u,s=b.PROVIDER_SDK_PINS[16];need(s==SDK_SHA,"EXACT_PLLUA_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":16,"mode":"SAME_RUN_PINNED_PLLUA16_SOURCE_AND_LUA",
      "source_url":URL,"source_commit":COMMIT,"source_tar_sha256":None,"sdk_url":u,"sdk_sha256":s,"needsWinflex":False}
def recipe(root,slot):
    route(slot);d=pathlib.Path(root)/"build/extensions/pllua"
    for n,(size,s) in FILES.items():need(fact(local(d/n))=={"bytes":size,"sha256":s},"EXACT_PLLUA_RECIPE_BYTES")
    m=parse(local(d/"extension.json"));p=parse(local(d/"build-inputs.json"))
    need(m["upstream"]=={"repository":"pllua/pllua","commit":COMMIT,"ref":"REL_2_0_12","version":"2.0.12"}
      and m["license"]["verifyAgainstUpstream"] is True and m["adapter"]["path"]=="adapter.ps1"
      and m["build"]["distribution"]=="dll-sql" and p["lua"]["archiveURL"]==LUA["url"] and p["lua"]["archivesize"]==LUA["bytes"]
      and p["lua"]["archiveSHA256"]==LUA["sha256"] and len(p["lua"]["filesSHA256"])==61 and len(p["lua"]["sources"])==32
      and set(p["lua"]["sources"])<=set(p["lua"]["filesSHA256"]) and p["postgresql"]["version"]=="16.16"
      and len(p["translationUnits"])==17 and len(p["exports"])==14,"EXACT_PLLUA_EXISTING_RECIPE")
    return d,m,p
def slot_row(plan,specs,slot,root=ROOT):
    route(slot);x=plan["otherSlots"][249]
    need(x["slot_key"]==slot and x["pgMajor"]==16 and x["pgVersion"]=="16.16" and x["sourceCommit"]==COMMIT
      and x["manifest"]=="extensions/pllua/extension.json" and x["knownAdditionalHOLD"] is None
      and not any(y["slot_key"]==slot for y in plan["actions"]),"EXACT_PLLUA_ORDINAL")
    sdk=specs["sdk:16"]
    need(sdk["version"]=="16.16" and sdk["bytes"]==378074150 and sdk["entryCount"]==21980 and sdk["sha256"]==SDK_SHA,"EXACT_PLLUA_HOST_SDK")
    recipe(root,slot)
    return {"slot_key":slot,"extension":EXT,"pg_major":16,"pg_version":"16.16","kind":"BUILD_COMPARE","planned_scope":"build-final-pllua-pg16-16-private-compare-v1","selected_SDK_edge":False,"candidate_source":{"upstreamCommit":COMMIT},"sdk_expected":{"bytes":378074150,"sha256":SDK_SHA,"entryCount":21980},"depends_on_provider_slots":[]}
def extra_approved(a,slot):
    route(slot)
    p=a.get("pllua_lua_pin")
    return a.get("allow_pinned_pllua_lua_get") is True and type(p) is dict and type(p.get("bytes")) is int and p==LUA and a.get("allow_pinned_provider_artifact_get") in (None,False)
def frame_lua(frame,slot):
    route(slot);need(frame.get("planned_lua_archive")==LUA,"EXACT_PLLUA_PLANNED_LUA_PIN")
def acquire_lua(root,host,work,approval,slot):
    need(extra_approved(approval,slot),"EXPLICIT_PLLUA_LUA_GRANT")
    d,m,p=recipe(root,slot);work=pathlib.Path(work);raw=work/"lua-5.4.9.tar.gz"
    spec={"key":"pllua-lua-5.4.9","kind":"private-pinned-original","filename":raw.name,"officialOrigin":LUA["url"],"bytes":LUA["bytes"],"sha256":LUA["sha256"]}
    received=host.download(spec,raw)
    need(fact(local(raw))=={"bytes":LUA["bytes"],"sha256":LUA["sha256"]},"ACTUAL_PLLUA_LUA_ARCHIVE_BYTES")
    # Existing exact original extractor validates all 61 C/header sources and
    # actual license excerpt before the adapter independently reuses the archive.
    extract=work/"lua-preflight-members";mod(d/"prepare-inputs.py").lua(raw,extract,p["lua"],d/"licenses/LUA-5.4.9-COPYRIGHT")
    members={n:fact(local(extract/n)) for n in p["lua"]["filesSHA256"]}
    need({n:v["sha256"] for n,v in members.items()}==p["lua"]["filesSHA256"],"ACTUAL_PLLUA_LUA_MEMBER_BINDING")
    shutil.rmtree(extract);need(not extract.exists(),"OWNED_PLLUA_LUA_PREFLIGHT_DELETE")
    return {"path":str(raw),"download":received,"actualMembers":members,"licenseExcerptSha256":p["lua"]["licenseExcerptSHA256"],"preflightExtractedMembersDeleted":True}
def finish_lua(root,slot,x):
    d,m,p=recipe(root,slot);raw=pathlib.Path(x["path"])
    need(raw.name=="lua-5.4.9.tar.gz" and fact(local(raw))=={"bytes":LUA["bytes"],"sha256":LUA["sha256"]},"ACTUAL_PLLUA_LUA_RAW_RECHECK")
    raw.unlink();need(not raw.exists(),"OWNED_PLLUA_LUA_ORIGINAL_DELETE")
    return {"download":x["download"],"actualMembers":x["actualMembers"],"licenseExcerptSha256":x["licenseExcerptSha256"],"preflightExtractedMembersDeleted":True,"originalDeleted":True,"formalBindingCount":0}
def planned_reference(root,slot):
    d,m,p=recipe(root,slot)
    return {"schema":"pgextwin.pllua.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED","slot":slot,"sourceGitUrl":URL,"sourceCommit":COMMIT,
        "candidateFiles":{n:fact(local(d/n)) for n in FILES},"noticeInputRoster":{x["repositoryPath"]:dict(fact(local(d/x["repositoryPath"])),origin=x.get("origin","upstream")) for x in m["license"]["files"]},
        "luaArchivePin":LUA,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PLLUA_PLANNED_SOURCE");return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==COMMIT and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PLLUA_NOTICE_INPUTS")
    return ref["noticeInputRoster"]
def package_source_facts(root,up,roster,slot):
    d,m,p=recipe(root,slot)
    def get(n):
        raw=local(up/n);need(n in roster and fact(raw)=={k:roster[n][k] for k in ("bytes","sha256")},"PLLUA_ACTUAL_GIT_MEMBER");return raw
    need(get("LICENSE")==local(d/"licenses/LICENSE"),"PLLUA_UPSTREAM_LICENSE")
    need(sha(get("src/pllua.h"))==HEADER_PRE,"PLLUA_EXISTING_PATCH_PREIMAGE")
    units={n:fact(get(n)) for n in p["translationUnits"]}
    # Existing upstream-generated tool inputs, not historical substitutions.
    for n in ("src/compat.lua","tools/functable.lua","tools/errcodes.lua"):get(n)
    docs={};sql={}
    for x in m["packaging"]["files"]:
        if x["source"]=="buildOutput":continue
        raw=get(x["path"]) if x["source"]=="upstream" else local(d/x["path"])
        (sql if "install" in x["targets"] else docs)[x["destination"]]=fact(raw)
    need(len(sql)==6 and len(docs)==5,"PLLUA_DECLARED_PACKAGE_INPUT_COUNTS")
    return {"sourceTranslationUnits":units,"noticeMembers":docs,"installSqlControl":sql,"requiredExports":sorted(set(p["exports"])|{"pllua_pending_error_violation"})}
def acquire_source(root,work,prior,slot,git):
    route(slot);source_reference(root,prior,slot);up=pathlib.Path(work)/"upstream";up.mkdir(exist_ok=False)
    git(up,"init","--quiet");git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",URL,COMMIT,timeout=180)
    git(up,"checkout","--quiet","--detach",COMMIT);tree,roster=b.verify_git_tree(up,COMMIT,git)
    return up,{"status":"ACTUAL_PINNED_GIT_TREE_CHECKOUT_MATCH","actualGitCheckoutVerified":True,"actualCommit":COMMIT,
       "actualTree":tree,"matchedSourceFiles":len(roster),"sourceRosterSha256":sha(canon(roster)),
       "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":package_source_facts(root,up,roster,slot),"formalBindingCount":0}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot)
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in [DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])),"PLLUA_NO_OWN_INSTALL_BEFORE_BUILD")
    return fact(local(p/"lib/postgres.lib"))
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before,upstream):
    route(slot);recipe(root,slot);s=readback["stage"];r=readback["result"];p=pathlib.Path(pgroot);up=pathlib.Path(upstream)
    need(readback["slot"]==slot and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0 and r["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY"
      and r["runtimeExecuted"] is False and r["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
      and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==COMMIT,"ACTUAL_PLLUA_DIAGNOSTIC_IDENTITY")
    x=source["actualPackageInputFacts"];docs=x["noticeMembers"];sql=x["installSqlControl"]
    need(before==fact(local(p/"lib/postgres.lib")) and all(fact(local(up/n))==f for n,f in x["sourceTranslationUnits"].items())
        and sha(local(up/"src/pllua.h"))==HEADER_POST,"ACTUAL_PLLUA_EXISTING_PATCH_AND_IMPORT_LIB")
    install=[DLL]+list(sql)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)) and set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(docs)|set(install),"PLLUA_ACTUAL_DECLARED_PACKAGE_ROSTER")
        noted={n:fact(z.read(n)) for n in docs};packed={n:z.read(n) for n in install}
    need(noted==docs and packed=={n:local(p/n) for n in install} and {n:fact(packed[n]) for n in sql}==sql,"PLLUA_ACTUAL_OWNED_PACKAGE_INSTALL")
    exports=b.bigm_named_exports(packed[DLL])
    need(all(exports.get(n) is True for n in x["requiredExports"]),"PLLUA_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_PLLUA_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,"actualUnsignedInner":fact(raw),
      "actualInstalledMembers":{n:fact(v) for n,v in packed.items()},"actualRequiredExports":x["requiredExports"],"actualNamedExportCount":len(exports),
      "actualPeMachine":"AMD64","verifiedDocumentationMembers":noted,"actualRuntimeCertified":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("op",choices=("source-reference",));p.add_argument("--slot",choices=SLOTS,required=True);p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args()
    raw=canon(planned_reference(ROOT,a.slot))+b"\n"
    with a.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":a.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
