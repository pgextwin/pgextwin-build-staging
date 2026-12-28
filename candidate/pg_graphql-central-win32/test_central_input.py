#!/usr/bin/env python3
"""Offline checks for the existing pg_graphql candidate inputs; no build or dispatch."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tomllib

HERE = Path(__file__).resolve().parent

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git(root, *argv):
    return subprocess.check_output(["git", "-C", str(root), *argv]).decode().strip()

def lock_rows(raw, expected):
    if sha(raw) != expected["lockSha256"]:
        raise ValueError("Cargo.lock digest mismatch")
    rows = tomllib.loads(raw.decode())["package"]
    if len(rows) != expected["lockPackages"]:
        raise ValueError("Cargo.lock row count mismatch")
    return rows

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--inventory-projection", type=Path)
    args=parser.parse_args()
    c=json.loads((HERE/"central-input.json").read_bytes())
    decl=json.loads((HERE/"extension.template.json").read_bytes())
    assert git(args.source,"rev-parse","HEAD")==c["sourceCommit"]
    paths={"Cargo.toml":c["manifestGitBlob"],"Cargo.lock":c["lockGitBlob"],
           "LICENSE":c["licenseGitBlob"],"pg_graphql.control":c["controlGitBlob"]}
    for path, blob in paths.items():
        assert git(args.source,"hash-object","--",path)==blob
    assert sha((args.source/"LICENSE").read_bytes())==c["licenseSha256"]
    raw=(args.source/"Cargo.lock").read_bytes()
    rows=lock_rows(raw,c)
    try:
        lock_rows(raw+b"x",c)
    except ValueError:
        pass
    else:
        raise AssertionError("damaged lock accepted")
    cargo=tomllib.loads((args.source/"Cargo.toml").read_text())
    assert cargo["package"]["version"]==c["version"] and cargo["dependencies"]["pgrx"]=="="+c["pgrx"]
    assert decl["postgresql"]["majors"]==c["majors"]==[15,16,17,18]
    assert all("pg"+str(pg) in cargo["features"] for pg in c["majors"])
    assert "pg19" not in cargo["features"] and c["dispatchMajor"]==18
    assert decl["build"]["toolchain"]["pgrxVersion"]==c["pgrx"]
    assert len(c["inventory"]["namedNoticePins"])==15
    assert len(set(row["name"] for row in c["inventory"]["namedNoticePins"]))==15
    assert all(row["noticeSha256"]==c["noticeSha256"] and row["aboutJsonSha256"]==c["aboutJsonSha256"]
               and row["zipMembers"]==c["priorCandidateZipMembers"] for row in c["receipts"])
    assert sorted(row["major"] for row in c["receipts"])==c["majors"]
    assert {row["destination"] for row in decl["packaging"]["files"]}=={
        "lib/pg_graphql.dll","share/extension/pg_graphql.control","share/extension/pg_graphql--1.6.3.sql"}
    assert all(row["targets"]==["install","zip"] for row in decl["packaging"]["files"])
    assert decl["license"]["files"][0]["upstreamPath"]=="LICENSE"
    assert decl["license"]["files"][1]["sha256"]==c["noticeSha256"]
    assert not c["formalPackageReady"] and not c["formalLicenseSelection"] and not c["formalInclusion"]
    if args.inventory_projection:
        inventory=json.loads(args.inventory_projection.read_bytes())
        actual={("registry:" if row.get("source") else "workspace:")+row["name"]+"@"+row["version"]:
                row.get("checksum") for row in rows}
        assert actual==inventory["checksumRows"] and len(actual)==282
        assert inventory["namedNoticePins"]==c["inventory"]["namedNoticePins"]
        print("Existing inventory exact lock identities/checksums 282/282 and named notice pins 15/15")
    print("Source commit/blobs 4/4, fixed lock 282 rows, tamper rejected, PG15-18 scope, receipt identities 4/4, central template exact")

if __name__=="__main__":
    main()
