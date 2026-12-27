#!/usr/bin/env python3
"""Regression tests for plpgsql_check metadata fix and remaining-8 docs audit."""

from __future__ import annotations

import json
import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
REPORT_PATH = pathlib.Path(__file__).resolve().parent / "plpgsql-check-and-rem8-report.json"
EXT_JSON_PATH = REPO_ROOT / "extensions/plpgsql_check/extension.json"
LICENSE_PATH = REPO_ROOT / "extensions/plpgsql_check/licenses/LICENSE"


class PlpgsqlCheckMetadataAndRem8Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.ext = json.loads(EXT_JSON_PATH.read_text(encoding="utf-8"))
        self.report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        self.license_text = LICENSE_PATH.read_text(encoding="utf-8")

    def test_plpgsql_check_license_wording_matches_actual_mit_license(self) -> None:
        self.assertIn("Permission is hereby granted, free of charge", self.license_text)
        package_info = self.ext["packaging"]["packageInfo"]
        self.assertIn("License:             MIT (see LICENSE)", package_info)
        for line in package_info:
            self.assertNotIn("BSD 3-Clause", line)

    def test_plpgsql_check_version_and_majors_aligned(self) -> None:
        self.assertEqual(self.ext["upstream"]["repository"], "okbob/plpgsql_check")
        self.assertEqual(self.ext["upstream"]["ref"], "v2.12.1")
        self.assertEqual(self.ext["upstream"]["version"], "2.12.1")
        self.assertEqual(
            self.ext["upstream"]["commit"], "12c9e748218eac6c04a5dd57b4a6974826fbbf6d"
        )
        self.assertEqual(self.ext["packaging"]["sqlVersion"], "2.12")
        self.assertEqual(self.ext["postgresql"]["majors"], [15, 16, 17, 18, 19])

        alignment = self.report["plpgsqlCheckMetadata"]["versionAlignment"]
        self.assertTrue(alignment["upstreamMatchesAllRepos"])
        self.assertTrue(alignment["sqlVersionMatchesAllRepos"])
        self.assertTrue(alignment["majorsMatchesAllReposAndPreview"])

    def test_central_manifest_receipt_has_five_intact_slots(self) -> None:
        receipt = self.report["plpgsqlCheckMetadata"]["centralManifestReceipt"]
        self.assertEqual(receipt["signingRunId"], 48369997554)
        self.assertEqual(receipt["od01Tag"], "plpgsql_check/v2.12.1-windows.1")
        self.assertEqual(receipt["stageStatus"], "COMPLETE_T0_T3")
        self.assertEqual(receipt["entryCount"], 5)
        self.assertTrue(receipt["allHandoffsIntact"])
        majors = [e["pgMajor"] for e in receipt["entries"]]
        self.assertEqual(majors, [15, 16, 17, 18, 19])
        for entry in receipt["entries"]:
            self.assertFalse(entry["cliReceiptPublicationAuthorized"])
            self.assertFalse(entry["cliReceiptSignatureVerified"])

    def test_remaining8_docs_audit_records_zero_fabricated_delta(self) -> None:
        audit = self.report["remaining8PublicDocsAudit"]
        self.assertEqual(audit["numeratorBefore"], {
            "documents": 60,
            "totalDocuments": 68,
            "placements": 74,
            "totalPlacements": 84,
        })
        self.assertEqual(audit["numeratorDelta"], {"documents": 0, "placements": 0})
        self.assertEqual(audit["numeratorAfter"], {
            "documents": 60,
            "totalDocuments": 68,
            "placements": 74,
            "totalPlacements": 84,
        })
        self.assertEqual(audit["deferredCount"], {"documents": 8, "placements": 10})
        self.assertEqual(len(audit["deferredDocuments"]), 8)
        self.assertEqual(sum(len(d["slots"]) for d in audit["deferredDocuments"]), 10)
        for doc in audit["deferredDocuments"]:
            self.assertFalse(doc["determinableNow"])
            self.assertFalse(doc["mentionsPlpgsqlCheck"])
            self.assertGreaterEqual(len(doc["unresolvedTokens"]), 1)
            self.assertGreaterEqual(len(doc["missingInputs"]), 1)


if __name__ == "__main__":
    unittest.main()
