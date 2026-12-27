#!/usr/bin/env python3
"""Offline mechanical tests for cli_1_0_release-only final batch 4 (4 docs / 4 files / 4 slots)."""

import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
ALLOWED_CLI_TOKENS = {"{{CLI_RELEASE_VERSION}}"}


class TestCliOnlyBatch4RevisedDraftBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_4_docs_2_themes_4_slots_no_prior_overlap(self):
        batch = self.data["batch"]
        self.assertEqual(batch["selectedThemes"], ["recipes", "cli-reference"])
        self.assertEqual(len(batch["excludedPriorBatchThemes"]), 12)
        self.assertTrue(set(batch["selectedThemes"]).isdisjoint(set(batch["excludedPriorBatchThemes"])))
        self.assertEqual(batch["selectedDocCount"], 4)
        self.assertEqual(len(self.data["files"]), 4)

        slots = [s for f in self.data["files"] for s in f["writeSlots"]]
        self.assertEqual(len(slots), 4)
        self.assertEqual(len({s["slotId"] for s in slots}), 4)
        for s in slots:
            self.assertEqual(s["repo"], "pgextwin/catalog-clean-candidate")

    def test_2_all_4_files_exist_and_match_manifest_hashes(self):
        for f in self.data["files"]:
            p = PACK_DIR / f["draftRelPath"]
            self.assertTrue(p.is_file(), f"Missing {p}")
            raw = p.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
            self.assertEqual(len(raw), f["bytes"])
            self.assertEqual(len(raw.decode("utf-8").splitlines()), f["lines"])
            self.assertNotEqual(f["sha256"], f["preRevisionSha256In1416"])

    def test_3_only_uninjected_cli_tokens_remain_and_all_null(self):
        uninjected = self.data["uninjectedCli10Values"]
        self.assertEqual(set(uninjected.keys()), ALLOWED_CLI_TOKENS)
        for tok, info in uninjected.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")
            self.assertTrue(info["resolutionCondition"])
            self.assertEqual(len(info["locations"]), 4)

        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            found = sorted(set(TOKEN_RE.findall(text)))
            self.assertEqual(found, f["remainingCliTokens"])
            self.assertEqual(set(found), ALLOWED_CLI_TOKENS)

    def test_4_policy_alignment_and_no_personal_email(self):
        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            self.assertNotIn("mailto:", text)
            self.assertNotIn("@", text)
            self.assertNotIn("public URL undetermined", text)
            self.assertNotIn("公開 URL 未確定", text)
            self.assertIn("GitHub Discussions", text)
            self.assertIn("GitHub Private Vulnerability Reporting", text)
            if f["lang"] == "en":
                self.assertIn("90-day deprecation notice", text)
                self.assertIn("7-day best-effort", text)
            else:
                self.assertIn("90日", text)
                self.assertIn("7日以内ベストエフォート", text)

    def test_5_numerators_preserved(self):
        num = self.data["numerator"]
        self.assertEqual(num["batch4RevisedDraftBefore"], "0/4")
        self.assertEqual(num["batch4RevisedDraftAfter"], "4/4")
        self.assertEqual(num["cliOnlyCumulativeBefore"], "24/28")
        self.assertEqual(num["cliOnlyCumulativeAfter"], "28/28")
        self.assertEqual(self.data["actual"]["readyActual"], "14/68")
        self.assertEqual(self.data["actual"]["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(self.data["actual"]["cleanApplied"], "0/68")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        for k, v in gov.items():
            if k != "draftOnly":
                self.assertFalse(v, f"governance.{k} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
