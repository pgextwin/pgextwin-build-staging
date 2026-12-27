#!/usr/bin/env python3
"""Unit tests for migration_download_dependencies auditor."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import audit_migration_download_dependencies as auditor  # noqa: E402


class TestMigrationDownloadDependencies(unittest.TestCase):
    def test_synthetic_audit_detects_legacy_url_and_uncovered_slots(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            b = base / "build"
            bc = base / "build_clean"
            c = base / "catalog"
            cc = base / "catalog_clean"
            (b / "evidence" / "central-manifests" / "all").mkdir(parents=True)
            (bc / "extensions" / "ext_a" / "licenses").mkdir(parents=True)
            (c / "external").mkdir(parents=True)
            (cc / "site" / "data").mkdir(parents=True)

            (bc / "extensions" / "ext_a" / "extension.json").write_text(
                json.dumps({"upstream": {"repository": "o/a", "version": "1.0", "commit": "1" * 40}, "license": "MIT"}),
                encoding="utf-8",
            )
            (bc / "extensions" / "ext_a" / "licenses" / "LICENSE").write_text("MIT", encoding="utf-8")
            (bc / "extensions" / "ext_a" / "adapter.ps1").write_text(
                'Invoke-WebRequest "https://example.org/dep.zip"\n', encoding="utf-8"
            )
            (b / "evidence" / "central-manifests" / "all" / "central-zip-t0-t3-manifest.json").write_text(
                json.dumps([]), encoding="utf-8"
            )
            (cc / "site" / "data" / "central-preview.json").write_text(
                json.dumps({"releaseEligible": False, "matrix": {"ext_a": [17, 18]}}), encoding="utf-8"
            )
            (cc / "site" / "data" / "official-watch.json").write_text(json.dumps({"items": []}), encoding="utf-8")
            (cc / "README.md").write_text("Legacy ref https://github.com/pgextwin/website\n", encoding="utf-8")
            (c / "external" / "direct-get.json").write_text(json.dumps({"records": []}), encoding="utf-8")
            (c / "external" / "standalone-get.json").write_text(json.dumps({"records": []}), encoding="utf-8")
            (c / "external" / "official-windows-watch-baseline.json").write_text(
                json.dumps({"knownOfficial": {"ext_a": {"upstreamRepository": "o/a", "officialVersion": "1.0"}}}),
                encoding="utf-8",
            )

            rep = auditor.audit_dependencies(b, bc, c, cc)
            self.assertEqual(rep["uncoveredSummary"]["centralReceiptUncoveredSlots"], 2)
            self.assertEqual(rep["uncoveredSummary"]["legacyArchive27DownloadUrlDeps"], 1)
            self.assertEqual(rep["buildTimeDownloadDependencies"]["adapterHardcodedDownloadExtensionCount"], 1)
            self.assertEqual(rep["officialWindowsMigrationWatch"]["baselineOnlyIds"], ["ext_a"])

    def test_committed_live_report_matches_verified_invariants(self) -> None:
        report_path = HERE / "migration-download-dependencies-report.json"
        self.assertTrue(report_path.exists())
        rep = json.loads(report_path.read_text(encoding="utf-8"))

        pol = rep["policy"]
        self.assertFalse(pol["bulkRefetchExecuted"])
        self.assertFalse(pol["legacyFullAssetPreservationExecuted"])
        self.assertTrue(pol["runSuccessDoesNotCountAsRecoveryOrPublicationOrGenuineFeed"])
        self.assertFalse(pol["realSigningExecuted"])
        self.assertFalse(pol["publicReleaseExecuted"])
        self.assertFalse(pol["mergeExecuted"])
        self.assertFalse(pol["upstreamSendExecuted"])

        ext = rep["externalDownloadDependencies"]
        self.assertEqual(ext["totalExternalRecordCount"], 26)
        self.assertEqual(ext["externalRecordsPointingToPgextwinCount"], 0)
        self.assertEqual(ext["missingProviderUrlShaOrLicenseCount"], 0)
        self.assertEqual(
            ext["providerHostCounts"],
            {"download-cache.osgeo.org": 5, "github.com": 13, "repository.cybertec.at": 8},
        )

        bt = rep["buildTimeDownloadDependencies"]
        self.assertEqual(bt["checkedExtensionCount"], 63)
        self.assertEqual(bt["missingSourceOrLicenseCount"], 0)
        self.assertEqual(bt["adapterHardcodedDownloadExtensionCount"], 3)

        cu = rep["cutoverUrlDependenciesInCatalogClean"]
        self.assertEqual(cu["legacyArchive27OrWebsiteUrlRefCount"], 0)

        u = rep["uncoveredSummary"]
        self.assertEqual(u["centralReceiptUncoveredSlots"], 46)
        self.assertEqual(u["centralReceiptUncoveredExtensions"], 11)
        self.assertEqual(u["externalDownloadOrLicenseUncoveredRecords"], 0)
        self.assertEqual(u["buildTimeSourceOrLicenseUncoveredExtensions"], 0)
        self.assertEqual(u["legacyArchive27DownloadUrlDeps"], 0)
        self.assertEqual(u["migrationWatchBaselineOnlyItems"], 1)

        self.assertNotIn("private-prep", report_path.read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
