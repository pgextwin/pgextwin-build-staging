#!/usr/bin/env python3
"""Materialize the exact production Build definition from the measured NOTICE-only artifact.
Only writes a new caller-owned output directory; never fetches, dispatches, publishes, or signs.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"extension"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read_member(root,name):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+",name) or name in (".",".."):
        raise ValueError("unexpected evidence member name")
    p=root/name
    if p.is_symlink() or not p.is_file():
        raise ValueError("evidence member missing or nonregular")
    return p.read_bytes()

def verified_inputs(notice_dir, config, head, run):
    if not re.fullmatch(r"[0-9a-f]{40}",head) or not re.fullmatch(r"[0-9]+",run):
        raise ValueError("exact notice-producing HEAD and Run required")
    facts=json.loads(read_member(notice_dir,"notice-evidence.json"))
    expected={"candidateHead":head,"runId":run,"pgMajor":18,
              "target":"x86_64-pc-windows-msvc","feature":"pg18",
              "sourceCommit":config["sourceCommit"],"lockSha256":config["lockSha256"],
              "lockPackages":config["lockPackages"],"rust":config["rust"],
              "about":config["cargoAbout"],"deny":config["cargoDeny"],
              "licenseTextCount":config["notice"]["licenseTexts"],
              "aboutJsonSha256":config["notice"]["aboutJsonSha256"],
              "aggregateSha256":config["notice"]["aggregateSha256"],
              "rootLicenseSha256":config["rootLicenseSha256"],
              "candidatePolicyOnly":True,"rawArchiveUploaded":False,"packageUploaded":False}
    if any(facts.get(k)!=v for k,v in expected.items()):
        raise ValueError("fixed NOTICE artifact identity differs")
    pins={p["name"]:p for p in config["inventory"]["possibleNamedPins"]}
    named=facts["namedNotices"]
    if len(named)!=config["priorNative"]["licenseMembers"]-2 or facts["namedNoticeCount"]!=len(named):
        raise ValueError("measured named notice count differs")
    names=[p["name"] for p in named]
    if len(set(names))!=len(names) or any(pins.get(p["name"])!=p for p in named):
        raise ValueError("unbound or duplicate named notice")
    required={"notice-evidence.json","UPSTREAM-LICENSE","THIRD_PARTY_NOTICES.txt",*names}
    if not notice_dir.is_dir() or notice_dir.is_symlink() or {p.name for p in notice_dir.iterdir()}!=required:
        raise ValueError("artifact content roster differs")
    aggregate=read_member(notice_dir,"THIRD_PARTY_NOTICES.txt")
    root=read_member(notice_dir,"UPSTREAM-LICENSE")
    if (sha(aggregate)!=config["notice"]["aggregateSha256"] or len(aggregate)!=facts["aggregateBytes"]
            or sha(root)!=config["rootLicenseSha256"]):
        raise ValueError("root or aggregate NOTICE bytes differ")
    members={"THIRD_PARTY_NOTICES.txt":aggregate}
    for pin in named:
        body=read_member(notice_dir,pin["name"])
        if len(body)!=pin["bytes"] or sha(body)!=pin["sha256"]:
            raise ValueError("named notice text bytes differ")
        members[pin["name"]]=body
    return facts,root,members

def definition(config,members):
    license_rows=[{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}]
    files=[{"source":"buildOutput","path":"Release/"+Path(name).name,"destination":name,"targets":["install","zip"]}
            for name in config["oldPaths"]]
    files.append({"source":"license","path":"licenses/LICENSE","destination":"licenses/UPSTREAM-LICENSE","targets":["zip"]})
    for name,body in sorted(members.items()):
        path="licenses/"+name
        license_rows.append({"origin":"build","repositoryPath":path,"generatedSource":"buildOutput",
                       "generatedPath":path,"sha256":sha(body)})
        files.append({"source":"license","path":path,"destination":path,"targets":["zip"]})
    if len(license_rows)!=config["priorNative"]["licenseMembers"] or len(files)!=config["priorNative"]["zipMembers"]:
        raise ValueError("existing license/package roster differs")
    return {"schemaVersion":1,"name":"pg_jsonschema",
            "upstream":{"repository":config["upstreamRepo"],"ref":config["sourceTag"],"version":config["version"],"commit":config["sourceCommit"]},
            "postgresql":{"majors":[15,16,17,18]},"windows":{"architecture":"x64"},
            "build":{"distribution":"dll-sql","toolchain":{"kind":"pgrx","pgrxVersion":config["pgrx"],"rustToolchain":config["rust"]}},
            "adapter":{"path":"adapter.ps1"},
            "packaging":{"files":files,"packageInfo":["pg_jsonschema {version}",
                         "Upstream repository: {upstreamRepository}","Upstream ref: {upstreamRef}","Upstream commit: {upstreamCommit}",
                         "PostgreSQL major: {pgMajor}","PostgreSQL tested: {pgTested}","Architecture: {architecture}",
                         "License: Apache-2.0; licenses/UPSTREAM-LICENSE and licenses/THIRD_PARTY_NOTICES.txt"]},
            "tests":{"contract":"tests/test-contract.json","smokeTest":"tests/smoke-test.ps1"},
            "license":{"verifyAgainstUpstream":True,"files":license_rows},
            "watch":{"strategy":"releases","prereleases":False,"stableTagPattern":r"^v(?P<version>[0-9]+\.[0-9]+\.[0-9]+)$"}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--notice-dir",required=True,type=Path);p.add_argument("--expected-head",required=True)
    p.add_argument("--expected-run",required=True);p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    config=json.loads((SOURCE/"central-input.json").read_bytes())
    facts,root,members=verified_inputs(a.notice_dir,config,a.expected_head,a.expected_run)
    if (SOURCE/"licenses/LICENSE").read_bytes()!=root:
        raise ValueError("actual root license differs from fixed committed upstream source")
    decl=definition(config,members)
    if a.out.exists() or a.out.is_symlink():
        raise ValueError("production output must be new")
    shutil.copytree(SOURCE,a.out)
    for name,body in members.items():
        (a.out/"licenses"/name).write_bytes(body)
    (a.out/"extension.json").write_text(json.dumps(decl,indent=2)+"\n",encoding="utf-8",newline="\n")
    config["productionTemplateReady"]=True
    config["notice"]["persistentBodySupplied"]=True
    (a.out/"central-input.json").write_text(json.dumps(config,indent=2)+"\n",encoding="utf-8",newline="\n")
    (a.out/"notice-evidence.json").write_text(json.dumps(facts,indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
    print("pg_jsonschema production definition: PG15-18; 14 K4 references; 3 install/17 mapped ZIP members; normal finalizer adds 2 metadata members.")

if __name__=="__main__":
    main()
