#!/usr/bin/env python3
"""Unit tests for post-public bug report intake copy EN/JA."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_post_public_bug_report_intake_copy as verifier  # noqa: E402


class TestPostPublicBugReportIntakeCopy(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "post-public-bug-report-intake-copy-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["copyFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["copyFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["sections"], 6)
        self.assertEqual(res["nullTokens"], 9)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_section_parity(self):
        expected = [f"BR-{i:02d}" for i in range(1, 7)]
        self.assertEqual([s["id"] for s in self.manifest["sections"]], expected)
        for sid in expected:
            self.assertIn(f"### {sid}:", self.en_text)
            self.assertIn(f"### {sid}:", self.ja_text)

    def test_03_security_pvr_and_7day_policy_reflected(self):
        self.assertIn("Private Vulnerability Reporting", self.en_text)
        self.assertIn("Private Vulnerability Reporting", self.ja_text)
        self.assertIn("7 days", self.en_text)
        self.assertIn("7日以内", self.ja_text)

    def test_04_null_tokens_strictly_maintained(self):
        self.assertEqual(len(self.manifest["nullTokens9"]), 9)
        for item in self.manifest["nullTokens9"]:
            self.assertIsNone(item["value"])
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_05_governance_flags(self):
        self.assertEqual(self.manifest["numerator"]["liveBugIntakeActual"], "0/1")
        self.assertEqual(self.manifest["numerator"]["seoLiveActual"], "0/6")
        self.assertEqual(self.manifest["numerator"]["upstreamApprovedActual"], "0/79")
        self.assertEqual(self.manifest["numerator"]["upstreamSentActual"], "0/79")
        self.assertTrue(self.manifest["governance"]["stagingDraftPrOnly"])
        self.assertFalse(self.manifest["governance"]["featuresEnabled"])

    def test_06_cli_verifier_exit_zero(self):
        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "verify_post_public_bug_report_intake_copy.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
