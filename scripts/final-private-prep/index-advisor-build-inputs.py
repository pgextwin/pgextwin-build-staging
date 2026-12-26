#!/usr/bin/env python3
"""Five exact ordinary index_advisor BUILD_COMPARE routes using existing private intake.
No other ordinary slots, new tool GET, provider artifacts, runtime, or formal output.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
EXT="index_advisor"
SLOTS=tuple(EXT+"|"+str(n) for n in (15,16,17,18,19))
UPSTREAM={"repository":"supabase/index_advisor","ref":"v0.2.1","version":"0.2.1","commit":"b41d1f5f42f8909091edd6752d1f5006d6535db3"}
URL="https://github.com/supabase/index_advisor.git"
MANIFEST={"bytes":3007,"sha256":"ee757798165d760d31a0d0f9ee4d1a1ff103e43e078c36fd7201e4703bcd925b"}
LICENSE={"bytes":932,"sha256":"63b729eae3c48b0f6fbf6a84777089e8528451f3e7d727bed345cdc1ad966e54"}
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
    need(slot in SLOTS,"EXACT_REVIEWED_INDEX_ADVISOR_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_INDEX_ADVISOR_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_INDEX_ADVISOR{n}_SOURCE",
            "source_url":URL,"source_commit":UPSTREAM["commit"],"source_tar_sha256":None,
            "sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    need(not any(x["slot_key"]==slot for x in plan["actions"]),"INDEX_ADVISOR_ORDINARY_NON_PRIORITY")
    x=plan["otherSlots"][25+SLOTS.index(slot)]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
         and x["sourceCommit"]==UPSTREAM["commit"] and x["ref"]==UPSTREAM["ref"]
         and x["manifest"]=="extensions/index_advisor/extension.json" and x["knownAdditionalHOLD"] is None,
         "EXACT_INDEX_ADVISOR_FIXED_ORDINAL")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_INDEX_ADVISOR_HOST_SPEC")
    manifest(root)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
       "planned_scope":"build-final-index-advisor-pg"+v.replace(".","-")+"-private-compare-v1",
       "selected_SDK_edge":False,"candidate_source":{"upstreamCommit":UPSTREAM["commit"]},
       "sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def manifest(root):
    d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_INDEX_ADVISOR_SELECTED_MANIFEST")
    m=parse(raw)
    need(m.get("name")==EXT and m.get("upstream")==UPSTREAM and m.get("build")=={"distribution":"sql-only"}
        and "adapter" not in m and m["license"]=={"verifyAgainstUpstream":True,"files":[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]},
        "EXACT_INDEX_ADVISOR_SQL_ONLY_RECIPE")
    notice={"licenses/LICENSE":{"origin":"upstream",**fact(local(d/"licenses/LICENSE"))}}
    need({k:notice["licenses/LICENSE"][k] for k in LICENSE}==LICENSE,"EXACT_INDEX_ADVISOR_CANDIDATE_LICENSE")
    return d,m,notice
def extra_approved(a):
    # No previous provider or tool grant is needed or accepted for this new route.
    return all(a.get(k) in (None,False) for k in ("allow_pinned_provider_artifact_get",
        "allow_pinned_record_artifact_get","allow_pinned_timeseries_provider_artifact_get",
        "allow_pinned_package_artifact_get","allow_pinned_roaring_artifact_get"))
def planned_reference(root,slot):
    r=route(slot);_,_,notice=manifest(root)
    return {"schema":"pgextwin.index-advisor.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
       "slot":slot,"sourceGitUrl":r["source_url"],"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,
       "noticeInputRoster":notice,"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_INDEX_ADVISOR_PLANNED_SOURCE_REFERENCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
         and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_INDEX_ADVISOR_NOTICE_INPUT_ROSTER")
    return ref["noticeInputRoster"]
def package_source_facts(root,up,roster,slot):
    # Resolve only the already-selected manifest's declared pure-SQL install
    # files, LICENSE and any declared optional README actually present from the observed Git tree and
    # candidate packaging inputs. Never substitute an old binary ZIP.
    route(slot);d,m,_=manifest(root)
    def observed(name):
        need(name in roster,"INDEX_ADVISOR_DECLARED_SOURCE_MEMBER_REQUIRED")
        raw=local(up/name);f=fact(raw)
        need(f=={k:roster[name][k] for k in ("bytes","sha256")},"INDEX_ADVISOR_ACTUAL_GIT_MEMBER_BYTES")
        return f
    control="index_advisor.control"
    sql=sorted(n for n in roster if re.fullmatch(r"index_advisor--[^/]+\.sql",n))
    rule=next(x for x in m["packaging"]["files"] if x["path"]=="index_advisor--*.sql")
    need(len(sql)==rule["expectedCount"]==5 and {p.replace("{version}",UPSTREAM["version"]) for p in rule["requiredMatches"]}.issubset(sql),
         "INDEX_ADVISOR_DECLARED_SQL_MEMBERS")
    members={"share/extension/"+n:observed(n) for n in [control]+sql}
    need(observed("LICENSE")==LICENSE and local(up/"LICENSE")==local(d/"licenses/LICENSE"),"INDEX_ADVISOR_UPSTREAM_LICENSE_BYTES")
    members["LICENSE"]=LICENSE
    # The selected manifest declares the upstream README optional. Its actual
    # presence/absence is determined from the same verified Git checkout.
    if "README.md" in roster:members["UPSTREAM-README.md"]=observed("README.md")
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
         "ACTUAL_INDEX_ADVISOR_UNSIGNED_DIAGNOSTIC_IDENTITY")
    expected=source["actualPackageInputFacts"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)),"INDEX_ADVISOR_ACTUAL_ZIP_CRC")
        need(set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(expected),"INDEX_ADVISOR_EXISTING_DECLARED_PACKAGE_ROSTER")
        actual={n:fact(z.read(n)) for n in expected}
    need(actual==expected,"INDEX_ADVISOR_ACTUAL_DECLARED_MEMBER_BYTES")
    return {"status":"MATCH_INDEX_ADVISOR_DECLARED_SQL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,
       "actualUnsignedInner":{"bytes":len(raw),"sha256":sha(raw)},"verifiedMembers":actual,
       "verifiedInstallMemberCount":6,"verifiedDocumentationMemberCount":len(actual)-6,"actualRuntimeCertified":False,
       "runtimeDependency":"hypopg","runtimeDependencyClosed":False,
       "actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("op",choices=("source-reference",));a.add_argument("--slot",choices=SLOTS,required=True)
    a.add_argument("--out",type=pathlib.Path,required=True);v=a.parse_args()
    raw=canon(planned_reference(ROOT,v.slot))+b"\n"
    with v.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":v.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
