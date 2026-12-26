#!/usr/bin/env python3
"""Five exact ordinary pgtap BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pgtap"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"theory/pgtap","ref":"v1.3.4","version":"1.3.4","commit":"968eb53a33114e83042b3bdb0c664b5b80cf8bdf"}
URL="https://github.com/theory/pgtap.git"
MANIFEST={"bytes":2086,"sha256":"b8867761bc906e02d3807f924ddc648f60d439e9329d485c99699d4f9112d220"}
ADAPTER={"bytes":2270,"sha256":"9ca66af071e099b09e6a056ae2fd4e3d65075cd026750f8f211e5e58455b4636"}
LICENSE={"bytes":975,"sha256":"1b5ec61b5d564672d56bf751c26b6d8084228cb7b552658e59a63b71b71cee27"}
MARKER="Copyright (c)"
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
    need(slot in SLOTS,"EXACT_REVIEWED_PGTAP_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PGTAP_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PGTAP{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PGTAP_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][177+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pgtap/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PGTAP_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PGTAP_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pgtap-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PGTAP_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"sql-only"}
        and m["postgresql"]["majors"]==[15,16,17,18,19] and m["adapter"]=={"path":"adapter.ps1"}
        and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"README.md","upstreamStartMarker":MARKER}]},
        "EXACT_PGTAP_SQL_ONLY_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_PGTAP_ADAPTER")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))}}
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE,"EXACT_PGTAP_LICENSE_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pgtap.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PGTAP_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PGTAP_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def _render_pgtap_sql(template_raw):
    # Mirrors extensions/pgtap/adapter.ps1:
    # $sql.Replace("__OS__", "MSWin32").Replace("__VERSION__", "1.3") -> UTF-8 no BOM
    sql=template_raw.decode("utf-8")
    need("__OS__" in sql and "__VERSION__" in sql,"PGTAP_TEMPLATE_PLACEHOLDERS_REQUIRED")
    return sql.replace("__OS__","MSWin32").replace("__VERSION__","1.3").encode("utf-8")
def package_source_facts(root,up,roster,slot):
    route(slot);d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"PGTAP_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PGTAP_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    ctrl_raw,ctrl_fact=observed("pgtap.control")
    need(re.search(r"(?m)^default_version\s*=\s*'1\.3\.4'\s*$",ctrl_raw.decode("utf-8")) is not None,"PGTAP_CONTROL_VERSION")
    tpl_raw,_=observed("sql/pgtap.sql.in")
    generated_bytes=_render_pgtap_sql(tpl_raw)
    readme_raw,readme_fact=observed("README.md")
    offset=readme_raw.find(MARKER.encode("utf-8"))
    need(offset>=0 and readme_raw[offset:]==local(d/"licenses/LICENSE") and fact(readme_raw[offset:])==LICENSE,
         "PGTAP_UPSTREAM_LICENSE_RANGE_BYTES")
    return {
        "share/extension/pgtap.control":ctrl_fact,
        "share/extension/pgtap--1.3.4.sql":fact(generated_bytes),
        "LICENSE":LICENSE,
        "UPSTREAM-README.md":readme_fact,
    }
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
       "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":facts,"formalBindingCount":0}
def observe_diagnostic(root,slot,raw,source,readback):
    r=route(slot);manifest(root);s=readback["stage"];result=readback["result"]
    need(readback["schema"]=="pgextwin.final-private-build-readback/v1" and readback["slot"]==slot
         and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw)
         and source["actualGitCheckoutVerified"] is True and source["actualCommit"]==r["source_commit"],
         "ACTUAL_PGTAP_UNSIGNED_DIAGNOSTIC_IDENTITY")
    expected=source["actualPackageInputFacts"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PGTAP_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected),"PGTAP_EXISTING_DECLARED_PACKAGE_ROSTER")
        actual={n:fact(z.read(n)) for n in expected}
    need(actual==expected,"PGTAP_ACTUAL_DECLARED_MEMBER_BYTES")
    return {"status":"MATCH_PGTAP_DECLARED_SQL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},"verifiedMembers":actual,
       "verifiedInstallMemberCount":2,"verifiedDocumentationMemberCount":2,
       "actualRuntimeCertified":False,"candidateAdapter":ADAPTER,
       "actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
