#!/usr/bin/env python3
"""Offline unit test suite for cli_1_0_release-only batch 1 (8 docs / 16 slots) W2 patch bundle."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
if str(PACK_DIR) not in sys.path:
    sys.path.insert(0, str(PACK_DIR))

import verify_cli_only_batch1_8_patch as verifier


class TestCliOnlyBatch1W2PatchBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = verifier.load_manifest()

    def test_01_manifest_coverage_and_numerators(self) -> None:
        m = self.manifest
        num = m["numerator"]
        self.assertEqual(num["cliOnlyBatch1W2CandidateApplyDirectInputDocs"], {"before": 0, "after": 8, "denominator": 8})
        self.assertEqual(num["cliOnlyBatch1W2CandidateApplyDirectInputSlots"], {"before": 0, "after": 16, "denominator": 16})
        self.assertEqual(num["combinedCandidateApplyPatchDirectInputDocs"]["total"], 28)
        self.assertEqual(num["combinedCandidateApplyPatchDirectInputSlots"]["total"], 42)
        self.assertEqual(num["cleanProductionAppliedDocs"], {"actual": 0, "denominator": 68, "inflated": False})
        self.assertEqual(num["publicDocsReadyActual"], {"actual": 14, "denominator": 68})
        slots = m["writeSlots"]
        self.assertEqual(len(slots), 16)
        self.assertEqual(len({s["docId"] for s in slots}), 8)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/build-clean-candidate"), 6)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/catalog-clean-candidate"), 10)

    def test_02_static_bundle_and_patch_integrity(self) -> None:
        self.assertEqual(verifier.verify_static_bundle(self.manifest), [])
        bp = (PACK_DIR / self.manifest["patches"]["pgextwin/build-clean-candidate"]["path"]).read_text(encoding="utf-8")
        cp = (PACK_DIR / self.manifest["patches"]["pgextwin/catalog-clean-candidate"]["path"]).read_text(encoding="utf-8")
        self.assertEqual(bp.count("diff --git "), 6)
        self.assertEqual(cp.count("diff --git "), 10)

    def test_03_catalog_versioning_uses_pr1460_adjusted_content(self) -> None:
        adj = [s for s in self.manifest["writeSlots"] if s["crossRepoLinkAdjusted"]]
        self.assertEqual(len(adj), 2)
        self.assertEqual(sorted(s["path"] for s in adj), ["docs/VERSIONING.md", "docs/VERSIONING_ja.md"])
        for s in adj:
            self.assertEqual(s["postimage"]["sourcePR"], 1460)
            self.assertEqual(s["baseDraftPRBeforeLinkAdjust"], 1440)

    def test_04_full_offline_roundtrip(self) -> None:
        self.assertEqual(verifier.self_test_apply_in_temp(self.manifest), [])

    def test_05_negative_detection_token_drift_and_mailto(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cli-b1-neg-") as tmp:
            rdir = Path(tmp) / "build-clean-candidate"
            rdir.mkdir(parents=True)
            subprocess.check_call(["git", "-C", str(rdir), "init", "-q"])
            target = rdir / ".github/ISSUE_TEMPLATE/bug_report_en.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# Bug\nfabricated v1.0.0 mailto:leak@example.com\n", encoding="utf-8")
            errs = verifier.verify_post_apply(self.manifest, rdir, None)
            joined = "\n".join(errs)
            self.assertIn("null token drift", joined)
            self.assertIn("mailto leak", joined)

    def test_06_null_tokens_preserved_and_governance(self) -> None:
        self.assertEqual(
            self.manifest["nullTokensPreservation"]["batch1ExpectedNullTokens"],
            ["{{CLI_EXE_URL}}", "{{CLI_RELEASE_TAG}}", "{{CLI_SHA256}}", "{{CLI_VERSION}}"],
        )
        ledger = self.manifest["nullTokensPreservation"]["full68DocsNullTokensLedger"]
        self.assertEqual(len(ledger), 18)
        for tok, entry in ledger.items():
            self.assertIsNone(entry["value"], f"{tok} must stay null")
            self.assertEqual(entry["status"], "UNINJECTED_NULL")
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, f"{k} must be False")


if __name__ == "__main__":
    unittest.main()
