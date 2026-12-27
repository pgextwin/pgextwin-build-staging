#!/usr/bin/env python3
"""Unit tests for Phase B cutover-day EN/JA human execution checklist direct input."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_phase_b_cutover_day_human_checklist as verifier  # noqa: E402


class TestPhaseBCutoverDayHumanChecklist(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "phase-b-cutover-day-human-checklist-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["stages"], 6)
        self.assertEqual(res["nullTokens"], 12)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_stage_parity(self):
        expected = [f"PB-{i}" for i in range(1, 7)]
        self.assertEqual([s["id"] for s in self.manifest["stages"]], expected)
        for sid in expected:
            self.assertIn(f"### {sid}:", self.en_text)
            self.assertIn(f"### {sid}:", self.ja_text)

    def test_03_null_tokens_strictly_maintained(self):
        self.assertEqual(len(self.manifest["nullTokens12"]), 12)
        for item in self.manifest["nullTokens12"]:
            self.assertIsNone(item["value"])
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_04_authoritative_refs_present(self):
        refs = self.manifest["referencePrs"]
        self.assertEqual(refs["phaseBRunbook1499"]["pr"], 1499)
        self.assertEqual(refs["g1FinalUpdate1497"]["pr"], 1497)
        self.assertEqual(refs["g1DeltaUpdate1501"]["pr"], 1501)
        self.assertEqual(refs["docs68Checklist1511"]["pr"], 1511)
        self.assertEqual(refs["cliWindowsE2eChecklist1512"]["pr"], 1512)

    def test_05_governance_flags(self):
        self.assertEqual(self.manifest["numerator"]["phaseBCutoverActual"], "0/2")
        self.assertEqual(self.manifest["numerator"]["g1OwnerConfirmActual"], "0/1")
        self.assertTrue(self.manifest["governance"]["stagingDraftPrOnly"])
        self.assertFalse(self.manifest["governance"]["phaseBExecuted"])
        self.assertFalse(self.manifest["governance"]["repoRenamedOrMutated"])

    def test_06_cli_verifier_exit_zero(self):
        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "verify_phase_b_cutover_day_human_checklist.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
