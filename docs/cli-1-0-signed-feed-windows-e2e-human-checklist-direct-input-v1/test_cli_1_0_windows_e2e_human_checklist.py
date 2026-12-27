#!/usr/bin/env python3
"""Unit tests for CLI 1.0 & signed feed Windows E2E human checklist direct input."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_cli_1_0_windows_e2e_human_checklist as verifier  # noqa: E402


class TestCli10WindowsE2eHumanChecklist(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "cli-1-0-signed-feed-windows-e2e-human-checklist-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["checkGroups"], 8)
        self.assertEqual(res["commands"], 4)
        self.assertEqual(res["exitCodes"], 8)
        self.assertEqual(res["nullTokens"], 12)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_check_group_parity(self):
        expected = [f"WE-{i}" for i in range(1, 9)]
        self.assertEqual([g["id"] for g in self.manifest["checkGroups"]], expected)
        for gid in expected:
            self.assertIn(f"### {gid}:", self.en_text)
            self.assertIn(f"### {gid}:", self.ja_text)

    def test_03_duplicate_avoidance_evidence_recorded(self):
        ev = self.manifest["duplicateAvoidanceEvidence"]
        self.assertEqual([p["pr"] for p in ev["primaryDuplicatePrs"]], [1497, 1501])
        self.assertEqual([p["pr"] for p in ev["fallback1DuplicatePrs"]], [1493, 1504, 1511])

    def test_04_placeholder12_and_null_tokens(self):
        p12 = self.manifest["placeholderDecisions12"]
        self.assertEqual(p12["deprecationNoticeDays"], 90)
        self.assertEqual(p12["securityInitialResponseDaysBestEffort"], 7)
        self.assertFalse(p12["personalEmailDisclosed"])
        for item in self.manifest["nullTokens12"]:
            self.assertIsNone(item["value"])
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_05_governance_flags(self):
        self.assertEqual(self.manifest["numerator"]["cliCandidateCompleteActual"], "0/1")
        self.assertTrue(self.manifest["governance"]["stagingDraftPrOnly"])
        self.assertFalse(self.manifest["governance"]["liveE2eExecuted"])
        self.assertFalse(self.manifest["governance"]["published"])

    def test_06_cli_verifier_exit_zero(self):
        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "verify_cli_1_0_windows_e2e_human_checklist.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
