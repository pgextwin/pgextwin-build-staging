#!/usr/bin/env python3
"""Read-only evidence adapter for the existing #599 plpgsql_check metadata review.

Consumes one actual candidate ZIP, the exact reviewed receipt, and identity
from the current ordinary packaging/build receipt. Does not build, extract,
sign, publish, mutate a registry, run CI or replace K4/metadata/SBOM validators.
A matching component is not a final admission.
"""
import argparse
import hashlib
import json
import re
import stat
import sys
import zipfile
from pathlib import Path

PLPGSQL_RECEIPT_SHA256 = "2ceeae73a22a17051a79448658df2ce5c132ebbb25226897a04733b53c977751"
PLPGSQL_SOURCE = {
    "repository": "okbob/plpgsql_check", "ref": "v2.12.1",
    "version": "2.12.1", "commit": "12c9e748218eac6c04a5dd57b4a6974826fbbf6d",
}
PLPGSQL_MANIFEST_SHA256 = "7fd30de7c192e622c4d68ee939c1a89c1f06a0ff0c69d07d6d8d8068e23da877"
PLPGSQL_DISPLAY = "License:             MIT (see LICENSE)"
SHA256 = re.compile(r"[a-f0-9]{64}\Z")
SHA1 = re.compile(r"[a-f0-9]{40}\Z")
PG_MAJORS = (15, 16, 17, 18, 19)

def demand(ok, message):
    if not ok:
        raise ValueError(message)

def no_duplicate_object(pairs):
    out = {}
    for key, value in pairs:
        demand(key not in out, "duplicate JSON key")
        out[key] = value
    return out

def parse_json(data):
    def invalid_constant(_):
        raise ValueError("nonfinite JSON constant")
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=no_duplicate_object,
                      parse_constant=invalid_constant)

def describe_bytes(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def describe_stream(stream):
    digest = hashlib.sha256()
    size = 0
    while chunk := stream.read(1024 * 1024):
        size += len(chunk)
        digest.update(chunk)
    return {"bytes": size, "sha256": digest.hexdigest()}

def read_locked_review(raw, pg):
    """Use the exact existing #599 review; do not infer new source or install hashes."""
    demand(describe_bytes(raw)["sha256"] == PLPGSQL_RECEIPT_SHA256, "review receipt SHA mismatch")
    review = parse_json(raw)
    demand(review["result"] == "PASS_PRIVATE_IN_MEMORY_METADATA_REHEARSAL_FINAL_BINDING_HOLD",
           "unexpected plpgsql_check review")
    matches = [row for row in review["rows"] if row["pg"] == pg]
    demand(len(matches) == 1, "review does not identify exactly one covered slot")
    return matches[0]

def valid_sha(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None

def validate_identity(pg, identity):
    # Keep programmatic callers on the same wire-type boundary as the CLI.
    # Equality alone permits True/1 and 17.0/17 in Python.
    demand(type(pg) is int and pg in PG_MAJORS, "invalid PostgreSQL major")
    demand(type(identity["zipBytes"]) is int and identity["zipBytes"] > 0
           and valid_sha(SHA256, identity["zipSha256"]), "invalid ZIP receipt")
    demand(valid_sha(SHA1, identity["packagingCommit"])
           and valid_sha(SHA1, identity["buildCommit"]), "actual packaging/build commit required")
    demand(all(type(identity[k]) is int and identity[k] > 0 for k in ("run", "attempt")),
           "actual run and attempt must be positive integers")
    demand(all(type(identity[k]) is str and identity[k] for k in
               ("packagingRepository", "buildRepository", "testedVersion")),
           "actual string repository/version identity required")

def archive_member_names(archive):
    # A package member is a canonical Windows-relative ZIP file or directory,
    # not an alias, special file, or a path truncated by ZipInfo at NUL.
    # Same canonical member scope already used by the ordinary NOTICE and
    # package readers; this reader never extracts a ZIP.
    names = {}
    for item in archive.infolist():
        is_dir = item.is_dir()
        name = item.filename[:-1] if is_dir else item.filename
        demand(item.orig_filename == item.filename and name and not name.startswith("/")
               and "\\" not in name and not any(c in name for c in '\0:*?"<>|')
               and all(ord(c) >= 32 and ord(c) != 127 for c in name)
               and all(p not in ("", ".", "..") and not p.endswith((" ", "."))
                       for p in name.split("/")), "unsafe ZIP member path")
        key = name.casefold()
        demand(key not in names, "duplicate or case-colliding ZIP member")
        names[key] = is_dir
        mode = stat.S_IFMT((item.external_attr >> 16) & 0xffff)
        demand(not item.flag_bits & 1 and
               (mode in (0, stat.S_IFDIR) if is_dir else mode in (0, stat.S_IFREG)),
               "unsupported ZIP member type")
        if is_dir:
            demand(item.file_size == 0 and item.CRC == 0, "invalid ZIP directory member")
    for key in names:
        parts = key.split("/")
        demand(all(names.get("/".join(parts[:i]), True) for i in range(1, len(parts))),
               "ZIP file-directory prefix collision")
    return {item.filename for item in archive.infolist()}

def assert_archive_identity(archive, extension, pg, source, identity):
    """Bind what is compared to the supplied ordinary build/packaging receipt, not an old archive."""
    names = archive_member_names(archive)
    demand("PACKAGE-INFO.json" in names, "root PACKAGE-INFO.json missing")
    metadata = parse_json(archive.read("PACKAGE-INFO.json"))
    demand(metadata["package"] == {"name": extension, "platform": "windows", "architecture": "x64"},
           "wrong package extension/platform/architecture")
    demand(type(metadata["postgresql"]["major"]) is int and metadata["postgresql"]["major"] == pg and
           metadata["postgresql"]["testedVersion"] == identity["testedVersion"],
           "wrong PostgreSQL identity")
    demand(metadata["upstream"] == source, "wrong upstream identity")
    demand(metadata["source"]["packagingCommit"] == identity["packagingCommit"] and
           metadata["source"]["packagingRepository"] == identity["packagingRepository"] and
           metadata["buildInfrastructure"]["commit"] == identity["buildCommit"] and
           metadata["buildInfrastructure"]["repository"] == identity["buildRepository"],
           "current packaging/build commit identity mismatch")
    demand(type(metadata["workflowRun"]["id"]) is int and type(metadata["workflowRun"]["attempt"]) is int and
           metadata["workflowRun"]["id"] == identity["run"] and
           metadata["workflowRun"]["attempt"] == identity["attempt"],
           "current workflow run/attempt identity mismatch")
    return set(names)

def read_member(archive, path, names):
    demand(path in names, "missing reviewed ZIP member: " + path)
    member = archive.getinfo(path)
    demand(not member.is_dir(), "ZIP member is not a file: " + path)
    with archive.open(member) as stream:
        return describe_stream(stream)

def compare_plpgsql(archive, row, names):
    expected = row["unchangedMembers"]
    notices = ("LICENSE", "UPSTREAM-README.md")
    notice_results = {path: read_member(archive, path, names) for path in notices}
    for path, actual in notice_results.items():
        demand(actual == expected[path], "fixed plpgsql_check source notice differs: " + path)
    demand("PACKAGE-INFO.txt" in names, "root PACKAGE-INFO.txt missing")
    lines = archive.read("PACKAGE-INFO.txt").decode("utf-8-sig").splitlines()
    license_lines = [line for line in lines if re.match(r"^\s*license\s*:", line, re.IGNORECASE)]
    demand(license_lines == [PLPGSQL_DISPLAY], "incorrect or duplicate plpgsql_check display license")
    install_paths = sorted(path for path in expected if path.startswith(("lib/", "share/extension/")))
    # Any file under a runtime prefix, including Windows case variants or
    # previously unmodeled bin/, must leave the existing same-install route.
    actual_install_paths = sorted(path for path in names
                                  if path.casefold().startswith(("lib/", "share/extension/", "bin/"))
                                  and not archive.getinfo(path).is_dir())
    actual_install = {path: read_member(archive, path, names) for path in actual_install_paths}
    missing_install = sorted(set(install_paths) - set(actual_install_paths))
    install_same = actual_install_paths == install_paths and all(
        actual_install[path] == expected[path] for path in install_paths)
    install_comparison = ("MISSING_REQUIRED_INSTALL_MEMBER_RETURN_TO_PACKAGE_VALIDATOR" if missing_install
                          else "SAME_MEMBER_PATHS_AND_BYTES" if install_same
                          else "CHANGED_REVIEW_EXISTING_RETEST_RULE")
    return {
        "status": "MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE",
        "manifestCorrectionSha256": PLPGSQL_MANIFEST_SHA256,
        "noticeMembers": notice_results,
        "correctedDisplayLineMatched": True,
        "actualInstallMembers": actual_install,
        "installComparisonToHistoricalReference": install_comparison,
        "missingRequiredInstallMembers": missing_install,
        "additionalRuntimeMemberPaths": sorted(set(actual_install_paths) - set(install_paths)),
        "freshSbomAndCurrentRecipeBindingStillRequired": True,
    }

def inspect(zip_path, pg, row, identity):
    validate_identity(pg, identity)
    extension = "plpgsql_check"
    source = PLPGSQL_SOURCE
    with zip_path.open("rb") as stream:
        first = describe_stream(stream)
        demand(first == {"bytes": identity["zipBytes"], "sha256": identity["zipSha256"]},
               "actual ZIP does not match input receipt")
        stream.seek(0)
        with zipfile.ZipFile(stream, "r") as archive:
            names = assert_archive_identity(archive, extension, pg, source, identity)
            demand(archive.testzip() is None, "ZIP member CRC check failed")
            result = compare_plpgsql(archive, row, names)
        stream.seek(0)
        demand(describe_stream(stream) == first, "input ZIP changed during inspection")
    return {
        "schema": "pgextwin.preformal.actual-package-component-review/v1",
        "slot": f"{extension}|{pg}",
        "zip": first,
        "currentIdentityCompared": {
            "upstream": source, "testedVersion": identity["testedVersion"],
            "packagingCommit": identity["packagingCommit"], "buildCommit": identity["buildCommit"],
            "packagingRepository": identity["packagingRepository"], "buildRepository": identity["buildRepository"],
            "run": identity["run"], "attempt": identity["attempt"],
        },
        **result,
        "actualOrdinaryPackageMetadataAndSbomValidatedByThisTool": False,
        "runtimeRetestDecisionMadeByThisTool": False,
        "formalBindingCount": 0,
        "formalAdmissionByThisTool": False,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pg", type=int, choices=PG_MAJORS, required=True)
    parser.add_argument("--review-receipt", type=Path, required=True,
                        help="exact #599 receipt.json")
    parser.add_argument("--zip", type=Path, required=True)
    parser.add_argument("--zip-bytes", type=int, required=True)
    parser.add_argument("--zip-sha256", required=True)
    parser.add_argument("--packaging-repository", required=True)
    parser.add_argument("--build-repository", required=True)
    parser.add_argument("--packaging-commit", required=True)
    parser.add_argument("--build-commit", required=True)
    parser.add_argument("--tested-version", required=True)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--attempt", type=int, required=True)
    args = parser.parse_args()
    try:
        demand(args.zip_bytes > 0 and SHA256.fullmatch(args.zip_sha256), "invalid ZIP receipt")
        demand(SHA1.fullmatch(args.packaging_commit) and SHA1.fullmatch(args.build_commit),
               "actual packaging/build commit required")
        demand(args.run > 0 and args.attempt > 0, "actual run and attempt required")
        row = read_locked_review(args.review_receipt.read_bytes(), args.pg)
        result = inspect(args.zip, args.pg, row, {
            "zipBytes": args.zip_bytes, "zipSha256": args.zip_sha256,
            "packagingCommit": args.packaging_commit, "buildCommit": args.build_commit,
            "packagingRepository": args.packaging_repository, "buildRepository": args.build_repository,
            "testedVersion": args.tested_version, "run": args.run, "attempt": args.attempt,
        })
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, zipfile.BadZipFile) as exc:
        print("Component review failed: " + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
