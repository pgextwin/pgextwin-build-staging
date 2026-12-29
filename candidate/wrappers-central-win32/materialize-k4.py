#!/usr/bin/env python3
"""Materialize wrappers' measured candidate K4 license inputs in a new local directory.

No repository writes, GitHub calls, signing, deployment, or formal inclusion.
Existing Build verifier consumes only the standard license-files entry schemas.
The source-only fragment is intentionally not a complete extension manifest.
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PINS=json.loads((ROOT/"k4-auth0-pg18-input.json").read_text(encoding="utf-8"))
NOTICE_REPO_PATH="licenses/THIRD-PARTY-NOTICES.md"
# Expected candidate adapter output path, to be connected by the actual adapter.
# Existing K4 checks both the pinned packaging blob and the generated build file.
NOTICE_GENERATED_PATH="Release/THIRD_PARTY_NOTICES.txt"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def git(root,*args):
    return subprocess.check_output(["git","--no-replace-objects","-C",str(root),*args])

def git_blob_id(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

def load_source_licenses(upstream):
    """Verify fixed Git objects and staged candidate counterparts, not filtered checkout bytes."""
    commit=git(upstream,"rev-parse","HEAD").decode().strip()
    if commit!=PINS["source"]["commit"]:
        raise ValueError("upstream HEAD does not match wrappers fixed source")
    lock=git(upstream,"show",f"{commit}:Cargo.lock")
    if (git_blob_id(lock)!=PINS["source"]["lockGitBlob"]
            or sha(lock)!=PINS["source"]["lockSha256"]):
        raise ValueError("fixed wrappers Cargo.lock differs")
    result=[]
    for entry in PINS["sourceLicensePins"]:
        original=git(upstream,"show",f"{commit}:{entry['upstreamPath']}")
        if (len(original)!=entry["bytes"] or git_blob_id(original)!=entry["gitBlob"]
                or sha(original)!=entry["sha256"]):
            raise ValueError("upstream license bytes differ: "+entry["upstreamPath"])
        stored=(ROOT/entry["repositoryPath"]).read_bytes()
        if stored!=original:
            raise ValueError("candidate license bytes differ: "+entry["repositoryPath"])
        result.append((entry,original))
    return result

def materialize(upstream,output,notice_original=None):
    wires=load_source_licenses(upstream)
    notice=None
    if notice_original is not None:
        if not notice_original.is_file() or notice_original.is_symlink():
            raise ValueError("candidate notice original must be an ordinary file")
        notice=notice_original.read_bytes()
        if not notice or sha(notice)!=PINS["noticeObservation"]["sha256"]:
            raise ValueError("candidate notice original does not match measured Auth0 PG18 receipt SHA-256")
    # Every check precedes writes; never modify a previously existing directory.
    output.mkdir(parents=False,exist_ok=False)
    entries=[]
    rows=[]
    for entry,data in wires:
        out=output/entry["repositoryPath"]
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(data)
        entries.append({"repositoryPath":entry["repositoryPath"],"upstreamPath":entry["upstreamPath"]})
        rows.append({"source":"license","path":entry["repositoryPath"],"destination":entry["destination"],"targets":["zip"]})
    (output/"source-license-files.json").write_text(json.dumps(entries,indent=2)+"\n",encoding="utf-8",newline="\n")
    (output/"source-package-license-rows.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8",newline="\n")
    if notice is not None:
        (output/NOTICE_REPO_PATH).write_bytes(notice)
        all_entries=entries+[{"origin":"build","repositoryPath":NOTICE_REPO_PATH,
                             "generatedSource":"buildOutput","generatedPath":NOTICE_GENERATED_PATH,
                             "sha256":PINS["noticeObservation"]["sha256"]}]
        all_rows=rows+[{"source":"license","path":NOTICE_REPO_PATH,
                         "destination":"THIRD-PARTY-NOTICES.md","targets":["zip"]}]
        (output/"candidate-license-files.json").write_text(json.dumps(all_entries,indent=2)+"\n",encoding="utf-8",newline="\n")
        (output/"candidate-package-license-rows.json").write_text(json.dumps(all_rows,indent=2)+"\n",encoding="utf-8",newline="\n")
    observation={
        "candidateOnly":True,"sourceLicensesMaterialized":len(entries),
        "noticeOriginalSupplied":notice is not None,
        "candidateLicenseFragmentMaterialized":notice is not None,
        "noticeBytes":len(notice) if notice is not None else None,
        "noticeSha256":sha(notice) if notice is not None else None,
        "centralGeneratedNoticeActuallyVerified":False,
        "formalDistributedClosureAccepted":False,"centralRuntimeReady":False,
        "formalIncluded":False,
    }
    (output/"materialization-result.json").write_text(json.dumps(observation,indent=2)+"\n",encoding="utf-8",newline="\n")
    return observation

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--upstream",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True,help="new local scratch directory")
    p.add_argument("--notice-original",type=Path,help="exact existing candidate generated notice; no fetch")
    a=p.parse_args()
    result=materialize(a.upstream.resolve(),a.output,a.notice_original)
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
