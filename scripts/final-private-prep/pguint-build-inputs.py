#!/usr/bin/env python3
"""Five exact ordinary pguint BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pguint"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"petere/pguint","ref":"1.20260630","version":"1.20260630","commit":"409259655a66ab51a4de76164ff27607b306361a"}
URL="https://github.com/petere/pguint.git"
MANIFEST={"bytes":3191,"sha256":"52fc7c1d2b410aeb3333fd085d98efd2be5c2b62aa8d0d21af5bb5f24f3ea46b"}
LICENSE={"bytes":1071,"sha256":"a97bf5af9e83492d80e9c2996b3d8fb6b0bb0ab48cc67ec31bbd15a1e2b22b7c"}
SOURCE_COPYRIGHT={"bytes":1192,"sha256":"24cfc70cf16b3a23242c49ffce39510683bdd48cbedb8a46fe03976ee5f5c21e"}
README={"bytes":1076,"sha256":"3b2745dc3eefcc53bc31b5e3632df5d5257b82147ea671143eda22e29975fed3"}
ADAPTER={"bytes":4156,"sha256":"dfe30b1be7eb5a48d16bf7490e56020573ed12eb0ae6344ea090645ef5de2869"}
INPUTS={"bytes":31216,"sha256":"f024f04e0710b880a0a12b647bbbdb2ee711984417582248d731ebcf27b96417"}
PATCH={"bytes":1655,"sha256":"1932b26a414e3509ed13658c83ab98da801380603f7ff4e14c759b59a2ed1242"}
GENERATOR={"bytes":3629,"sha256":"e3dd115db3a995b85eb287b358b02f99e369cd6ca99a05a2bf6f144f2ff5db34"}
COFF={"bytes":4325,"sha256":"b0d76e98f245980733a502d9b92b675ab7bdfe5ac51533958a4a888b2c0f9b71"}
DLL="lib/uint.dll"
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
    need(slot in SLOTS,"EXACT_REVIEWED_PGUINT_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PGUINT_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PGUINT{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PGUINT_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][187+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pguint/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PGUINT_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PGUINT_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pguint-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PGUINT_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"dll-sql"} and m["postgresql"]["majors"]==[15,16,17,18,19]
        and m["adapter"]=={"path":"adapter.ps1"} and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"},{"origin":"packaging","repositoryPath":"licenses/POSTGRESQL-COPYRIGHT","sha256":SOURCE_COPYRIGHT["sha256"]}]},
        "EXACT_PGUINT_NATIVE_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER and fact(local(d/"exports.json"))==INPUTS
        and fact(local(d/"patches/signed-unsigned-order.patch"))==PATCH
        and fact(local(pathlib.Path(root)/"build/scripts/pguint-native-inputs.py"))==GENERATOR
        and fact(local(pathlib.Path(root)/"build/scripts/pguint-coff-def.py"))==COFF,"EXACT_PGUINT_NATIVE_ADAPTER_GENERATOR_AND_COFF")

    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
       "licenses/POSTGRESQL-COPYRIGHT":{"origin":"packaging",**fact(local(d/"licenses/POSTGRESQL-COPYRIGHT"))},
       "WINDOWS-REHEARSAL-NOTICE.md":{"origin":"packaging",**fact(local(d/"WINDOWS-REHEARSAL-NOTICE.md"))}}
    for n,value in (("licenses/LICENSE",LICENSE),("licenses/POSTGRESQL-COPYRIGHT",SOURCE_COPYRIGHT),("WINDOWS-REHEARSAL-NOTICE.md",README)):
        need({k:notice[n][k] for k in value}==value,"EXACT_PGUINT_CANDIDATE_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pguint.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"candidateBuildInputs":INPUTS,"candidateGenerator":GENERATOR,"candidateGeneratorPatch":PATCH,"candidateCoffHelper":COFF,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PGUINT_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PGUINT_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
CONTROL="share/extension/uint.control"
SQL="share/extension/uint--0.sql"
LIBS=("lib/postgres.lib",)
UNITS=("aggregates.c","hash.c","hex.c","inout.c","magic.c","misc.c","operators.c")
SOURCE_INPUTS=tuple(n for n in UNITS if n!="operators.c")+("generate.py","uint.sql","hash.sql","hex.sql","uint.control")
SOURCE_CONTROL={"bytes":107,"sha256":"785f90970f24230e889411d12be2583f0eceaaf09fc970115cb5f5055c00a9cb"}
EXPECTED_GENERATED={
 CONTROL:{"bytes":109,"sha256":"a8cedfe0c483dde62e8ae5168aa8897a72cdfe0978a424bdb205d1c981c3f90a"},
 SQL:{"bytes":209139,"sha256":"4f7038a4ca14fad081df62cce38c13829a0d4591dceb8a6254b52656d502972d"}}
EXPECTED_INTERMEDIATE_SHA256={"patchedGeneratePy":"92adb3ee08ba24a732e5da27ff11a70e107b737bb762f125f77cf932f35f6f7e",
 "operators.c":"91d973c889541867f7574faf6216b946ef822981f38081e8f40c384f99ac3511",
 "operators.sql":"9ea164b4c7f74d1209d71bab7970b720210056cb68db8baa44b7b454e95a3896",
 "test/sql/operators.sql":"b1c5ea6063ef3182baf503a14af5707cd72e789b715d063bcdb3118d0f2fba94"}
def required_exports(spec):
    # Existing COFF helper uses the seven pinned units and actual defined
    # external symbols; not text-derived or historical export reconstruction.
    names=spec["functions"];sql=spec["sqlFunctions"]
    need(spec["translationUnits"]==list(UNITS) and len(names)==len(set(names))==787 and set(sql)==set(names)
         and not spec["disabledUpstream"],"PGUINT_EXISTING_FIXED_COFF_SPEC")
    ex=sorted({"Pg_magic_func"}|{n for f in names for n in (f,"pg_finfo_"+f)})
    need(len(ex)==1575,"PGUINT_EXISTING_REQUIRED_EXPORT_COUNT")
    return ex
def package_source_facts(root,up,roster,slot):
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"PGUINT_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PGUINT_ACTUAL_GIT_MEMBER_BYTES")
        return raw
    need(observed("LICENSE")==local(d/"licenses/LICENSE") and fact(observed("LICENSE"))==LICENSE,"PGUINT_UPSTREAM_LICENSE")
    docs={"LICENSE":LICENSE,"LICENSES/POSTGRESQL-COPYRIGHT":SOURCE_COPYRIGHT,"REHEARSAL-NOTICE.md":README,"UPSTREAM-README.md":fact(observed("README.md"))}
    source={n:fact(observed(n)) for n in SOURCE_INPUTS}
    need(source["uint.control"]==SOURCE_CONTROL,"PGUINT_EXISTING_SOURCE_CONTROL_PREIMAGE")
    # The actual generator outputs are produced by the existing pinned
    # adapter in the same Run. These are EXPECTED pins, not readback.
    return {"sourceTranslationUnitsAndGeneratorInputs":source,"requiredExports":required_exports(parse(local(d/"exports.json"))),
       "noticeMembers":docs,"installSqlControl":{n:dict(f) for n,f in EXPECTED_GENERATED.items()},"generatedInstallFactsKind":"EXPECTED_FIXED_GENERATOR_OUTPUT_NOT_OBSERVED"}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot);members=[DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])
    need(all(not (p/n).exists() and not (p/n).is_symlink() for n in members),"PGUINT_NO_PREEXISTING_OWN_INSTALL")
    return {"noInstalledPguintBeforeBuild":True,"targetImportLibraries":{n:fact(local(p/n)) for n in LIBS}}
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
       "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":facts,"candidateAdapter":ADAPTER,"candidateBuildInputs":INPUTS,"candidateGenerator":GENERATOR,"candidateGeneratorPatch":PATCH,"candidateCoffHelper":COFF,"formalBindingCount":0}
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before,upstream):
    r=route(slot);manifest(root);s=readback["stage"];result=readback["result"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot
         and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
         and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],
         "ACTUAL_PGUINT_UNSIGNED_DIAGNOSTIC_IDENTITY")
    # Existing dedicated driver has succeeded and bound exact stage/SDK.
    # Independently join the actual installed owned DLL to the actual new ZIP.
    facts=source["actualPackageInputFacts"];expected=facts["noticeMembers"];sql=facts["installSqlControl"];p=pathlib.Path(pgroot)
    observed_post={n:fact(local(pathlib.Path(upstream)/n)) for n in SOURCE_INPUTS}
    need(observed_post==facts["sourceTranslationUnitsAndGeneratorInputs"],"PGUINT_ACTUAL_ORIGINAL_SOURCE_INPUTS_UNCHANGED")
    need(sql==EXPECTED_GENERATED and facts["generatedInstallFactsKind"]=="EXPECTED_FIXED_GENERATOR_OUTPUT_NOT_OBSERVED","PGUINT_EXISTING_GENERATED_INSTALL_PINS")
    need(before["noInstalledPguintBeforeBuild"] is True and before["targetImportLibraries"]=={n:fact(local(p/n)) for n in LIBS},
         "PGUINT_OWNED_SDK_IMPORT_LIBRARY_UNCHANGED")
    install=[DLL]+list(sql);installed={n:local(p/n) for n in install}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PGUINT_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected)|set(install),"PGUINT_DECLARED_PACKAGE_ROSTER")
        notices={n:fact(z.read(n)) for n in expected};packaged={n:z.read(n) for n in install}
    need(notices==expected and installed==packaged and {n:fact(packaged[n]) for n in sql}==sql,
         "PGUINT_ACTUAL_OWNED_INSTALL_AND_NOTICE_BYTES")
    dll=packaged[DLL];exports=b.bigm_named_exports(dll)
    need(all(exports.get(n) is True for n in facts["requiredExports"]),"PGUINT_ACTUAL_REQUIRED_NATIVE_EXPORTS")
    return {"status":"MATCH_PGUINT_NATIVE_SQL_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},
       "actualInstalledMembers":{n:fact(v) for n,v in installed.items()},
       "actualPackagedDll":fact(dll),"actualNamedExportCount":len(exports),"requiredExports":facts["requiredExports"],
       "actualExportTableIndependentlyRead":True,"actualPeMachine":"AMD64","verifiedDocumentationMembers":notices,
       "actualTargetImportLibraries":before["targetImportLibraries"],"candidateAdapter":ADAPTER,
       "actualOriginalSourceInputs":observed_post,"actualGeneratedInstallMembers":{n:fact(packaged[n]) for n in sql},
       "expectedGeneratorIntermediateSha256":EXPECTED_INTERMEDIATE_SHA256,"generatorIntermediateRawReadbackObserved":False,
       "candidateGenerator":GENERATOR,"candidateGeneratorPatch":PATCH,"candidateCoffHelper":COFF,"candidateBuildInputs":INPUTS,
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
