#!/usr/bin/env python3
"""Check exact public candidate bytes and the existing resolver boundary, not formal adoption."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

def sha(content):
    return hashlib.sha256(content).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, required=True)
    source = p.parse_args().source
    c = json.loads((HERE/"static-central-input.json").read_bytes())
    m = json.loads((HERE/"extension.template.json").read_bytes())
    assert c["candidateOnly"] and not c["formalInclusion"] and not c["formalLicenseSelection"]
    assert c["dictionaryRedistributionDecision"]=="unchanged-pending"
    assert git(source,"rev-parse","HEAD")==c["source"]["commit"]
    assert git(source/"libjieba","rev-parse","HEAD")==c["source"]["submoduleCommit"]
    assert git(source,"hash-object","--","LICENSE")==c["source"]["licenseBlob"]
    assert git(source,"hash-object","--","pg_jieba.sql")==c["source"]["sqlBlob"]
    for rel,blob in c["source"]["dictionaryGitBlobs"].items():
        assert git(source/"libjieba","hash-object","--",rel)==blob
    assert not (source/"pg_jieba--1.1.0.sql").exists()
    assert len(c["licenseRefs"])==5
    for row in c["licenseRefs"]:
        name=row["name"]
        original=subprocess.check_output(["git","-C",str(REPO),"cat-file","blob","HEAD:extensions/pg_jieba/licenses/"+name])
        supplied=(HERE/"licenses"/name).read_bytes()
        assert sha(supplied)==row["sha256"] and len(supplied)==row["bytes"]
        assert supplied==original
        assert git(REPO,"rev-parse","HEAD:extensions/pg_jieba/licenses/"+name)==row["baselineBlob"]
    assert (HERE/"licenses/LICENSE").read_bytes()==(source/"LICENSE").read_bytes()
    assert m["build"]["distribution"]=="dll-sql"
    assert m["packaging"]["sqlVersion"]=="1.1.0"
    assert m["packaging"]["sqlExtensionName"]=="pg_jieba"
    rows=m["packaging"]["files"]
    assert len(rows)==13
    actual=[row["destination"] for row in rows if "install" in row["targets"]]
    assert actual==c["installDestinations"] and len(actual)==8
    assert all(row["source"]=="buildOutput" and row["path"]=="Release/"+row["destination"]
               for row in rows if "install" in row["targets"])
    licenses=m["license"]["files"]
    assert licenses[0]=={"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}
    assert licenses[1:]==[{"repositoryPath":"licenses/"+r["name"],"origin":"packaging","sha256":r["sha256"]}
                          for r in c["licenseRefs"][1:]]
    assert [row["destination"] for row in rows if row["source"]=="license"]==[r["zipPath"] for r in c["licenseRefs"]]
    assert sum("zip" in row["targets"] for row in rows)==13 and c["originalZipMembers"]==14
    assert [n for n in actual if n.startswith("share/tsearch_data/")]==c["centralResolver"]["unacceptedInstallDestinations"]
    # The existing production classifier does not contain this layout; never hide the dictionary rows.
    resolver=(REPO/"scripts/windows-package.ps1").read_text()
    assert "^(?:share/extension|lib|bin)/" in resolver and "Invalid install destination" in resolver
    assert not c["centralResolver"]["formalReady"]
    assert (HERE/"tests/test-contract.json").is_file()
    print("Actual public source/dictionary blobs 7/7, static license references 5/5; original ZIP14 = 8 install + 5 license + metadata; central map retains all 5 blocked dictionaries without claiming formal ready")

if __name__=="__main__":
    main()
