#!/usr/bin/env python3
"""Offline unit test suite for cli_1_0_release-only batch 2 (8 docs / 8 slots) W2 patch bundle."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
if str(PACK_DIR) not in sys.path:
    sys.path.insert(0, str(PACK_DIR))

import verify_cli_only_batch2_8_patch as verifier


class TestCliOnlyBatch2W2PatchBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = verifier.load_manifest()

    def test_01_numerators_and_coverage(self) -> None:
        num = self.manifest["numerator"]
        self.assertEqual(num["cliOnlyBatch2W2CandidateApplyDirectInputDocs"], {"before": 0, "after": 8, "denominator": 8})
        self.assertEqual(num["cliOnlyBatch2W2CandidateApplyDirectInputSlots"], {"before": 0, "after": 8, "denominator": 8})
        self.assertEqual(num["cliOnly28CumulativeDirectInputDocs"], {"before": 8, "after": 16, "denominator": 28})
        self.assertEqual(num["combinedCandidateApplyPatchDirectInputDocs"]["total"], 36)
        self.assertEqual(num["combinedCandidateApplyPatchDirectInputSlots"]["total"], 50)
        self.assertEqual(num["cleanProductionAppliedDocs"], {"actual": 0, "denominator": 68, "inflated": False})

    def test_02_static_bundle_and_patch_integrity(self) -> None:
        self.assertEqual(verifier.verify_static_bundle(self.manifest), [])
        cp = (PACK_DIR / self.manifest["patches"]["pgextwin/catalog-clean-candidate"]["path"]).read_text(encoding="utf-8")
        self.assertEqual(cp.count("diff --git "), 8)

    def test_03_no_overlap_with_other_batches(self) -> None:
        self.assertEqual(self.manifest["coverageSummary"]["themes"], ["cli-quick-reference", "download", "getting-started", "quickstart"])
        self.assertEqual(self.manifest["nonOverlapWithOtherBatchesAndDotLane"]["excludedDocsPRs"], [1470, 1478, 1480])

    def test_04_offline_roundtrip(self) -> None:
        self.assertEqual(verifier.self_test_apply_in_temp(self.manifest), [])

    def test_05_negative_token_drift_and_mailto(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cli-b2-neg-") as tmp:
            cdir = Path(tmp) / "catalog-clean-candidate"
            t = cdir / "site/en/docs/download.md"
            t.parent.mkdir(parents=True, exist_ok=True)
            t.write_text("# Download\n1.0.0 mailto:bad@example.com\n", encoding="utf-8")
            errs = "\n".join(verifier.verify_post_apply(self.manifest, cdir))
            self.assertIn("null token drift", errs)
            self.assertIn("mailto leak", errs)

    def test_06_null_tokens_and_governance(self) -> None:
        self.assertEqual(
            self.manifest["nullTokensPreservation"]["batch2ExpectedNullTokens"],
            ["{{CLI_RELEASE_DOWNLOAD_URL}}", "{{CLI_RELEASE_VERSION}}"],
        )
        ledger = self.manifest["nullTokensPreservation"]["full68DocsNullTokensLedger"]
        self.assertEqual(len(ledger), 18)
        for tok, entry in ledger.items():
            self.assertIsNone(entry["value"], tok)
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, k)


if __name__ == "__main__":
    unittest.main()
