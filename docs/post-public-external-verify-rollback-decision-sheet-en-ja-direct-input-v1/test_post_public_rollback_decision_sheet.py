#!/usr/bin/env python3
"""Unit tests for post-public external verification rollback decision sheet EN/JA."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_post_public_rollback_decision_sheet as verifier  # noqa: E402


class TestPostPublicRollbackDecisionSheet(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "post-public-external-verify-rollback-decision-sheet-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["sheetFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["sheetFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["criteria"], 4)
        self.assertEqual(res["steps"], 5)
        self.assertEqual(res["commTemplates"], 3)
        self.assertEqual(res["nullTokens"], 10)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_all_section_ids_parity(self):
        all_ids = [f"RB-{i}" for i in range(1, 5)] + [f"RS-{i}" for i in range(1, 6)] + [f"RC-{i}" for i in range(1, 4)]
        for iid in all_ids:
            self.assertIn(f"### {iid}:", self.en_text)
            self.assertIn(f"### {iid}:", self.ja_text)

    def test_03_reference_prs_present(self):
        refs = self.manifest["referencePrs"]
        self.assertEqual(refs["externalVerifyChecklist1507"]["pr"], 1507)
        self.assertEqual(refs["cutoverOwnerDecisionSheet1517"]["pr"], 1517)
        self.assertEqual(refs["upstreamSendDayChecklist1518"]["pr"], 1518)

    def test_04_null_tokens_strictly_maintained(self):
        self.assertEqual(len(self.manifest["nullTokens10"]), 10)
        for item in self.manifest["nullTokens10"]:
            self.assertIsNone(item["value"])
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_05_governance_flags(self):
        self.assertEqual(self.manifest["numerator"]["liveExternalVerifyActual"], "0/1")
        self.assertEqual(self.manifest["numerator"]["phaseBCutoverActual"], "0/2")
        self.assertEqual(self.manifest["numerator"]["upstreamApprovedActual"], "0/79")
        self.assertEqual(self.manifest["numerator"]["upstreamSentActual"], "0/79")
        self.assertTrue(self.manifest["governance"]["stagingDraftPrOnly"])
        self.assertFalse(self.manifest["governance"]["published"])

    def test_06_cli_verifier_exit_zero(self):
        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "verify_post_public_rollback_decision_sheet.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
