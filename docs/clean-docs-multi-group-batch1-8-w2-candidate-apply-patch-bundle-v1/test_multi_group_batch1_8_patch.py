#!/usr/bin/env python3
"""Offline unit test suite for multi_group batch 1 (8 docs / 8 slots) W2 patch bundle."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
if str(PACK_DIR) not in sys.path:
    sys.path.insert(0, str(PACK_DIR))

import verify_multi_group_batch1_8_patch as verifier


class TestMultiGroupBatch1W2PatchBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = verifier.load_manifest()

    def test_01_numerators_and_coverage(self) -> None:
        num = self.manifest["numerator"]
        self.assertEqual(num["multiGroupBatch1W2CandidateApplyDirectInputDocs"], {"before": 0, "after": 8, "denominator": 8})
        self.assertEqual(num["multiGroupBatch1W2CandidateApplyDirectInputSlots"], {"before": 0, "after": 8, "denominator": 8})
        self.assertEqual(num["multiGroup16CumulativeDirectInputDocs"], {"before": 0, "after": 8, "denominator": 16})
        self.assertEqual(num["combinedCandidateApplyPatchDirectInputDocs"]["total"], 56)
        self.assertEqual(num["combinedCandidateApplyPatchDirectInputSlots"]["total"], 70)
        self.assertEqual(num["cleanProductionAppliedDocs"], {"actual": 0, "denominator": 68, "inflated": False})

    def test_02_static_bundle_and_patch_integrity(self) -> None:
        self.assertEqual(verifier.verify_static_bundle(self.manifest), [])
        bp = (PACK_DIR / self.manifest["patches"]["pgextwin/build-clean-candidate"]["path"]).read_text(encoding="utf-8")
        cp = (PACK_DIR / self.manifest["patches"]["pgextwin/catalog-clean-candidate"]["path"]).read_text(encoding="utf-8")
        self.assertEqual(bp.count("diff --git "), 6)
        self.assertEqual(cp.count("diff --git "), 2)

    def test_03_no_overlap_with_other_batches(self) -> None:
        self.assertEqual(self.manifest["coverageSummary"]["themes"], ["privacy", "release-notes", "security", "support"])
        self.assertEqual(self.manifest["nonOverlapWithOtherBatchesAndDotLane"]["excludedDocsPRs"], [1470, 1478, 1480, 1483, 1484, 1486])

    def test_04_offline_roundtrip(self) -> None:
        self.assertEqual(verifier.self_test_apply_in_temp(self.manifest), [])

    def test_05_negative_token_drift_and_mailto(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mg-b1-neg-") as tmp:
            bdir = Path(tmp) / "build-clean-candidate"
            t = bdir / "SECURITY.md"
            t.parent.mkdir(parents=True, exist_ok=True)
            t.write_text("# Security\nmailto:leak@example.com\n", encoding="utf-8")
            errs = "\n".join(verifier.verify_post_apply(self.manifest, bdir, None))
            self.assertIn("null token drift", errs)
            self.assertIn("mailto leak", errs)

    def test_06_null_tokens_and_governance(self) -> None:
        self.assertEqual(len(self.manifest["nullTokensPreservation"]["batch1ExpectedNullTokens"]), 11)
        ledger = self.manifest["nullTokensPreservation"]["full68DocsNullTokensLedger"]
        self.assertEqual(len(ledger), 18)
        for tok, entry in ledger.items():
            self.assertIsNone(entry["value"], tok)
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, k)


if __name__ == "__main__":
    unittest.main()
