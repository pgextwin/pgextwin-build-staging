#!/usr/bin/env python3
"""Exact PG15/16 ordinary pg_hint_plan BUILD_COMPARE, fixed PostgreSQL source.
Requires a separate genuine same-Run core archive grant; never dispatches here.
"""
import argparse, importlib.util, io, json, pathlib, re, zipfile
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
SLOTS=("pg_hint_plan|15","pg_hint_plan|16")
EXT="pg_hint_plan"
URL="https://github.com/ossc-db/pg_hint_plan.git"
UPSTREAM={15:("REL15_1_5_4","1.5.4","f31082502dee329228f227fd20fc492d259ff41e"),16:("REL16_1_6_3","1.6.3","6b3c57fe2ac12e5f6f1fb3cbb4873e28125248ae")}
SDK={15:("15.20",376090444,21876,"7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911"),16:("16.16",378074150,21980,"0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96")}
CORE={15:(23930664,"30e65cbbb771a39b553ed2df7e65622e65647aed55dbc19bd0fe853ff0a08442",("src/backend/utils/misc/queryjumble.c",)),16:(25628437,"9d5cd8633043b75740d5d59749c6b7365e6aeb53c47098b1a5e80bb18f87881a",("src/backend/nodes/queryjumblefuncs.c","src/backend/nodes/queryjumblefuncs.funcs.c","src/backend/nodes/queryjumblefuncs.switch.c"))}
MANIFEST={"bytes":11316,"sha256":"befec09f7f16715a5464b97d5823c6e01137d5d5a8faf36afd00439e77096a89"}
ADAPTER={"bytes":12709,"sha256":"91384d67744e29be49d96a2dce24c5697818c07c5734f6e112d9dcc12a89d42c"}
LICENSE={"licenses/COPYRIGHT":("COPYRIGHT",1593,"38a7a9f16b904754336aa9d9b10d1cd317f9392c84b185b4b393ef7afcc2ebc9"),"licenses/pg15_16/COPYRIGHT.postgresql":("COPYRIGHT.postgresql",1324,"ae873b353852801300e169543121e0e96056fef39d3dc9b95bdf637158ee6216")}
COUNTS={15:23,16:27}
DLL="lib/pg_hint_plan.dll"
CONTROL="share/extension/pg_hint_plan.control"
def _load():
    s=importlib.util.spec_from_file_location("bridge_first_inputs",BASE/"bridge-first-inputs.py")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=_load()
need=b.need; fact=b.fact; sha=b.sha; local=b.local; canon=b.canon; parse=b.parse
def route(slot):
    need(slot in SLOTS,"EXACT_ORDINARY_HINT_EARLY_SLOT")
    n=int(slot.split("|")[1]);url,s=b.PROVIDER_SDK_PINS[n]
    need(s==SDK[n][3],"EXACT_HINT_EARLY_SDK_PIN")
    return {"slot":slot,"extension":EXT,"major":n,"mode":f"SAME_RUN_PINNED_HINT{n}_SOURCE_AND_PG_CORE",
      "source_url":URL,"source_commit":UPSTREAM[n][2],"source_tar_sha256":None,"sdk_url":url,"sdk_sha256":s,"needsWinflex":False}
def core_pin(slot):
    n=route(slot)["major"];v=SDK[n][0];size,digest,_=CORE[n]
    return {"url":f"https://ftp.postgresql.org/pub/source/v{v}/postgresql-{v}.tar.bz2","bytes":size,"sha256":digest}
def check_host_spec(spec,slot):
    n=route(slot)["major"];v=SDK[n][0];p=core_pin(slot)
    need(spec["key"]=="pg-core:"+v and spec["kind"]=="pg-core" and spec["pgVersion"]==v
         and spec["filename"]==f"postgresql-{v}.tar.bz2" and spec["officialOrigin"]==p["url"]
         and spec["sha256"]==p["sha256"] and spec["bytes"]==p["bytes"]
         and set(spec["requiredMembers"])==set(CORE[n][2]),"EXACT_HINT_EARLY_CORE_HOST_SPEC")
def extra_approved(a,slot):
    p=core_pin(slot)
    return (a.get("allow_pinned_pg_core_get") is True and a.get("pg_core_url")==p["url"]
        and a.get("pg_core_sha256")==p["sha256"] and type(a.get("pg_core_bytes")) is int
        and a["pg_core_bytes"]==p["bytes"] and a.get("allow_pinned_provider_artifact_get") in (None,False))
def prior_core_receipt(obj,slot):
    n=route(slot)["major"];v=SDK[n][0];p=core_pin(slot)
    a=obj["actual"];d=obj["download"]
    need(obj["schema"]=="pgextwin.static-local-original-receipt/v1" and obj["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY"
      and obj["key"]=="pg-core:"+v and obj["platformObserved"]=="Windows"
      and obj["originalDeleted"] is True and obj["bytesUploaded"] is False and obj["executedOriginal"] is False
      and obj["formalBindingCount"]==0 and d["origin"]==p["url"] and d["bytes"]==p["bytes"] and d["sha256"]==p["sha256"]
      and a["kind"]=="pg-core" and a["pgVersion"]==v and a["archive"]=={"bytes":p["bytes"],"sha256":p["sha256"]}
      and a["status"]=="LOCAL_SOURCE_STATIC_IDENTITY_ONLY" and set(a["requiredMembers"])==set(CORE[n][2])
      and all(type(x["bytes"]) is int and x["bytes"]>0 and re.fullmatch("[0-9a-f]{64}",x["sha256"]) for x in a["requiredMembers"].values()),
      "ACTUAL_PRIOR_HINT_CORE_ORIGINAL_IDENTITY")
    return obj
def acquire_core(host,work,prior,slot):
    prior_core_receipt(prior,slot)
    composer,bridge,mods,specs=host.contract();spec=specs["pg-core:"+SDK[route(slot)["major"]][0]]
    check_host_spec(spec,slot)
    path=pathlib.Path(work)/spec["filename"];info=host.download(spec,path)
    actual=composer.host_intake(spec,path,bridge,*mods)
    need(actual["status"]=="EXACT_STATIC_LOCAL_BYTES_ONLY" and actual["actual"]==prior["actual"]
         and actual["platformObserved"]=="Windows","SAME_RUN_HINT_CORE_STATIC_IDENTITY")
    return path,{"download":info,"actualStaticReceipt":actual,"rawFileOwnedByCurrentRun":True}
def frame_core(frame,slot):
    p=core_pin(slot);x=frame["pg_core_source"]
    need(x==dict(p,trusted_local_intake_wired=True,receipt_sha256=x["receipt_sha256"])
         and re.fullmatch("[0-9a-f]{64}",x["receipt_sha256"]), "ACTUAL_HINT_CORE_FRAME_BINDING")
    return x
def manifest(root,slot):
    n=route(slot)["major"];d=pathlib.Path(root)/"build/extensions"/EXT
    raw=local(d/"extension.json");need(fact(raw)==MANIFEST,"EXACT_ORDINARY_HINT_MANIFEST")
    m=parse(raw);ref,v,commit=UPSTREAM[n]
    need(m["upstream"]["repository"]=="ossc-db/pg_hint_plan" and m["upstream"]["perPostgresql"][str(n)]=={"ref":ref,"version":v,"commit":commit}
      and m["build"]["toolchain"]=={"kind":"pg-hint-plan-local-original","winFlexVersion":"2.5.24","coreSourceMode":"pinned-exact-pg-config"}
      and m["adapter"]["path"]=="adapter.ps1" and fact(local(d/"adapter.ps1"))==ADAPTER
      and m["license"]["verifyAgainstUpstream"] is True and m["license"]["perPostgresql"][str(n)]==[{"repositoryPath":k,"upstreamPath":x[0]} for k,x in LICENSE.items()]
      and m["packaging"]["perPostgresql"][str(n)]["files"][0]["expectedCount"]==COUNTS[n],"EXACT_HINT_EARLY_SELECTED_RECIPE")
    for k,(_,size,s) in LICENSE.items():need(fact(local(d/k))=={"bytes":size,"sha256":s},"EXACT_HINT_EARLY_LICENSE_BYTES")
    return d,m
def slot_row(plan,specs,slot,root=ROOT):
    r=route(slot);n=r["major"];v,size,count,s=SDK[n]
    x=plan["otherSlots"][64+n-15]
    need(x["slot_key"]==slot and x["extension"]==EXT and x["pgMajor"]==n and x["pgVersion"]==v
       and x["sourceCommit"]==r["source_commit"] and x["ref"]==UPSTREAM[n][0] and x["manifest"]=="extensions/pg_hint_plan/extension.json"
       and x["knownAdditionalHOLD"]=="POSTGRESQL_CORE_SOURCE_LOCAL_INTAKE_REQUIRED"
       and not any(y["slot_key"]==slot for y in plan["actions"]),"EXACT_HINT_EARLY_ORDINAL_AND_CORE_HOLD")
    sdk=specs["sdk:"+str(n)]
    need(sdk["version"]==v and sdk["bytes"]==size and sdk["entryCount"]==count and sdk["sha256"]==s,"EXACT_HINT_EARLY_HOST_SDK")
    check_host_spec(specs["pg-core:"+v],slot);manifest(root,slot)
    return {"slot_key":slot,"extension":EXT,"pg_major":n,"pg_version":v,"kind":"BUILD_COMPARE",
      "planned_scope":f"build-final-pg-hint-plan-pg{v.replace('.','-')}-private-compare-v1","selected_SDK_edge":False,
      "candidate_source":{"upstreamCommit":r["source_commit"]},"sdk_expected":{"bytes":size,"sha256":s,"entryCount":count},"depends_on_provider_slots":[]}
def planned_reference(root,slot):
    r=route(slot);d,m=manifest(root,slot)
    return {"schema":"pgextwin.hint-early.planned-fixed-git-reference/v1","status":"PLANNED_FIXED_COMMIT_NOT_ACQUIRED","slot":slot,
      "sourceGitUrl":URL,"sourceCommit":r["source_commit"],"candidateManifest":MANIFEST,"candidateAdapter":ADAPTER,
      "noticeInputRoster":{k:dict(fact(local(d/k)),origin="upstream") for k in LICENSE},
      "pgCorePin":core_pin(slot),"actualGitCheckoutVerified":False,"sourceArchive":None,"sourceRoster":None,"formalBindingCount":0}
def source_reference(root,obj,slot):
    need(obj==planned_reference(root,slot),"EXACT_HINT_EARLY_PLANNED_SOURCE")
    return obj
def notice_reference(root,source,notice,slot):
    ref=source_reference(root,source,slot)
    need(notice["members"]==ref["noticeInputRoster"] and notice["slot"]==slot and notice["sourceCommit"]==ref["sourceCommit"]
      and notice["actualFinalZipClosure"] is False and notice["formalBindingCount"]==0,"EXACT_HINT_EARLY_NOTICE_INPUTS")
    return ref["noticeInputRoster"]
def package_source_facts(root,up,roster,slot):
    n=route(slot)["major"];d,_=manifest(root,slot)
    def get(name):
        raw=local(up/name);need(name in roster and fact(raw)=={k:roster[name][k] for k in ("bytes","sha256")},"ACTUAL_HINT_EARLY_GIT_MEMBER");return raw
    docs={src:fact(get(src)) for _,(src,_,_) in LICENSE.items()}
    for k,(src,_,_) in LICENSE.items():need(get(src)==local(d/k),"ACTUAL_HINT_EARLY_UPSTREAM_LICENSE")
    docs["UPSTREAM-README.md"]=fact(get("README.md"))
    need("query_scan.l" not in roster,"HINT_EARLY_EXISTING_NO_SCANNER_ROUTE")
    c=get("pg_hint_plan.control")
    need(re.search(r"(?m)^default_version\s*=\s*'"+re.escape(UPSTREAM[n][1])+r"'\s*$",c.decode("utf-8-sig")),"HINT_EARLY_ACTUAL_CONTROL_VERSION")
    sql=sorted(k for k in roster if re.fullmatch(r"pg_hint_plan--[^/]+\.sql",k))
    need(len(sql)==COUNTS[n],"HINT_EARLY_EXACT_MANIFEST_SQL_COUNT")
    return {"sourceC":fact(get("pg_hint_plan.c")),"noticeMembers":docs,"installSqlControl":{CONTROL:fact(c),**{"share/extension/"+k:fact(get(k)) for k in sql}}}
def acquire_source(root,work,prior,slot,git):
    r=route(slot);source_reference(root,prior,slot)
    up=pathlib.Path(work)/"upstream";up.mkdir(exist_ok=False)
    git(up,"init","--quiet");git(up,"fetch","--quiet","--depth=1","--no-tags","--no-recurse-submodules",URL,r["source_commit"],timeout=180)
    git(up,"checkout","--quiet","--detach",r["source_commit"])
    tree,roster=b.verify_git_tree(up,r["source_commit"],git)
    return up,{"status":"ACTUAL_PINNED_GIT_TREE_CHECKOUT_MATCH","actualGitCheckoutVerified":True,
      "actualCommit":r["source_commit"],"actualTree":tree,"matchedSourceFiles":len(roster),"sourceRosterSha256":sha(canon(roster)),
      "plannedSourceReferenceSha256":sha(canon(prior)+b"\n"),"actualPackageInputFacts":package_source_facts(root,up,roster,slot),
      "candidateAdapter":ADAPTER,"formalBindingCount":0}
def sdk_before(pgroot,slot,source):
    route(slot);p=pathlib.Path(pgroot)
    need(all(not (p/x).exists() and not (p/x).is_symlink() for x in [DLL]+list(source["actualPackageInputFacts"]["installSqlControl"])),
      "HINT_EARLY_NO_OWN_INSTALL_BEFORE_BUILD")
    return fact(local(p/"lib/postgres.lib"))
def observe_diagnostic(root,slot,raw,source,readback,pgroot,before,upstream,core):
    r=route(slot);manifest(root,slot);s=readback["stage"];result=readback["result"];p=pathlib.Path(pgroot)
    need(readback["slot"]==slot and readback["mode"]=="BUILD_COMPARE" and readback["formalBindingCount"]==0
      and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False and result["buildExit"]==0
      and s["packageBytes"]==len(raw) and s["packageSha256"]==sha(raw) and source["actualGitCheckoutVerified"] is True
      and source["actualCommit"]==r["source_commit"],"ACTUAL_HINT_EARLY_DIAGNOSTIC_IDENTITY")
    facts=source["actualPackageInputFacts"];docs=facts["noticeMembers"];sql=facts["installSqlControl"]
    need(before==fact(local(p/"lib/postgres.lib")) and facts["sourceC"]==fact(local(pathlib.Path(upstream)/"pg_hint_plan.c")),"ACTUAL_HINT_EARLY_PRESERVED_INPUTS")
    actual_core=core["actualStaticReceipt"]["actual"]
    need(actual_core["archive"]=={"bytes":core_pin(slot)["bytes"],"sha256":core_pin(slot)["sha256"]},"ACTUAL_HINT_EARLY_CORE_RECEIPT_JOIN")
    install=[DLL]+list(sql)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(z.testzip() is None and len(names)==len(set(names)) and
           set(names)-{"PACKAGE-INFO.json","PACKAGE-INFO.txt"}==set(docs)|set(install),"HINT_EARLY_ACTUAL_PACKAGE_ROSTER")
        noticed={n:fact(z.read(n)) for n in docs};packed={n:z.read(n) for n in install}
    need(noticed==docs and packed=={n:local(p/n) for n in install} and {n:fact(packed[n]) for n in sql}==sql,
      "ACTUAL_HINT_EARLY_OWNED_INSTALL_AND_NOTICE")
    exports=b.bigm_named_exports(packed[DLL]);need(exports.get("Pg_magic_func") is True and exports.get("_PG_init") is True,"ACTUAL_HINT_EARLY_DLL_EXPORTS")
    return {"status":"MATCH_HINT_EARLY_OWNED_INSTALL_AND_NOTICE_BYTES_DIAGNOSTIC_ONLY","slot":slot,"actualUnsignedInner":fact(raw),
      "actualInstalledMembers":{n:fact(x) for n,x in packed.items()},"actualNamedExportCount":len(exports),"actualPeMachine":"AMD64",
      "verifiedDocumentationMembers":noticed,"actualCoreRequiredMembers":actual_core["requiredMembers"],"actualRuntimeCertified":False,
      "generationComparisonClaimed":False,"actualFinalMetadataBinding":False,"formalBindingCount":0}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("op",choices=("source-reference",));p.add_argument("--slot",choices=SLOTS,required=True);p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args()
    raw=canon(planned_reference(ROOT,a.slot))+b"\n"
    with a.out.open("xb") as f:f.write(raw)
    print(json.dumps({"slot":a.slot,"sourceReferenceSha256":sha(raw),"actualGitCheckoutVerified":False,"formalBindingCount":0}))
if __name__=="__main__":main()
