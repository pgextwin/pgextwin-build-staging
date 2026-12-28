#!/usr/bin/env python3
"""Build a candidate lock-level inventory, not a distributed-binary notice verdict."""
import argparse
import concurrent.futures
import hashlib
import io
import json
import re
import tarfile
import tomllib
import urllib.error
import urllib.request

PINNED = {
    "pg_graphql": {
        "upstream": "supabase/pg_graphql",
        "version": "1.6.3",
        "commit": "b0f17eb181ada671a6902a429796a7cee5c49d1d",
        "lock_blob": "15ed6cb9c34c1e3a6053f6d26376136dcabc793f",
        "root_license_blob": "8c33ac148d15b3fe25a250ad517252b2c184e445",
        "root_manifest_blob": "3df483620468f734777faa804b18bd2ab292d6ae",
        "lock_rows": 282,
        "candidate_pr": 1778,
        "candidate_input_commit": "d6980e0486710a742d6c3adf557139ae25a5d6c9",
    },
    "pg_jsonschema": {
        "upstream": "supabase/pg_jsonschema",
        "version": "0.3.4",
        "commit": "cbe74b570d38aa0c4d42914e7a118bcb3adaee7a",
        "lock_blob": "713e77fd7f91ab83c6ec6eaf88d3bdd95c4c6fee",
        "root_license_blob": "79a3213f44e8da136230ab6b003b9f207b951e35",
        "root_manifest_blob": "3e65ac537336a3708565aab6ff041ebaa7b43e79",
        "lock_rows": 269,
        "candidate_pr": 1776,
        "candidate_input_commit": "e5d2c36af3b7143881558e6b57256c3ba90f30b3",
    },
    "vectorscale": {
        "upstream": "timescale/pgvectorscale",
        "version": "0.9.1",
        "commit": "9d9851ce9966f01cdbbdc80e510d4938e3cd26bf",
        "lock_blob": None,
        "root_license_blob": "96649f79774026ea468940e6957955db7ab97c82",
        "root_manifest_blob": "c5ab9b6acd8b774c16ea37a8826b947e5bb4a659",
        "lock_rows": None,
        "candidate_pr": 1777,
        "candidate_input_commit": "286a5058feb1cf41d8af6e928cff28d047548d59",
        "runner_lock_mode": "generate-and-freeze-in-run",
        "runner_artifact_contents": "receipt only; when successful, lock SHA-256 and row count, not lock bytes",
    },
}
REGISTRY = "registry+https://github.com/rust-lang/crates.io-index"
# SPDX identifiers whose usual redistribution text calls for retention of
# copyright/license/attribution information in some form. This is a
# conservative indication, never a choice of an OR branch or a release gate.
RETAIN = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC",
          "Unicode-3.0", "Unicode-DFS-2016",
          "PostgreSQL", "OpenSSL", "NCSA", "BSD-3-Clause-Clear",
          "Apache-1.1", "BSD-2-Clause-Patent", "MIT-CMU"}
SCOPE_REVIEW = {"Zlib", "BSL-1.0", "MPL-2.0", "HPND", "HPND-sell-variant", "OpenSSL-SSLeay"}
NO_GENERAL_NOTICE = {"0BSD", "MIT-0", "CC0-1.0", "Unlicense"}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def git_blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def get(url):
    request=urllib.request.Request(url,headers={"User-Agent":"pgextwin-lock-inventory/1 (candidate readonly)"})
    with urllib.request.urlopen(request,timeout=35) as response:
        return response.read()

def upstream_url(pin,path):
    return f"https://raw.githubusercontent.com/{pin['upstream']}/{pin['commit']}/{path}"

def notice_indication(license_expr, special_files=()):
    if not license_expr:
        return "unknown"
    # An alternative license is not exercised by this inventory. Unknown
    # identifiers/exceptions are review, not a guessed legal determination.
    terms=set(re.findall(r"[A-Za-z0-9][A-Za-z0-9.+-]*",license_expr))
    terms -= {"AND","OR"}
    if "WITH" in terms or not terms or terms-(RETAIN|NO_GENERAL_NOTICE|SCOPE_REVIEW):
        return "review-expression-if-distributed"
    if terms & SCOPE_REVIEW:
        return "review-license-specific-scope-if-distributed"
    if terms <= RETAIN:
        return "retain-if-distributed"
    if special_files:
        return "review-notice-file-if-distributed"
    if terms <= NO_GENERAL_NOTICE:
        return "no-general-retention-indicated-review-if-distributed"
    return "review-choice-if-distributed"

def identify_pinned_root_license(manifest_package, license_bytes):
    expr=manifest_package.get("license")
    if expr:
        return expr,"Cargo.toml package.license","license-expression-read"
    first=[s.strip() for s in license_bytes.decode("utf-8").splitlines()[:12] if s.strip()]
    if first[:2]==["Apache License","Version 2.0, January 2004"]:
        return "Apache-2.0","fixed upstream LICENSE version heading","license-text-heading-read"
    return None,"fixed upstream LICENSE (unclassified)","license-file-only-unclassified"

def read_crate(pkg, get_bytes=get):
    name,version= pkg["name"],pkg["version"]
    url=f"https://static.crates.io/crates/{name}/{name}-{version}.crate"
    row={"name":name,"version":version,"source":REGISTRY,"lock_checksum":pkg["checksum"],
         "archive_url":url,"archive_sha256":None,"archive_bytes":None,
         "license":None,"license_file":None,"license_files":[],"notice_indication":"unknown"}
    try:
        data=get_bytes(url)
        row["archive_sha256"]=sha(data);row["archive_bytes"]=len(data)
        if row["archive_sha256"]!=row["lock_checksum"]:
            row["status"]="checksum_mismatch"
            return row
        prefix=f"{name}-{version}/"
        with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as tf:
            manifest=tf.extractfile(prefix+"Cargo.toml").read()
            p=tomllib.loads(manifest.decode("utf-8"))["package"]
            if (p["name"],p["version"]) != (name,version):
                row["status"]="manifest_identity_mismatch"
                return row
            row["manifest_sha256"]=sha(manifest)
            row["license"]=p.get("license")
            row["license_source"]="verified .crate Cargo.toml package.license" if row["license"] else None
            row["license_file"]=p.get("license-file")
            direct=p.get("license-file")
            files=[]
            # Never extract any archive member to disk. License file paths
            # are relative to the verified crate root; include NOTICE and
            # COPYRIGHT entries, not author or notice text.
            for m in tf.getmembers():
                if not m.isfile() or not m.name.startswith(prefix):
                    continue
                rel=m.name[len(prefix):]
                if rel==direct or re.match(r"^(license|licence|copying|copyright|notice)([._-]|$)",rel.rsplit("/",1)[-1],re.I):
                    raw=tf.extractfile(m).read()
                    files.append({"path":rel,"bytes":len(raw),"sha256":sha(raw)})
            row["license_files"]=sorted(files,key=lambda f:f["path"])
        if row["license"]:
            row["status"]="license-expression-read"
        elif row["license_file"] and any(x["path"]==row["license_file"] for x in row["license_files"]):
            row["status"]="license-file-only-unclassified"
        else:
            row["status"]="license-metadata-missing"
        special=[x for x in row["license_files"] if re.match(r"^(copyright|notice)([._-]|$)",x["path"].rsplit("/",1)[-1],re.I)]
        row["notice_indication"]=notice_indication(row["license"],special)
    except urllib.error.HTTPError as e:
        row["status"]=f"archive_http_{e.code}"
    except Exception as e:
        row["status"]=f"archive_or_manifest_unavailable_{type(e).__name__}"
    return row

def collect(get_bytes=get, workers=12, attempts=2):
    sources={};unique={};root_rows={}
    for name,pin in PINNED.items():
        src={**pin,"lock_url":upstream_url(pin,"Cargo.lock"),"lock_sha256":None,"observed_lock_blob":None,"packages":None}
        sources[name]=src
        if pin["lock_blob"] is None:
            try:
                blob=get_bytes(src["lock_url"])
                src.update(lock_status="unexpected_upstream_lock",observed_lock_blob=git_blob(blob),lock_sha256=sha(blob))
            except urllib.error.HTTPError as e:
                src["lock_status"]="upstream_lock_not_present" if e.code==404 else f"upstream_lock_http_{e.code}"
            except Exception as e:
                src["lock_status"]="upstream_lock_unavailable_"+type(e).__name__
            continue
        data=get_bytes(src["lock_url"])
        if git_blob(data)!=pin["lock_blob"]:
            raise ValueError(f"{name}: upstream lock blob differs")
        packages=tomllib.loads(data.decode("utf-8"))["package"]
        if len(packages)!=pin["lock_rows"]:
            raise ValueError(f"{name}: upstream lock row count differs")
        src.update(lock_status="read",observed_lock_blob=git_blob(data),lock_sha256=sha(data),
                   lock_bytes=len(data),packages=[])
        ids=set()
        for pkg in packages:
            ident=(pkg["name"],pkg["version"],pkg.get("source"),pkg.get("checksum"))
            if ident in ids: raise ValueError("duplicate lock entry")
            ids.add(ident)
            if pkg.get("source")==REGISTRY and re.fullmatch("[0-9a-f]{64}",pkg.get("checksum","")):
                key=f"registry:{pkg['name']}@{pkg['version']}"
                if key in unique and unique[key]["checksum"]!=pkg["checksum"]:
                    raise ValueError("cross-lock registry checksum conflict")
                unique[key]=pkg
            elif pkg.get("source") is None and pkg["name"]==name and pkg["version"]==pin["version"]:
                key=f"workspace:{name}@{pkg['version']}"
                m=get_bytes(upstream_url(pin,"Cargo.toml"))
                l=get_bytes(upstream_url(pin,"LICENSE"))
                if git_blob(m)!=pin["root_manifest_blob"] or git_blob(l)!=pin["root_license_blob"]:
                    raise ValueError(f"{name}: upstream root preimage mismatch")
                p=tomllib.loads(m.decode())["package"]
                if (p["name"],p["version"])!=(pkg["name"],pkg["version"]):
                    raise ValueError(f"{name}: upstream root package mismatch")
                license,license_source,status=identify_pinned_root_license(p,l)
                root_rows[key]={"name":name,"version":pkg["version"],"source":f"https://github.com/{pin['upstream']}/tree/{pin['commit']}",
                     "manifest_sha256":sha(m),"license":license,"license_source":license_source,"manifest_license_declared":p.get("license"),"license_file":p.get("license-file"),
                     "license_files":[{"path":"LICENSE","bytes":len(l),"sha256":sha(l)}],
                     "notice_indication":notice_indication(license),"status":status}
                # License from a fixed upstream git blob is evidence even
                # if the root Cargo.toml did not declare an SPDX expression.
            else:
                key=f"unresolved:{name}:{pkg['name']}@{pkg['version']}:{len(src['packages'])}"
                root_rows[key]={"name":pkg["name"],"version":pkg["version"],"source":pkg.get("source"),
                    "license":None,"notice_indication":"unknown","status":"unhandled-lock-source",
                    "lock_checksum":pkg.get("checksum")}
            src["packages"].append(key)
    def one(kv):
        key,pkg=kv
        for n in range(attempts):
            row=read_crate(pkg,get_bytes)
            if not row["status"].startswith(("archive_http_","archive_or_manifest_unavailable_")) or n==attempts-1:
                return key,row
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        rows=dict(executor.map(one,sorted(unique.items())))
    rows.update(root_rows)
    for key,row in rows.items():
        row["lock_membership"]=[name for name,src in sources.items() if key in (src["packages"] or [])]
        row["license_named_files_status"]="present" if row.get("license_files") else "not_found_in_verified_package" if row["status"] in {"license-expression-read","license-text-heading-read","license-file-only-unclassified","license-metadata-missing"} else "unverified"
    # Scope is *all* lock entries, not Windows target closure; license notice
    # generation must later use the existing target-specific build result.
    return {"schema":"pgextwin.candidate-crate-license-inventory/v1",
        "upstream_input_pr":1763,"upstream_input_head":"fdd5352f9edaaddc08d513dc97f0811317daf48a",
        "scope":"all fixed Cargo.lock rows (includes dev/build/other-target; distribution membership unknown)",
        "target":"x86_64-pc-windows-msvc / PG17; not target-resolved",
        "notice_scope":"conservative machine indication only; no OR branch selected, license-specific scope reviewed separately, actual shipped closure unknown",
        "candidate_only":True,"formal_inclusion":False,"actual_notice_verification":False,
        "sources":sources,"crates":dict(sorted(rows.items()))}

import zipfile
def vectorscale_receipt_observation(raw):
    expected="c02f5e0a0041d9736ea32c478321601d489d5cc49873e1a86f2871f3fa573406"
    if len(raw)!=522 or sha(raw)!=expected:
        raise ValueError("vectorscale artifact byte/digest mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.namelist()!=["candidate-probe-receipt.json"]:
            raise ValueError("vectorscale artifact unexpected member set")
        j=json.loads(z.read(z.namelist()[0]).decode("utf-8-sig"))
    if j["extension"]!="vectorscale" or j["sourceCommit"]!=PINNED["vectorscale"]["commit"] or not j["candidateOnly"]:
        raise ValueError("vectorscale receipt identity mismatch")
    lock=j.get("lock")
    if lock!={"mode":"generate-and-freeze-in-run","packages":306,"sha256":"d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e"}:
        raise ValueError("vectorscale lock receipt differs")
    return {"run_id":52309303073,"artifact_id":18055198886,"artifact_bytes":len(raw),"artifact_sha256":sha(raw),
        "head":PINNED["vectorscale"]["candidate_input_commit"],"archive_members":["candidate-probe-receipt.json"],
        "receipt_stage":j["stage"],"receipt_success":j["success"],"generated_lock_sha256":lock["sha256"],
        "generated_lock_rows":lock["packages"],"generated_lock_bytes_supplied":False,
        "license_inventory_rows_supplied":0,"missing_rows":lock["packages"],
        "reason":"runner-generated lock is digest/count only; crate names, exact versions, sources and checksums absent"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--workers",type=int,default=12,choices=range(1,25))
    p.add_argument("--attempts",type=int,default=2,choices=(1,2,3))
    p.add_argument("--vectorscale-receipt-zip",type=argparse.FileType("rb"))
    args=p.parse_args()
    result=collect(workers=args.workers,attempts=args.attempts)
    if args.vectorscale_receipt_zip:
        result["sources"]["vectorscale"]["runner_observation"]=vectorscale_receipt_observation(args.vectorscale_receipt_zip.read())
    print(json.dumps(result,ensure_ascii=False,separators=(",",":")))
if __name__=="__main__":
    main()
