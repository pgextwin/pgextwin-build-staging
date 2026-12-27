#!/usr/bin/env python3
"""Offline unit test suite for ready14 (16 slots) W2 candidate apply patch bundle."""

from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
if str(PACK_DIR) not in sys.path:
    sys.path.insert(0, str(PACK_DIR))

import verify_ready_14_w2_candidate_apply_patch as verifier


class TestReady14W2CandidateApplyPatchBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = verifier.load_manifest()

    def test_01_manifest_coverage_and_numerators(self) -> None:
        m = self.manifest
        self.assertEqual(m["schema"], "pgextwin.clean_docs_ready_14_w2_candidate_apply_patch_bundle.v1")
        num = m["numerator"]
        self.assertEqual(num["ready14W2CandidateApplyDirectInputDocs"], {"before": 0, "after": 14, "denominator": 14})
        self.assertEqual(num["ready14W2CandidateApplyDirectInputSlots"], {"before": 0, "after": 16, "denominator": 16})
        self.assertEqual(num["cleanProductionAppliedDocs"], {"actual": 0, "denominator": 68, "inflated": False})
        self.assertEqual(num["publicDocsReadyActual"], {"actual": 14, "denominator": 68})
        self.assertEqual(num["publicDocsReadyProjectedAfterFixed6"], {"projected": 20, "denominator": 68})

        slots = m["writeSlots"]
        self.assertEqual(len(slots), 16)
        self.assertEqual(len({s["docId"] for s in slots}), 14)
        self.assertEqual(len({s["themeId"] for s in slots}), 7)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/build-clean-candidate"), 6)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/catalog-clean-candidate"), 10)
        self.assertEqual(sum(1 for s in slots if s["applyAction"] == "create"), 14)
        self.assertEqual(sum(1 for s in slots if s["applyAction"] == "overwrite"), 2)
        self.assertEqual(sum(1 for s in slots if s["preimage"]["exists"]), 2)
        self.assertEqual(sum(1 for s in slots if not s["preimage"]["exists"]), 14)

    def test_02_static_bundle_and_patch_integrity(self) -> None:
        errors = verifier.verify_static_bundle(self.manifest)
        self.assertEqual(errors, [], f"Static bundle verification failed: {errors}")

        build_patch = (PACK_DIR / self.manifest["patches"]["pgextwin/build-clean-candidate"]["path"]).read_text(encoding="utf-8")
        catalog_patch = (PACK_DIR / self.manifest["patches"]["pgextwin/catalog-clean-candidate"]["path"]).read_text(encoding="utf-8")
        self.assertEqual(build_patch.count("diff --git "), 6)
        self.assertEqual(catalog_patch.count("diff --git "), 10)

    def test_03_offline_reconstructed_preimages_match_live_sha256(self) -> None:
        build_patch_path = PACK_DIR / self.manifest["patches"]["pgextwin/build-clean-candidate"]["path"]
        reconstructed = verifier.reconstruct_preimages_from_patch(build_patch_path)
        self.assertEqual(sorted(reconstructed.keys()), ["README.md", "README_ja.md"])
        by_path = {
            s["path"]: s
            for s in self.manifest["writeSlots"]
            if s["repo"] == "pgextwin/build-clean-candidate" and s["preimage"]["exists"]
        }
        for rel, data in reconstructed.items():
            self.assertEqual(len(data), by_path[rel]["preimage"]["bytes"])
            self.assertEqual(hashlib.sha256(data).hexdigest(), by_path[rel]["preimage"]["sha256"])

    def test_04_full_offline_git_apply_check_apply_verify_rollback_roundtrip(self) -> None:
        errors = verifier.self_test_apply_in_temp(self.manifest)
        self.assertEqual(errors, [], f"Temp roundtrip failed: {errors}")

    def test_05_negative_detection_preimage_drift_and_post_apply_leak(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ready14-neg-") as tmp:
            rdir = Path(tmp) / "build-clean-candidate"
            rdir.mkdir(parents=True)
            subprocess.check_call(["git", "-C", str(rdir), "init", "-q"])
            # Tamper preimage README.md -> must fail preimage check
            (rdir / "README.md").write_text("tampered preimage\n", encoding="utf-8")
            (rdir / "README_ja.md").write_text("tampered ja\n", encoding="utf-8")
            pre_errs = verifier.verify_preimages_and_dry_run(self.manifest, rdir, None)
            self.assertTrue(any("preimage" in e for e in pre_errs), f"Expected preimage error, got {pre_errs}")

            # Inject {{CLI_VERSION}} and mailto: into a post-apply file -> must fail post-apply check
            (rdir / "CONTRIBUTING.md").write_text(
                "# Contributing\nSee {{CLI_VERSION}} and mailto:leak@example.com\n", encoding="utf-8"
            )
            post_errs = verifier.verify_post_apply(self.manifest, rdir, None)
            self.assertTrue(any("unresolved tokens" in e for e in post_errs), f"Expected token error, got {post_errs}")
            self.assertTrue(any("mailto leak" in e for e in post_errs), f"Expected mailto error, got {post_errs}")

    def test_06_null_tokens_preservation_and_governance_guardrails(self) -> None:
        null_pres = self.manifest["nullTokensPreservation"]
        self.assertEqual(null_pres["ready14SlotsNullTokens"], [])
        ledger = null_pres["full68DocsNullTokensLedger"]
        self.assertIsInstance(ledger, dict)
        self.assertEqual(len(ledger), 18)
        for tok, entry in ledger.items():
            self.assertIsNone(entry["value"], f"{tok} must remain null")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")

        gov = self.manifest["governance"]
        for key, val in gov.items():
            self.assertFalse(val, f"Governance flag {key} must be False")

        non_overlap = self.manifest["nonOverlapWithDotLane"]
        for dot_pr in (1458, 1459, 1461, 1463, 1464, 1465, 1467):
            self.assertIn(dot_pr, non_overlap["excludedDotPRs"])


if __name__ == "__main__":
    unittest.main()
