#!/usr/bin/env python3
"""Unit tests for cutover-day EN/JA owner decision sheet direct input."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_cutover_day_owner_decision_sheet as verifier  # noqa: E402


class TestCutoverDayOwnerDecisionSheet(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "cutover-day-owner-decision-sheet-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["sheetFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["sheetFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["decisions"], 7)
        self.assertEqual(res["nullTokens"], 10)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_decision_parity(self):
        expected = [f"OD-{i}" for i in range(1, 8)]
        self.assertEqual([d["id"] for d in self.manifest["decisions"]], expected)
        for did in expected:
            self.assertIn(f"### {did}:", self.en_text)
            self.assertIn(f"### {did}:", self.ja_text)

    def test_03_recommended_options_and_recording_fields_present(self):
        self.assertEqual(self.en_text.count("(Recommended)"), 7)
        self.assertEqual(self.ja_text.count("【推奨】"), 7)
        self.assertEqual(self.en_text.count("Selected Option:"), 7)
        self.assertEqual(self.ja_text.count("選択番号:"), 7)

    def test_04_null_tokens_strictly_maintained(self):
        self.assertEqual(len(self.manifest["nullTokens10"]), 10)
        for item in self.manifest["nullTokens10"]:
            self.assertIsNone(item["value"])
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_05_governance_flags(self):
        self.assertEqual(self.manifest["numerator"]["g1OwnerConfirmActual"], "0/1")
        self.assertEqual(self.manifest["numerator"]["phaseBCutoverActual"], "0/2")
        self.assertTrue(self.manifest["governance"]["stagingDraftPrOnly"])
        self.assertFalse(self.manifest["governance"]["newGateOrDenominatorAdded"])
        self.assertFalse(self.manifest["governance"]["phaseBExecuted"])

    def test_06_cli_verifier_exit_zero(self):
        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "verify_cutover_day_owner_decision_sheet.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
