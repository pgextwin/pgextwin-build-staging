#!/usr/bin/env python3
"""Five exact ordinary pgbouncer_fdw BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="pgbouncer_fdw"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"CrunchyData/pgbouncer_fdw","ref":"v1.4.0","version":"1.4.0","commit":"89c876a8396c0f2aaa92589dd9a44151421f8777"}
URL="https://github.com/CrunchyData/pgbouncer_fdw.git"
MANIFEST={"bytes":3372,"sha256":"82cad2515d66261719b2db311168a3d6995959c29969d6a6b1a9775b419cffa4"}
ADAPTER={"bytes":3833,"sha256":"68e780fb3572571cfd77b1fe8ecf188c1db1886b34159a51b068902bb37d3246"}
LICENSE={"bytes":1129,"sha256":"92cc5fe5ebc71f5963019ab88221d8f353b72afad0d1fd73728cee5050387a85"}
README={"bytes":406,"sha256":"75b199ccad69d2a548eab1f03d4d5a863595a3a235cab94393afc954e186ff9c"}
REQUIRED_UPDATES=("pgbouncer_fdw--0.1--0.2.sql","pgbouncer_fdw--1.3.0--1.4.0.sql")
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
    need(slot in SLOTS,"EXACT_REVIEWED_PGBOUNCER_FDW_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_PGBOUNCER_FDW_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_PGBOUNCER_FDW{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"PGBOUNCER_FDW_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][147+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/pgbouncer_fdw/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_PGBOUNCER_FDW_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_PGBOUNCER_FDW_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-pgbouncer-fdw-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_PGBOUNCER_FDW_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"sql-only"}
        and m["postgresql"]["majors"]==[15,16,17,18,19] and m["adapter"]=={"path":"adapter.ps1"}
        and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE.txt"}]},
        "EXACT_PGBOUNCER_FDW_SQL_ONLY_RECIPE")
    need(fact(local(d/"adapter.ps1"))==ADAPTER,"EXACT_PGBOUNCER_FDW_ADAPTER")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))},
            "README.md":{"origin":"packaging",**fact(local(d/"README.md"))}}
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE and
         {k:notice["README.md"][k] for k in README}==README,"EXACT_PGBOUNCER_FDW_LICENSE_AND_PACKAGING_NOTICE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.pgbouncer-fdw.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"candidateAdapter":ADAPTER,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_PGBOUNCER_FDW_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_PGBOUNCER_FDW_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def _concat_sql_components(up,roster):
    # Mirrors extensions/pgbouncer_fdw/adapter.ps1 canonical Makefile order:
    # $(sort $(wildcard sql/tables/*.sql)) $(sort $(wildcard sql/functions/*.sql)) $(sort $(wildcard sql/views/*.sql))
    chunks=[]
    component_count=0
    for group in ("sql/tables","sql/functions","sql/views"):
        prefix=group+"/"
        names=sorted(k for k in roster if k.startswith(prefix) and k.endswith(".sql") and "/" not in k[len(prefix):])
        need(len(names)>0,"PGBOUNCER_FDW_SQL_COMPONENT_GROUP_REQUIRED")
        for rel in names:
            raw=local(up/rel)
            need(fact(raw)=={k:roster[rel][k] for k in ("bytes","sha256")},"PGBOUNCER_FDW_ACTUAL_SQL_COMPONENT_BYTES")
            text=raw.decode("utf-8").replace("\r\n","\n").rstrip("\n")
            chunks.append(text)
            component_count+=1
    generated=("\n".join(chunks)+"\n").encode("utf-8")
    need(len(generated)>=50000,"PGBOUNCER_FDW_GENERATED_SQL_SIZE_FLOOR")
    return generated,component_count
def package_source_facts(root,up,roster,slot):
    route(slot);d,_,_=manifest(root)
    def observed(name):
        need(name in roster,"PGBOUNCER_FDW_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"PGBOUNCER_FDW_ACTUAL_GIT_MEMBER_BYTES")
        return raw,f
    ctrl_raw,ctrl_fact=observed("pgbouncer_fdw.control")
    ctrl_txt=ctrl_raw.decode("utf-8")
    need(re.search(r"(?m)^default_version\s*=\s*'1\.4\.0'\s*$",ctrl_txt) is not None,"PGBOUNCER_FDW_CONTROL_VERSION")
    need(re.search(r"(?m)^requires\s*=\s*'?dblink'?\s*$",ctrl_txt) is not None,"PGBOUNCER_FDW_CONTROL_REQUIRES_DBLINK")
    generated_bytes,_=_concat_sql_components(up,roster)
    members={
        "share/extension/pgbouncer_fdw.control":ctrl_fact,
        "share/extension/pgbouncer_fdw--1.4.0.sql":fact(generated_bytes),
    }
    updates=sorted(
        k for k in roster
        if k.startswith("updates/pgbouncer_fdw--") and k.endswith(".sql")
        and "--" in k[len("updates/pgbouncer_fdw--"):] and "/" not in k[len("updates/"):]
    )
    need(len(updates)==10,"PGBOUNCER_FDW_DECLARED_UPDATE_COUNT")
    update_names={u.split("/",1)[1] for u in updates}
    need(all(req in update_names for req in REQUIRED_UPDATES),"PGBOUNCER_FDW_REQUIRED_UPDATES")
    for rel in updates:
        _,uf=observed(rel)
        members["share/extension/"+rel.split("/",1)[1]]=uf
    need(len(members)==12 and all(n.startswith("share/extension/") for n in members),"PGBOUNCER_FDW_DECLARED_SQL_MEMBERS")
    lic_raw,lic_fact=observed("LICENSE.txt")
    need(lic_raw==local(d/"licenses/LICENSE") and lic_fact==LICENSE,"PGBOUNCER_FDW_UPSTREAM_LICENSE_BYTES")
    members["LICENSE"]=LICENSE
    members["PGEXTWIN-README.md"]=README
    if "README.md" in roster:
        _,rm_fact=observed("README.md")
        members["UPSTREAM-README.md"]=rm_fact
    return members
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
         "ACTUAL_PGBOUNCER_FDW_UNSIGNED_DIAGNOSTIC_IDENTITY")
    expected=source["actualPackageInputFacts"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"PGBOUNCER_FDW_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected),"PGBOUNCER_FDW_EXISTING_DECLARED_PACKAGE_ROSTER")
        actual={n:fact(z.read(n)) for n in expected}
    need(actual==expected,"PGBOUNCER_FDW_ACTUAL_DECLARED_MEMBER_BYTES")
    install_count=sum(1 for n in expected if n.startswith("share/extension/"))
    doc_count=len(expected)-install_count
    return {"status":"MATCH_PGBOUNCER_FDW_DECLARED_SQL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},"verifiedMembers":actual,
       "verifiedInstallMemberCount":install_count,"verifiedDocumentationMemberCount":doc_count,
       "actualRuntimeCertified":False,"candidateAdapter":ADAPTER,
       "runtimeDependency":"dblink","runtimeDependencyClosed":False,
       "actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
