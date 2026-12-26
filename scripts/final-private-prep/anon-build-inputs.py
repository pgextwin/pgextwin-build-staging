#!/usr/bin/env python3
"""Five exact ordinary anon BUILD_COMPARE routes (PG15-19) using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="anon"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"host":"gitlab.com","repository":"dalibo/postgresql_anonymizer","ref":"3.4.0","version":"3.4.0","commit":"af44448668924dbe4c9b952ef7cc4ccf8b7091b3"}
URL="https://gitlab.com/dalibo/postgresql_anonymizer.git"
SQL_VERSION="3.4.0"
MANIFEST={"bytes":4004,"sha256":"911e9ca430d6bb9f54077bfd5b9deaec9d9a5f5d089510436cce61180e4e8077"}
ADAPTER={"bytes":5089,"sha256":"5c0cf9f0743da7eba54c6dc248eb4b5ff56e6329bebb552b0fb5d11f8a004290"}
LICENSE={"bytes":1032,"sha256":"2d6b71ffa38916cb927a9ef7f90e9bd8bb672e75990e2acf01ab22c89b7f638d"}
README={"bytes":400,"sha256":"901af97f87b21a0d0f007692f8919bca7f2c4af7e28412b5b90316556becb4db"}
PATCHES={
 "patches/win32-msvc-compat.patch":{"bytes":1147,"sha256":"0aeef048546b8d80781d34ab918009369476c083f2bd59d623cb2ab19c6f3c1c"},
 "patches/fix-pgrx-sql-graph-cycle.patch":{"bytes":3689,"sha256":"c14856b65b957867e5dbb62aee35183e29970d45f1ddf331cf3d8c06869835a0"},
}
DLL="lib/anon.dll"
CONTROL="share/extension/anon.control"
SQL_FILE="share/extension/anon--3.4.0.sql"
REQUIRED_EXPORTS=("Pg_magic_func","_PG_init")
DATA_CSV=(
 ("data/identifier.csv","share/extension/anon/identifier.csv"),
 ("data/identifiers_category.csv","share/extension/anon/identifiers_category.csv"),
 ("data/en_US/fake/address.csv","share/extension/anon/address.csv"),
 ("data/en_US/fake/city.csv","share/extension/anon/city.csv"),
 ("data/en_US/fake/company.csv","share/extension/anon/company.csv"),
 ("data/en_US/fake/country.csv","share/extension/anon/country.csv"),
 ("data/en_US/fake/email.csv","share/extension/anon/email.csv"),
 ("data/en_US/fake/first_name.csv","share/extension/anon/first_name.csv"),
 ("data/en_US/fake/iban.csv","share/extension/anon/iban.csv"),
 ("data/en_US/fake/last_name.csv","share/extension/anon/last_name.csv"),
 ("data/en_US/fake/lorem_ipsum.csv","share/extension/anon/lorem_ipsum.csv"),
 ("data/en_US/fake/postcode.csv","share/extension/anon/postcode.csv"),
 ("data/en_US/fake/siret.csv","share/extension/anon/siret.csv"),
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
    need(slot in SLOTS,"EXACT_REVIEWED_ANON_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_ANON_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_ANON{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"ANON_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][0+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/anon/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_ANON_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_ANON_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-anon-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_ANON_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM
        and m.get("build")=={"distribution":"dll-sql","toolchain":{"kind":"pgrx","pgrxVersion":"0.19.5"}}
        and m["postgresql"]["majors"]==[15,16,17,18,19] and m["adapter"]=={"path":"adapter.ps1"}
        and m["packaging"].get("sqlVersion")==SQL_VERSION
        and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE.md"}]},
        "EXACT_ANON_PGRX_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_ANON_ADAPTER")
    for rel,exp in PATCHES.items():
        need(fact(local(d/rel))==exp,"EXACT_ANON_CANDIDATE_PATCH")
    notice={
        "licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
        "README.md":{"origin":"packaging",**fact(local(d/"README.md"))},
    }
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE
         and {k:notice["README.md"][k] for k in README}==README,"EXACT_ANON_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.anon.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidatePatches":PATCHES,
       "actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_ANON_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_ANON_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def package_source_facts(root,up,roster,slot):
    route(slot);d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"ANON_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"ANON_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    _,cargo_fact=observed("Cargo.toml")
    data_files={}
    for src_rel,dst_rel in DATA_CSV:
        _,cf=observed(src_rel)
        data_files[dst_rel]=cf
    lic_raw,lic_fact=observed("LICENSE.md")
    need(lic_fact==LICENSE and lic_raw==local(d/"licenses/LICENSE"),"ANON_UPSTREAM_LICENSE")
    _,rm_fact=observed("README.md")
    docs={"LICENSE":LICENSE,"UPSTREAM-README.md":rm_fact,"PGEXTWIN-README.md":README}
    return {"cargoToml":cargo_fact,"requiredExports":list(REQUIRED_EXPORTS),"noticeMembers":docs,"staticDataMembers":data_files}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot)
    members=[DLL,CONTROL,SQL_FILE]+list(source["actualPackageInputFacts"]["staticDataMembers"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"ANON_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledAnonBeforeBuild":True,"postgresImportLibrary":fact(local(p/"lib/postgres.lib"))}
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
       "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":facts,"candidateAdapter":ADAPTER,
       "candidatePatches":PATCHES,"formalBindingCount":0}
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before):
    r=route(slot);manifest(root);s=readback["stage"];result=readback["result"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot
         and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
         and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],
         "ACTUAL_ANON_UNSIGNED_DIAGNOSTIC_IDENTITY")
    facts=source["actualPackageInputFacts"];expected_docs=facts["noticeMembers"];data_map=facts["staticDataMembers"];p=pathlib.Path(pgroot)
    need(before["noInstalledAnonBeforeBuild"] is True and before["postgresImportLibrary"]==fact(local(p/"lib/postgres.lib")),
         "ANON_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL,CONTROL,SQL_FILE]+list(data_map);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"ANON_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected_docs)|set(install),"ANON_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected_docs};packaged={n:z.read(n) for n in install}
    need(notices==expected_docs and installed==packaged and {n:fact(packaged[n]) for n in data_map}==data_map,
         "ANON_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    ctrl_text=packaged[CONTROL].decode("utf-8-sig")
    need(re.search(r"(?m)^default_version\s*=\s*'"+re.escape(SQL_VERSION)+r"'\s*$",ctrl_text) is not None,"ANON_GENERATED_CONTROL_VERSION")
    sql_text=packaged[SQL_FILE].decode("utf-8-sig")
    fn_pos=sql_text.find("array_remove_regex"); lbl_pos=sql_text.find("SECURITY LABEL FOR _catalog")
    need(fn_pos>=0 and lbl_pos>=0 and fn_pos<lbl_pos,"ANON_GENERATED_SQL_ORDERING")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"ANON_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_ANON_PGRX_NATIVE_SQL_DATA_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualPostgresImportLibrary":before["postgresImportLibrary"],"candidateAdapter":ADAPTER,"candidatePatches":PATCHES,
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
