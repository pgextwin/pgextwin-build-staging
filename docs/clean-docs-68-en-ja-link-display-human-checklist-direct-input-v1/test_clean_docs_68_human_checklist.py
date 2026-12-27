#!/usr/bin/env python3
"""Unit tests for clean-docs-68 EN/JA link & display human checklist direct input."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_clean_docs_68_human_checklist as verifier  # noqa: E402


class TestCleanDocs68HumanChecklist(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "clean-docs-68-en-ja-link-display-human-checklist-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["documents"], 68)
        self.assertEqual(res["themes"], 34)
        self.assertEqual(res["slots"], 84)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_check_group_parity(self):
        expected_ids = [f"DL-{i}" for i in range(1, 8)]
        actual_ids = [g["id"] for g in self.manifest["checkGroups"]]
        self.assertEqual(actual_ids, expected_ids)
        for gid in expected_ids:
            self.assertIn(f"### {gid}:", self.en_text)
            self.assertIn(f"### {gid}:", self.ja_text)

    def test_03_cross_repo_8_slots_28_urls_reconciled(self):
        slots = self.manifest["crossRepoShared2RepoSlots"]
        self.assertEqual(len(slots), 8)
        self.assertEqual(sum(s["crossRepoAbsoluteUrlCount"] for s in slots), 28)
        self.assertEqual(self.manifest["counts"]["crossRepoEarlierPlanningEstimate"], 30)

    def test_04_null_tokens_strictly_maintained(self):
        self.assertEqual(len(self.manifest["docNullTokens18"]), 18)
        self.assertEqual(len(self.manifest["checklistNullTokens8"]), 8)
        for item in self.manifest["docNullTokens18"] + self.manifest["checklistNullTokens8"]:
            self.assertIsNone(item["value"])
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_05_non_overlap_and_governance(self):
        self.assertEqual(self.manifest["nonOverlapWithExistingPrs"]["existingMachinePackPr"], 1466)
        self.assertEqual(self.manifest["numerator"]["cleanApplyActual"], "0/68")
        self.assertTrue(self.manifest["governance"]["stagingDraftPrOnly"])
        self.assertFalse(self.manifest["governance"]["cleanApplyExecuted"])
        self.assertFalse(self.manifest["governance"]["published"])

    def test_06_cli_verifier_exit_zero(self):
        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "verify_clean_docs_68_human_checklist.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
