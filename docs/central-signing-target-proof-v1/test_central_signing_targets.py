#!/usr/bin/env python3
"""Unit tests for central_signing_target_proof."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prove_central_signing_targets as prover  # noqa: E402


class TestCentralSigningTargetProof(unittest.TestCase):
    def test_synthetic_proof_detects_uncovered_slots_drift_and_handoff_break(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            b = base / "build"
            bc = base / "build_clean"
            c = base / "catalog"
            cc = base / "catalog_clean"
            (b / "evidence" / "central-manifests" / "all").mkdir(parents=True)
            (b / "extensions" / "ext_a").mkdir(parents=True)
            (bc / "extensions" / "ext_a" / "licenses").mkdir(parents=True)
            (bc / "extensions" / "ext_b" / "licenses").mkdir(parents=True)
            (c / "external").mkdir(parents=True)
            (cc / "site" / "data").mkdir(parents=True)

            (b / "extensions" / "ext_a" / "extension.json").write_text(
                json.dumps({"upstream": {"repository": "o/a", "version": "1.1", "commit": "1" * 40}, "license": "MIT"}),
                encoding="utf-8",
            )
            (bc / "extensions" / "ext_a" / "extension.json").write_text(
                json.dumps({"upstream": {"repository": "o/a", "version": "1.0", "commit": "2" * 40}, "license": "MIT"}),
                encoding="utf-8",
            )
            (bc / "extensions" / "ext_a" / "licenses" / "LICENSE").write_text("MIT", encoding="utf-8")
            (bc / "extensions" / "ext_b" / "extension.json").write_text(
                json.dumps({"upstream": {"repository": "o/b", "version": "2.0", "commit": "3" * 40}, "license": "BSD"}),
                encoding="utf-8",
            )
            (bc / "extensions" / "ext_b" / "licenses" / "LICENSE").write_text("BSD", encoding="utf-8")

            (b / "evidence" / "central-manifests" / "all" / "central-zip-t0-t3-manifest.json").write_text(
                json.dumps(
                    [
                        {
                            "extension": "ext_a",
                            "signingRunId": 100,
                            "od01Tag": "od01-a",
                            "entries": [
                                {
                                    "pgMajor": 17,
                                    "handoffs": {
                                        "T0": {"sha256": "a" * 64},
                                        "T1": {"sha256": "a" * 64},
                                        "T2": {"sha256": "b" * 64},
                                    },
                                    "cliReceipt": {
                                        "sha256": "b" * 64,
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
                json.dumps({"releaseEligible": False, "matrix": {"ext_a": [17], "ext_b": [17, 18]}}),
                encoding="utf-8",
            )
            (c / "external" / "direct-get.json").write_text(json.dumps({"records": []}), encoding="utf-8")
            (c / "external" / "standalone-get.json").write_text(json.dumps({"records": []}), encoding="utf-8")
            (c / "external" / "official-windows-watch-baseline.json").write_text(
                json.dumps({"knownOfficial": {"ext_a": {}}}), encoding="utf-8"
            )
            (cc / "site" / "data" / "official-watch.json").write_text(json.dumps({"items": []}), encoding="utf-8")

            proof = prover.build_proof(b, bc, c, cc)
            self.assertEqual(proof["centralSigningTargets"]["uncoveredSlotCount"], 2)
            self.assertEqual(proof["centralSigningTargets"]["handoffChain"]["t0ToT2MutatedButT2EqCliReceiptCount"], 1)
            self.assertEqual(proof["centralSigningTargets"]["handoffChain"]["brokenCount"], 0)
            self.assertEqual(proof["candidate63MetadataAndLicenseProof"]["versionDriftLegacyVsCleanCount"], 1)
            self.assertEqual(proof["externalReceiptsAndWeeklyWatch"]["weeklyWatchBaselineOnlyIds"], ["ext_a"])

    def test_committed_live_proof_matches_measured_invariants(self) -> None:
        report_path = HERE / "central-signing-target-proof-report.json"
        self.assertTrue(report_path.exists())
        proof = json.loads(report_path.read_text(encoding="utf-8"))

        pol = proof["policy"]
        self.assertFalse(pol["bulkRefetchExecuted"])
        self.assertFalse(pol["legacyFullAssetPreservationExecuted"])
        self.assertTrue(pol["runSuccessDoesNotCountAsRecoveryOrPublicationOrGenuineFeed"])
        self.assertFalse(pol["realSigningExecuted"])
        self.assertFalse(pol["publicReleaseExecuted"])
        self.assertFalse(pol["mergeExecuted"])
        self.assertFalse(pol["upstreamSendExecuted"])

        cst = proof["centralSigningTargets"]
        self.assertEqual(cst["candidateExtensionCount"], 63)
        self.assertEqual(cst["candidateSlotCount"], 296)
        self.assertEqual(cst["existingSignedManifestExtensionCount"], 53)
        self.assertEqual(cst["existingSignedManifestSlotCount"], 255)
        self.assertEqual(cst["coveredSlotCount"], 250)
        self.assertEqual(cst["uncoveredSlotCount"], 46)
        self.assertEqual(cst["uncoveredExtensionCount"], 11)
        self.assertEqual(cst["extraInLegacyManifestCount"], 5)
        self.assertEqual(cst["handoffChain"]["t0EqT1EqT2EqCliReceiptCount"], 237)
        self.assertEqual(cst["handoffChain"]["t0ToT2MutatedButT2EqCliReceiptCount"], 0)
        self.assertEqual(cst["handoffChain"]["brokenCount"], 18)
        self.assertEqual(cst["claimsAuthorizationFlags"]["signatureVerifiedTrueCount"], 0)
        self.assertEqual(cst["claimsAuthorizationFlags"]["publicationAuthorizedTrueCount"], 0)

        m63 = proof["candidate63MetadataAndLicenseProof"]
        self.assertEqual(m63["checkedExtensionCount"], 63)
        self.assertEqual(m63["missingUpstreamOrPinCount"], 0)
        self.assertEqual(m63["missingLicenseFieldCount"], 0)
        self.assertEqual(m63["missingLicenseFilesCount"], 0)
        self.assertEqual(m63["versionDriftLegacyVsCleanCount"], 1)
        self.assertEqual(m63["versionDriftLegacyVsClean"][0]["extension"], "timescaledb")

        ext = proof["externalReceiptsAndWeeklyWatch"]
        self.assertEqual(ext["directGetCount"], 23)
        self.assertEqual(ext["standaloneGetCount"], 3)
        self.assertEqual(ext["externalMissingUrlShaOrLicenseCount"], 0)
        self.assertEqual(ext["weeklyWatchBaselineOnlyIds"], ["pg_show_plans"])

        self.assertNotIn("private-prep", report_path.read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
