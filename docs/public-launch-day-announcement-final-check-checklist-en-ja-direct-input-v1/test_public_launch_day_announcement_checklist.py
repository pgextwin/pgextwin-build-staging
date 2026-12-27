#!/usr/bin/env python3
"""Unit tests for public launch-day announcement EN/JA final check checklist."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_public_launch_day_announcement_checklist as verifier  # noqa: E402


class TestPublicLaunchDayAnnouncementChecklist(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "public-launch-day-announcement-final-checklist-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["checkGroups"], 6)
        self.assertEqual(res["nullTokens"], 11)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_check_group_parity(self):
        expected = [f"AN-{i}" for i in range(1, 7)]
        self.assertEqual([g["id"] for g in self.manifest["checkGroups"]], expected)
        for gid in expected:
            self.assertIn(f"### {gid}:", self.en_text)
            self.assertIn(f"### {gid}:", self.ja_text)

    def test_03_reference_prs_linked(self):
        refs = self.manifest["referencePrs"]
        self.assertEqual(refs["announcementDrafts1496"]["pr"], 1496)
        self.assertEqual(refs["externalVerifyChecklist1507"]["pr"], 1507)
        self.assertEqual(refs["seoChecklist1508"]["pr"], 1508)
        self.assertEqual(refs["rollbackDecisionSheet1519"]["pr"], 1519)

    def test_04_null_tokens_strictly_maintained(self):
        self.assertEqual(len(self.manifest["nullTokens11"]), 11)
        for item in self.manifest["nullTokens11"]:
            self.assertIsNone(item["value"])
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_05_governance_flags(self):
        self.assertEqual(self.manifest["numerator"]["announcementLiveActual"], "0/1")
        self.assertEqual(self.manifest["numerator"]["seoLiveActual"], "0/6")
        self.assertEqual(self.manifest["numerator"]["upstreamApprovedActual"], "0/79")
        self.assertEqual(self.manifest["numerator"]["upstreamSentActual"], "0/79")
        self.assertTrue(self.manifest["governance"]["stagingDraftPrOnly"])
        self.assertFalse(self.manifest["governance"]["announced"])

    def test_06_cli_verifier_exit_zero(self):
        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "verify_public_launch_day_announcement_checklist.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
