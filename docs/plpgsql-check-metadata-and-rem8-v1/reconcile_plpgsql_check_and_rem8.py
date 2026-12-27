#!/usr/bin/env python3
"""Reconcile plpgsql_check version/metadata and remaining 8 public docs (10 placements)."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
REPORT_PATH = pathlib.Path(__file__).resolve().parent / "plpgsql-check-and-rem8-report.json"

REMAINING_8_DOCS: list[dict[str, Any]] = [
    {
        "docId": "changelog-en",
        "locale": "en",
        "slots": [
            "pgextwin/build-clean-candidate:CHANGELOG.md",
            "pgextwin/catalog-clean-candidate:CHANGELOG.md",
        ],
        "unresolvedTokens": ["{{CLI_VERSION}}", "{{RELEASE_DATE}}", "{{RELEASE_TAG}}"],
        "mentionsPlpgsqlCheck": False,
        "determinableNow": False,
        "missingInputs": [
            "Official CLI 1.0 version ({{CLI_VERSION}})",
            "Formal single-shot cutover/release date ({{RELEASE_DATE}})",
            "Formal public release tag ({{RELEASE_TAG}})",
        ],
        "reason": "All three placeholders require the formal single-shot public release tag, cutover date, and official CLI 1.0 version; none can be derived from candidate HEADs or plpgsql_check metadata.",
    },
    {
        "docId": "changelog-ja",
        "locale": "ja",
        "slots": [
            "pgextwin/build-clean-candidate:CHANGELOG_ja.md",
            "pgextwin/catalog-clean-candidate:CHANGELOG_ja.md",
        ],
        "unresolvedTokens": ["{{CLI_VERSION}}", "{{RELEASE_DATE}}", "{{RELEASE_TAG}}"],
        "mentionsPlpgsqlCheck": False,
        "determinableNow": False,
        "missingInputs": [
            "Official CLI 1.0 version ({{CLI_VERSION}})",
            "Formal single-shot cutover/release date ({{RELEASE_DATE}})",
            "Formal public release tag ({{RELEASE_TAG}})",
        ],
        "reason": "All three placeholders require the formal single-shot public release tag, cutover date, and official CLI 1.0 version; none can be derived from candidate HEADs or plpgsql_check metadata.",
    },
    {
        "docId": "docs-hub-en",
        "locale": "en",
        "slots": ["pgextwin/catalog-clean-candidate:site/en/docs/index.md"],
        "unresolvedTokens": ["{{CLI_RELEASE_TAG}}", "{{REVIEW_DATE}}"],
        "mentionsPlpgsqlCheck": False,
        "determinableNow": False,
        "missingInputs": [
            "Official CLI 1.0 release tag ({{CLI_RELEASE_TAG}})",
            "Unified single-shot official publication date ({{REVIEW_DATE}})",
        ],
        "reason": "Requires the official CLI 1.0 release tag and unified single-shot publication date; cannot be fabricated prior to G1 approval and cutover.",
    },
    {
        "docId": "docs-hub-ja",
        "locale": "ja",
        "slots": ["pgextwin/catalog-clean-candidate:site/ja/docs/index.md"],
        "unresolvedTokens": ["{{CLI_RELEASE_TAG}}", "{{REVIEW_DATE}}"],
        "mentionsPlpgsqlCheck": False,
        "determinableNow": False,
        "missingInputs": [
            "Official CLI 1.0 release tag ({{CLI_RELEASE_TAG}})",
            "Unified single-shot official publication date ({{REVIEW_DATE}})",
        ],
        "reason": "Requires the official CLI 1.0 release tag and unified single-shot publication date; cannot be fabricated prior to G1 approval and cutover.",
    },
    {
        "docId": "privacy-en",
        "locale": "en",
        "slots": ["pgextwin/catalog-clean-candidate:site/en/docs/privacy.md"],
        "unresolvedTokens": ["{{EFFECTIVE_DATE}}", "{{GA_ID}}"],
        "mentionsPlpgsqlCheck": False,
        "determinableNow": False,
        "missingInputs": [
            "Formal cutover effective date ({{EFFECTIVE_DATE}})",
            "Post-cutover SEO GA4 measurement ID ({{GA_ID}})",
        ],
        "reason": "Requires the formal cutover effective date and post-cutover Google Analytics 4 measurement ID.",
    },
    {
        "docId": "privacy-ja",
        "locale": "ja",
        "slots": ["pgextwin/catalog-clean-candidate:site/ja/docs/privacy.md"],
        "unresolvedTokens": ["{{EFFECTIVE_DATE}}", "{{GA_ID}}"],
        "mentionsPlpgsqlCheck": False,
        "determinableNow": False,
        "missingInputs": [
            "Formal cutover effective date ({{EFFECTIVE_DATE}})",
            "Post-cutover SEO GA4 measurement ID ({{GA_ID}})",
        ],
        "reason": "Requires the formal cutover effective date and post-cutover Google Analytics 4 measurement ID.",
    },
    {
        "docId": "terms-en",
        "locale": "en",
        "slots": ["pgextwin/catalog-clean-candidate:site/en/docs/terms.md"],
        "unresolvedTokens": ["{{EFFECTIVE_DATE}}"],
        "mentionsPlpgsqlCheck": False,
        "determinableNow": False,
        "missingInputs": ["Formal single-shot official cutover date ({{EFFECTIVE_DATE}})"],
        "reason": "Explicitly ties the Terms effective date to the unified single-shot official cutover date; cannot be fabricated prior to cutover.",
    },
    {
        "docId": "terms-ja",
        "locale": "ja",
        "slots": ["pgextwin/catalog-clean-candidate:site/ja/docs/terms.md"],
        "unresolvedTokens": ["{{EFFECTIVE_DATE}}"],
        "mentionsPlpgsqlCheck": False,
        "determinableNow": False,
        "missingInputs": ["Formal single-shot official cutover date ({{EFFECTIVE_DATE}})"],
        "reason": "Explicitly ties the Terms effective date to the unified single-shot official cutover date; cannot be fabricated prior to cutover.",
    },
]


def _extract_license_line(ext_json: dict[str, Any]) -> str:
    for line in ext_json.get("packaging", {}).get("packageInfo", []):
        if line.startswith("License:"):
            return line
    return ""


def _read_ext_summary(path: pathlib.Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        "upstream": data["upstream"],
        "sqlVersion": data["packaging"]["sqlVersion"],
        "majors": data["postgresql"]["majors"],
        "packageInfoLicenseLine": _extract_license_line(data),
        "licenseVerifyAgainstUpstream": data["license"]["verifyAgainstUpstream"],
        "licenseFiles": data["license"]["files"],
    }


def build_report(repos_root: pathlib.Path) -> dict[str, Any]:
    staging_ext = _read_ext_summary(REPO_ROOT / "extensions/plpgsql_check/extension.json")
    build_ext = _read_ext_summary(repos_root / "build/extensions/plpgsql_check/extension.json")
    build_clean_ext = _read_ext_summary(
        repos_root / "build_clean/extensions/plpgsql_check/extension.json"
    )

    license_text = (REPO_ROOT / "extensions/plpgsql_check/licenses/LICENSE").read_text(
        encoding="utf-8"
    )
    license_is_mit = (
        "Permission is hereby granted, free of charge" in license_text
        and "Pavel Stehule" in license_text
    )

    manifest = json.loads(
        (
            repos_root
            / "build/evidence/central-manifests/plpgsql_check/central-zip-t0-t3-manifest.json"
        ).read_text(encoding="utf-8")
    )
    manifest_entries: list[dict[str, Any]] = []
    for entry in manifest["entries"]:
        t0 = entry["handoffs"]["T0"]["sha256"]
        t1 = entry["handoffs"]["T1"]["sha256"]
        t2 = entry["handoffs"]["T2"]["sha256"]
        cli_sha = entry["cliReceipt"]["sha256"]
        rel_sha = entry["release"]["assetSha256"]
        manifest_entries.append(
            {
                "pgMajor": entry["pgMajor"],
                "fileName": entry["fileName"],
                "sha256": entry["sha256"],
                "size": entry["size"],
                "releaseTag": entry["release"]["tag"],
                "publishedAt": entry["release"]["publishedAt"],
                "handoffChainIntact": (t0 == t1 == t2 == cli_sha == rel_sha == entry["sha256"]),
                "cliReceiptVerificationLevel": entry["cliReceipt"]["verificationLevel"],
                "cliReceiptSignatureVerified": entry["cliReceipt"]["signatureVerified"],
                "cliReceiptPublicationAuthorized": entry["cliReceipt"]["publicationAuthorized"],
            }
        )

    central_preview = json.loads(
        (repos_root / "catalog_clean/site/data/central-preview.json").read_text(encoding="utf-8")
    )
    preview_majors = central_preview["matrix"]["plpgsql_check"]

    total_deferred_slots = sum(len(d["slots"]) for d in REMAINING_8_DOCS)
    determinable_docs = [d for d in REMAINING_8_DOCS if d["determinableNow"]]

    return {
        "schemaVersion": 1,
        "packId": "plpgsql-check-metadata-and-rem8-v1",
        "ownerAuthor": "Muse",
        "isOfficialRelease": False,
        "plpgsqlCheckMetadata": {
            "extension": "plpgsql_check",
            "actualLicenseFile": {
                "path": "extensions/plpgsql_check/licenses/LICENSE",
                "detectedLicense": "MIT" if license_is_mit else "UNKNOWN",
                "bytes": len(license_text.encode("utf-8")),
                "mitTextVerified": license_is_mit,
            },
            "repositories": {
                "pgextwin-build-staging": staging_ext,
                "pgextwin-build": build_ext,
                "pgextwin-build-clean-candidate": build_clean_ext,
            },
            "stagingFixApplied": {
                "file": "extensions/plpgsql_check/extension.json",
                "field": "packaging.packageInfo[12]",
                "before": "License:             BSD 3-Clause; see LICENSE",
                "after": staging_ext["packageInfoLicenseLine"],
                "matchesBuildCleanCandidate": (
                    staging_ext["packageInfoLicenseLine"]
                    == build_clean_ext["packageInfoLicenseLine"]
                ),
            },
            "versionAlignment": {
                "upstreamMatchesAllRepos": (
                    staging_ext["upstream"] == build_ext["upstream"] == build_clean_ext["upstream"]
                ),
                "sqlVersionMatchesAllRepos": (
                    staging_ext["sqlVersion"]
                    == build_ext["sqlVersion"]
                    == build_clean_ext["sqlVersion"]
                ),
                "majorsMatchesAllReposAndPreview": (
                    staging_ext["majors"]
                    == build_ext["majors"]
                    == build_clean_ext["majors"]
                    == preview_majors
                ),
                "catalogCleanPreviewMajors": preview_majors,
            },
            "centralManifestReceipt": {
                "source": "pgextwin/build:evidence/central-manifests/plpgsql_check/central-zip-t0-t3-manifest.json",
                "signingRunId": manifest["signingRunId"],
                "od01Tag": manifest["od01Tag"],
                "stageStatus": manifest["stageStatus"],
                "expectedTargetCount": manifest["expectedTargetCount"],
                "entryCount": len(manifest_entries),
                "allHandoffsIntact": all(e["handoffChainIntact"] for e in manifest_entries),
                "entries": manifest_entries,
            },
        },
        "remaining8PublicDocsAudit": {
            "baselineReference": "pgextwin/pgextwin-build-staging PR #1602",
            "numeratorBefore": {"documents": 60, "totalDocuments": 68, "placements": 74, "totalPlacements": 84},
            "numeratorDelta": {"documents": len(determinable_docs), "placements": sum(len(d["slots"]) for d in determinable_docs)},
            "numeratorAfter": {
                "documents": 60 + len(determinable_docs),
                "totalDocuments": 68,
                "placements": 74 + sum(len(d["slots"]) for d in determinable_docs),
                "totalPlacements": 84,
            },
            "cleanProductionApplyMaintained": {"documents": 0, "totalDocuments": 68},
            "deferredCount": {"documents": len(REMAINING_8_DOCS), "placements": total_deferred_slots},
            "deferredDocuments": REMAINING_8_DOCS,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repos-root",
        type=pathlib.Path,
        default=pathlib.Path("/tmp/plpgsql_rem8"),
        help="Directory containing clones of build, build_clean, catalog, catalog_clean.",
    )
    parser.add_argument("--write", action="store_true", help="Write report JSON to disk.")
    parser.add_argument("--check", action="store_true", help="Verify committed report JSON.")
    args = parser.parse_args()

    if args.write:
        report = build_report(args.repos_root)
        REPORT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Wrote {REPORT_PATH.relative_to(REPO_ROOT)}")
        return 0

    if args.check:
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        staging_ext = _read_ext_summary(REPO_ROOT / "extensions/plpgsql_check/extension.json")
        assert (
            report["plpgsqlCheckMetadata"]["repositories"]["pgextwin-build-staging"] == staging_ext
        ), "staging extension.json drifted from report"
        assert report["remaining8PublicDocsAudit"]["numeratorDelta"] == {
            "documents": 0,
            "placements": 0,
        }
        print("Report check OK")
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
