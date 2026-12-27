#!/usr/bin/env python3
"""Unit tests for cli_public_exact_receipts reconciliation."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import reconcile_cli_public_exact_receipts as reconciler  # noqa: E402


def _write_synthetic_repos(base: Path) -> tuple[Path, Path, Path]:
    cat = base / "catalog"
    bld = base / "build"
    cc = base / "catalog_clean"
    (cat / "external").mkdir(parents=True)
    (bld / "evidence" / "central-manifests" / "all").mkdir(parents=True)
    (cc / "site" / "data").mkdir(parents=True)

    (cat / "external" / "direct-get.json").write_text(
        json.dumps(
            {
                "records": [
                    {
                        "extension": "ext_ext",
                        "pgMajor": "17",
                        "upstreamVersion": "1.0.0",
                        "assetName": "ext_ext-1.0.0.zip",
                        "originalProviderUrl": "https://example.org/ext_ext.zip",
                        "originalSha256": "a" * 64,
                        "originalBytes": 123,
                        "license": "PostgreSQL",
                        "licenseEvidence": [{"url": "https://example.org/LICENSE", "sha256": "b" * 64}],
                        "upstreamVerification": {"strength": "https-pin-only"},
                    },
                    {
                        "extension": "ext_missing_lic",
                        "pgMajor": "18",
                        "upstreamVersion": "2.0.0",
                        "assetName": "ext_missing_lic.zip",
                        "originalProviderUrl": "https://example.org/ext2.zip",
                        "originalSha256": "",
                        "originalBytes": 0,
                        "license": "MIT",
                        "licenseEvidence": [],
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    (cat / "external" / "standalone-get.json").write_text(json.dumps({"records": []}), encoding="utf-8")
    (cat / "external" / "official-windows-watch-baseline.json").write_text(
        json.dumps({"knownOfficial": {"ext_a": {}, "ext_b": {}}}), encoding="utf-8"
    )
    (bld / "evidence" / "central-manifests" / "all" / "central-zip-t0-t3-manifest.json").write_text(
        json.dumps(
            [
                {
                    "extension": "ext_a",
                    "stageStatus": "COMPLETE_T0_T3",
                    "entries": [
                        {
                            "pgMajor": 17,
                            "cliReceipt": {
                                "sha256": "c" * 64,
                                "verificationLevel": "INTEGRITY_ONLY",
                                "signatureVerified": False,
                                "provenanceVerified": False,
                                "publicationAuthorized": False,
                            },
                        }
                    ],
                }
            ]
        ),
        encoding="utf-8",
    )
    (cc / "site" / "data" / "central-preview.json").write_text(
        json.dumps({"releaseEligible": False, "matrix": {"ext_a": [17, 18], "ext_new": [17]}}),
        encoding="utf-8",
    )
    (cc / "site" / "data" / "official-watch.json").write_text(
        json.dumps({"items": [{"id": "ext_a"}]}), encoding="utf-8"
    )
    return cat, bld, cc


class TestCliPublicExactReceiptsReconciliation(unittest.TestCase):
    def test_synthetic_reconciliation_detects_uncovered_slots_license_gaps_and_watch_diff(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cat, bld, cc = _write_synthetic_repos(Path(td))
            rep = reconciler.reconcile(cat, bld, cc)
            cent = rep["centralReceiptAndClaimsReconciliation"]
            self.assertEqual(cent["coveredSlotCount"], 1)
            self.assertEqual(cent["uncoveredSlotCount"], 2)
            self.assertEqual(cent["uncoveredSlotsByExtension"], {"ext_a": [18], "ext_new": [17]})
            self.assertEqual(rep["externalReceiptsAndLicenseEvidence"]["directGet"]["missingSha256Count"], 1)
            self.assertEqual(rep["externalReceiptsAndLicenseEvidence"]["directGet"]["missingLicenseEvidenceCount"], 1)
            self.assertEqual(rep["weeklyWatchReconciliation"]["inBaselineOnlyIds"], ["ext_b"])

    def test_committed_live_report_matches_verified_counts_and_policies(self) -> None:
        report_path = HERE / "cli-public-exact-receipts-reconciliation-report.json"
        self.assertTrue(report_path.exists())
        rep = json.loads(report_path.read_text(encoding="utf-8"))

        pol = rep["policy"]
        self.assertFalse(pol["bulkRefetchExecuted"])
        self.assertFalse(pol["legacyFullAssetPreservationExecuted"])
        self.assertTrue(pol["runSuccessDoesNotCountAsRecoveryOrPublicationOrGenuineFeed"])
        self.assertFalse(pol["formalInclusionExecuted"])
        self.assertFalse(pol["publicReleaseExecuted"])
        self.assertFalse(pol["realSigningExecuted"])
        self.assertFalse(pol["mergeExecuted"])
        self.assertFalse(pol["upstreamSendExecuted"])

        cent = rep["centralReceiptAndClaimsReconciliation"]
        self.assertEqual(cent["candidateCentralPreviewExtensionCount"], 63)
        self.assertEqual(cent["candidateCentralPreviewSlotCount"], 296)
        self.assertEqual(cent["existingCentralManifestExtensionCount"], 53)
        self.assertEqual(cent["existingCentralManifestSlotCount"], 255)
        self.assertEqual(cent["coveredSlotCount"], 250)
        self.assertEqual(cent["uncoveredSlotCount"], 46)
        self.assertEqual(cent["uncoveredExtensionCount"], 11)
        self.assertEqual(cent["extraInExistingManifestNotInCandidateCount"], 5)
        self.assertEqual(cent["existingCliReceiptSignatureVerifiedTrueCount"], 0)
        self.assertEqual(cent["existingCliReceiptPublicationAuthorizedTrueCount"], 0)

        ext = rep["externalReceiptsAndLicenseEvidence"]
        self.assertEqual(ext["directGet"]["recordCount"], 23)
        self.assertEqual(ext["standaloneGet"]["recordCount"], 3)
        self.assertEqual(ext["combinedExternalUncoveredCount"], 0)

        watch = rep["weeklyWatchReconciliation"]
        self.assertEqual(watch["existingBaselineCount"], 6)
        self.assertEqual(watch["cleanCandidateWatchCount"], 5)
        self.assertEqual(watch["inBaselineOnlyIds"], ["pg_show_plans"])

        self.assertNotIn("private-prep", report_path.read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
