#!/usr/bin/env python3
"""Unit tests for post-public user inquiry first-response copy EN/JA."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_post_public_inquiry_first_response as verifier  # noqa: E402


class TestPostPublicInquiryFirstResponse(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "post-public-inquiry-first-response-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["templateFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["templateFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["templates"], 8)
        self.assertEqual(res["nullTokens"], 8)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_template_parity(self):
        expected = [f"IQ-{i:02d}" for i in range(1, 9)]
        self.assertEqual([t["id"] for t in self.manifest["templates"]], expected)
        for tid in expected:
            self.assertIn(f"### {tid}:", self.en_text)
            self.assertIn(f"### {tid}:", self.ja_text)

    def test_03_placeholder12_facts_reflected(self):
        self.assertIn("90 days", self.en_text)
        self.assertIn("90日前", self.ja_text)
        self.assertIn("7 days", self.en_text)
        self.assertIn("7日以内", self.ja_text)

    def test_04_null_tokens_strictly_maintained(self):
        self.assertEqual(len(self.manifest["nullTokens8"]), 8)
        for item in self.manifest["nullTokens8"]:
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
            [sys.executable, str(BASE_DIR / "verify_post_public_inquiry_first_response.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
