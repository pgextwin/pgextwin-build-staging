#!/usr/bin/env python3
"""Supplement #1784 only from the byte-exact historical vectorscale lock."""
import argparse
import concurrent.futures
import hashlib
import json
import re
import tomllib
from collections import Counter
from pathlib import Path

import license_inventory as base

PINS = json.loads(r'''{
  "extension": "vectorscale",
  "upstreamRepo": "timescale/pgvectorscale",
  "commit": "9d9851ce9966f01cdbbdc80e510d4938e3cd26bf",
  "originalLockSha256": "d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e",
  "originalPackageRows": 306,
  "baseInventory": {
    "pr": 1784,
    "head": "cbbffe2e8464f180be928ab9b60be07a8196f367",
    "blob": "6d1a7d67e6a025b77ebdb38deb13eaa36df09cd3",
    "generatorBlob": "b6245ed8fcc4c0d9c380c7c2cae946da26f51b8a"
  },
  "rootLicense": {
    "path": "LICENSE",
    "blob": "96649f79774026ea468940e6957955db7ab97c82",
    "sha256": "1fb31b095ba8b0188bc2c7eaff8d69028c2f4cfb19aaf8bd463121e7008f1e83"
  },
  "localManifests": {
    "vectorscale": {
      "version": "0.9.1",
      "path": "pgvectorscale/Cargo.toml",
      "blob": "214454530edf863a60a9d68734765895bd982799"
    },
    "pgvectorscale_derive": {
      "version": "0.1.0",
      "path": "pgvectorscale/pgvectorscale_derive/Cargo.toml",
      "blob": "7887db3e7236e6626ae30863bec194aa8ba3d799"
    }
  },
  "receipts": [
    {
      "run": 52309303073,
      "head": "286a5058feb1cf41d8af6e928cff28d047548d59",
      "artifact": 18055198886,
      "bytes": 522,
      "sha256": "c02f5e0a0041d9736ea32c478321601d489d5cc49873e1a86f2871f3fa573406"
    },
    {
      "run": 52344440991,
      "head": "c2b5d9b447b1d201d566bcfdccea341d05e745e1",
      "artifact": 18070648840,
      "bytes": 995,
      "sha256": "d6c86dc73f3898b10c0f0bdeb3301093ec4b3c83cf0d5816d355f6326822a5ee"
    },
    {
      "run": 52348674193,
      "head": "69517823ead3e55751d02c9d0c00422b4fb39304",
      "artifact": 18074050966,
      "bytes": 996,
      "sha256": "b278cda58eff8ceafa2fa0bbb6b4d5891047474e844f282ebe99a20c8754eb35"
    },
    {
      "run": 52352033734,
      "head": "d571948cbdf5b275c4bc4854f2e3d266dc6ac9be",
      "artifact": 18074773210,
      "bytes": 999,
      "sha256": "49927cb8010ec3ca18a82af2775af7e3c24d6427045e522599b80a57d8be6cb3"
    },
    {
      "run": 52355376615,
      "head": "27532e46c9d6da9da61b3c9bc8ad9485d8be7ad0",
      "artifact": 18076291836,
      "bytes": 999,
      "sha256": "cf0115d7a1b2566f4746a91a6305a0a44ba21dd2ec1149d6d0da22669061aeea"
    }
  ],
  "toolchain": {
    "cargo": "1.96.0 (30a34c682 2026-05-25)",
    "rustc": "1.96.0 (ac68faa20 2026-05-25)",
    "reconstructionHost": "x86_64-unknown-linux-gnu",
    "cargoArchiveSha256": "dee75c3c8f9f600ad75bc0c93249e767d3047845a4dd668327ce43ab039ba266",
    "rustcArchiveSha256": "7d7fa1d0cfb0fab71a956bb78f41107202c17f30ab56c45288e869a37fd9633d",
    "stdArchiveSha256": "c09c7c646248f14f473f5f7a029af15ee57c3a9f9bc93dfa72d9621938586b82"
  }
}''')
REGISTRY = base.REGISTRY


def require(value, message):
    if not value:
        raise ValueError(message)


def validate_lock(raw):
    require(base.sha(raw) == PINS["originalLockSha256"], "historical lock SHA-256 differs")
    packages = tomllib.loads(raw.decode("utf-8"))["package"]
    require(len(packages) == PINS["originalPackageRows"], "historical lock row count differs")
    ids = [(p["name"], p["version"], p.get("source")) for p in packages]
    require(len(ids) == len(set(ids)), "duplicate historical package identity")
    return packages


def fixed_source(path, blob, getter=base.get, source_dir=None):
    url = "https://raw.githubusercontent.com/" + PINS["upstreamRepo"] + "/" + PINS["commit"] + "/" + path
    raw = (source_dir / path).read_bytes() if source_dir is not None else getter(url)
    require(base.git_blob(raw) == blob, "fixed local source blob differs: " + path)
    return raw


def local_license_rows(packages, getter, source_dir=None):
    root_pin = PINS["rootLicense"]
    license_bytes = fixed_source(root_pin["path"], root_pin["blob"], getter, source_dir)
    require(base.sha(license_bytes) == root_pin["sha256"], "root license differs from candidate receipt")
    require(license_bytes.decode("utf-8").splitlines()[0].strip() == "The PostgreSQL License",
            "fixed local license heading differs")
    result = {}
    for pkg in packages:
        if pkg.get("source") is not None:
            continue
        pin = PINS["localManifests"].get(pkg["name"])
        require(pin is not None and pin["version"] == pkg["version"], "unexpected local package")
        raw = fixed_source(pin["path"], pin["blob"], getter, source_dir)
        meta = tomllib.loads(raw.decode("utf-8"))["package"]
        require((meta["name"], meta["version"]) == (pkg["name"], pkg["version"]), "local crate identity differs")
        require(meta.get("license") in (None, "PostgreSQL"), "local license metadata contradicts fixed root text")
        result[pkg["name"]] = {
            "name": pkg["name"], "version": pkg["version"], "source": None,
            "license": "PostgreSQL", "noticeIndication": base.notice_indication("PostgreSQL"),
            "status": "fixed-root-license-heading-and-candidate-binding",
            "evidence": {"mode": "fixed-upstream-local", "manifestGitBlob": pin["blob"],
                         "manifestSha256": base.sha(raw), "rootLicenseGitBlob": root_pin["blob"],
                         "rootLicenseSha256": root_pin["sha256"], "candidateReceiptBinding": True},
        }
    require(set(result) == set(PINS["localManifests"]), "local workspace package coverage differs")
    return result


def compact_registry(pkg, record, origin):
    # The existing collector verifies each archive against the Cargo checksum
    # before reading manifest/license files. Keep mechanical evidence only.
    valid = (record.get("archive_sha256") == pkg["checksum"]
             and record.get("lock_checksum") == pkg["checksum"])
    evidence = {
        "mode": origin,
        "lockChecksum": pkg["checksum"],
        "archiveSha256": record.get("archive_sha256"),
        "archiveBytes": record.get("archive_bytes"),
        "manifestSha256": record.get("manifest_sha256"),
        "namedLicenseFiles": len(record.get("license_files", [])),
    }
    if origin == "reuse-fixed-pr1784":
        evidence["sourceKey"] = f"registry:{pkg['name']}@{pkg['version']}"
    return {
        "name": pkg["name"], "version": pkg["version"], "source": REGISTRY,
        "license": record.get("license") if valid else None,
        "noticeIndication": record.get("notice_indication", "unknown") if valid else "unknown",
        "status": record.get("status", "unverified") if valid else record.get("status", "unverified-archive"),
        "evidence": evidence,
    }


def build_inventory(raw_lock, existing_raw, workers=16, getter=base.get, source_dir=None):
    packages = validate_lock(raw_lock)
    require(base.git_blob(existing_raw) == PINS["baseInventory"]["blob"], "existing inventory blob differs")
    existing = json.loads(existing_raw)["crates"]
    locals_ = local_license_rows(packages, getter, source_dir)
    jobs, resolved = [], {}
    for pkg in packages:
        if pkg.get("source") is None:
            continue
        if pkg.get("source") != REGISTRY or not re.fullmatch(r"[0-9a-f]{64}", pkg.get("checksum", "")):
            raise ValueError("unexpected historical registry source")
        key = f"registry:{pkg['name']}@{pkg['version']}"
        old = existing.get(key)
        if old is not None:
            require(old.get("lock_checksum") == pkg["checksum"]
                    and old.get("archive_sha256") == pkg["checksum"], "shared crate checksum differs")
            resolved[key] = compact_registry(pkg, old, "reuse-fixed-pr1784")
        else:
            jobs.append((key, pkg))

    def one(item):
        key, pkg = item
        for attempt in range(2):
            record = base.read_crate(pkg, getter)
            if not record["status"].startswith(("archive_http_", "archive_or_manifest_unavailable_")):
                break
        return key, compact_registry(pkg, record, "fresh-fixed-registry-archive")

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        for key, row in executor.map(one, jobs):
            resolved[key] = row
    rows = []
    for pkg in packages:
        rows.append(locals_[pkg["name"]] if pkg.get("source") is None
                    else resolved[f"registry:{pkg['name']}@{pkg['version']}"])
    registry_verified = sum(x["source"] == REGISTRY and
                            x["evidence"]["archiveSha256"] == x["evidence"]["lockChecksum"]
                            and x["evidence"]["manifestSha256"] is not None for x in rows)
    return {
        "schema": "pgextwin.vectorscale-fixed-generated-lock-inventory/v1",
        "candidateOnly": True, "formalInclusion": False, "actualNoticeVerification": False,
        "scope": "whole lock, including dev/build/other-target; not a shipped-binary closure",
        "sourcePins": PINS, "lockSha256": base.sha(raw_lock), "lockBytes": len(raw_lock),
        "lockRows": len(packages), "rawLockPublished": False,
        "registryRows": sum(x["source"] == REGISTRY for x in rows),
        "registryArchiveVerified": registry_verified,
        "localRows": len(locals_),
        "evidenceModes": dict(Counter(x["evidence"]["mode"] for x in rows)),
        "noticeIndications": dict(Counter(x["noticeIndication"] for x in rows)),
        "statusCounts": dict(Counter(x["status"] for x in rows)),
        "rows": rows,
    }


def self_test():
    for bad in (b"", b"[[package]]\\nname='vectorscale'\\nversion='0.9.1'\\n"):
        try:
            validate_lock(bad)
        except ValueError as e:
            require("SHA-256" in str(e), "wrong lock was rejected for unexpected reason")
        else:
            raise ValueError("wrong historical lock accepted")
    p = {"name": "test-crate", "version": "1.0.0", "checksum": "1"*64}
    invalid = {"lock_checksum": p["checksum"], "archive_sha256": "2"*64,
               "license": "MIT", "notice_indication": "retain-if-distributed", "status": "checksum_mismatch"}
    x = compact_registry(p, invalid, "fresh-fixed-registry-archive")
    require(x["license"] is None and x["noticeIndication"] == "unknown", "mismatching archive treated as verified")
    return 3


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lock", type=Path, required=True, help="local historical Cargo.lock, not uploaded")
    parser.add_argument("--existing", type=Path, default=Path(__file__).with_name("inventory.json"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-dir", type=Path, help="optional fixed upstream checkout, blobs still checked")
    parser.add_argument("--workers", type=int, choices=range(1, 25), default=16)
    args = parser.parse_args()
    tests = self_test()
    result = build_inventory(args.lock.read_bytes(), args.existing.read_bytes(), args.workers, source_dir=args.source_dir)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"lockRows": result["lockRows"], "registryArchiveVerified": result["registryArchiveVerified"],
                      "localRows": result["localRows"], "evidenceModes": result["evidenceModes"],
                      "statusCounts": result["statusCounts"], "selfTests": tests}, sort_keys=True))


if __name__ == "__main__":
    main()
