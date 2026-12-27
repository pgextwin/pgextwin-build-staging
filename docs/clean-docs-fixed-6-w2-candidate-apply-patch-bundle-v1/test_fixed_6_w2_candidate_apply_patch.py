#!/usr/bin/env python3
"""Offline unit test suite for fixed6 (6 docs / 10 slots) W2 candidate apply patch bundle."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
if str(PACK_DIR) not in sys.path:
    sys.path.insert(0, str(PACK_DIR))

import verify_fixed_6_w2_candidate_apply_patch as verifier


class TestFixed6W2CandidateApplyPatchBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = verifier.load_manifest()

    def test_01_manifest_coverage_and_numerators(self) -> None:
        m = self.manifest
        self.assertEqual(m["schema"], "pgextwin.clean_docs_fixed_6_w2_candidate_apply_patch_bundle.v1")
        num = m["numerator"]
        self.assertEqual(num["fixed6W2CandidateApplyDirectInputDocs"], {"before": 0, "after": 6, "denominator": 6})
        self.assertEqual(num["fixed6W2CandidateApplyDirectInputSlots"], {"before": 0, "after": 10, "denominator": 10})
        self.assertEqual(num["combinedReadyDirectInputDocs"]["total"], 20)
        self.assertEqual(num["combinedReadyDirectInputSlots"]["total"], 26)
        self.assertEqual(num["cleanProductionAppliedDocs"], {"actual": 0, "denominator": 68, "inflated": False})

        slots = m["writeSlots"]
        self.assertEqual(len(slots), 10)
        self.assertEqual(len({s["docId"] for s in slots}), 6)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/build-clean-candidate"), 4)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/catalog-clean-candidate"), 6)
        self.assertEqual(sum(1 for s in slots if s["applyAction"] == "create"), 10)
        self.assertEqual(sum(1 for s in slots if s["crossRepoLinkAdjusted"]), 4)

    def test_02_static_bundle_and_patch_integrity(self) -> None:
        errors = verifier.verify_static_bundle(self.manifest)
        self.assertEqual(errors, [], f"Static verification failed: {errors}")
        bp = (PACK_DIR / self.manifest["patches"]["pgextwin/build-clean-candidate"]["path"]).read_text(encoding="utf-8")
        cp = (PACK_DIR / self.manifest["patches"]["pgextwin/catalog-clean-candidate"]["path"]).read_text(encoding="utf-8")
        self.assertEqual(bp.count("diff --git "), 4)
        self.assertEqual(cp.count("diff --git "), 6)

    def test_03_catalog_shared_slots_use_pr1460_cross_repo_adjusted_content(self) -> None:
        adj_slots = [s for s in self.manifest["writeSlots"] if s["crossRepoLinkAdjusted"]]
        self.assertEqual(len(adj_slots), 4)
        for s in adj_slots:
            self.assertEqual(s["repo"], "pgextwin/catalog-clean-candidate")
            self.assertEqual(s["postimage"]["sourcePR"], 1460)
            self.assertEqual(s["baseDraftPRBeforeLinkAdjust"], 1439)
            self.assertTrue(len(s["verification"]["crossRepoAbsoluteUrls"]) > 0)

    def test_04_full_offline_git_apply_check_apply_verify_rollback_roundtrip(self) -> None:
        errors = verifier.self_test_apply_in_temp(self.manifest)
        self.assertEqual(errors, [], f"Temp roundtrip failed: {errors}")

    def test_05_negative_detection_existing_file_and_mailto_token_leak(self) -> None:
        with tempfile.TemporaryDirectory(prefix="fixed6-neg-") as tmp:
            rdir = Path(tmp) / "build-clean-candidate"
            rdir.mkdir(parents=True)
            subprocess.check_call(["git", "-C", str(rdir), "init", "-q"])
            (rdir / "CODE_OF_CONDUCT.md").write_text(
                "# CoC\n{{CLI_VERSION}} mailto:personal@example.com\n", encoding="utf-8"
            )
            pre_errs = verifier.verify_preimages_and_dry_run(self.manifest, rdir, None)
            self.assertTrue(any("ABSENT preimage already exists" in e for e in pre_errs))
            post_errs = verifier.verify_post_apply(self.manifest, rdir, None)
            self.assertTrue(any("unresolved tokens" in e for e in post_errs))
            self.assertTrue(any("mailto leak" in e for e in post_errs))

    def test_06_null_tokens_preservation_and_governance_guardrails(self) -> None:
        null_pres = self.manifest["nullTokensPreservation"]
        self.assertEqual(null_pres["fixed6SlotsNullTokens"], [])
        ledger = null_pres["full68DocsNullTokensLedger"]
        self.assertEqual(len(ledger), 18)
        for tok, entry in ledger.items():
            self.assertIsNone(entry["value"], f"{tok} must stay null")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, f"Governance flag {k} must be False")


if __name__ == "__main__":
    unittest.main()
