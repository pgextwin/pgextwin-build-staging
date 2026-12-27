#!/usr/bin/env python3
"""Unit tests for post-public compatibility/version inquiry first-response copy EN/JA direct input."""
import json
import pathlib
import unittest

import verify_post_public_compatibility_version_inquiry_first_response_copy as verifier

BASE_DIR = pathlib.Path(__file__).resolve().parent


class TestPostPublicCompatibilityVersionInquiryFirstResponseCopy(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads(
            (BASE_DIR / "post-public-compatibility-version-inquiry-first-response-copy-manifest.json").read_text(
                encoding="utf-8"
            )
        )
        self.en_text = (BASE_DIR / self.manifest["copyFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["copyFiles"]["ja"]).read_text(encoding="utf-8")

    def test_verify_passes(self) -> None:
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["sections"], 6)
        self.assertEqual(res["nullTokens"], 10)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_sections_symmetric_en_ja(self) -> None:
        ids = [s["id"] for s in self.manifest["sections"]]
        self.assertEqual(ids, ["CV-01", "CV-02", "CV-03", "CV-04", "CV-05", "CV-06"])
        for sid in ids:
            self.assertIn(f"### {sid}:", self.en_text)
            self.assertIn(f"### {sid}:", self.ja_text)

    def test_all_null_tokens_strictly_null_with_resolution_conditions(self) -> None:
        tokens = self.manifest["nullTokens10"]
        self.assertEqual(len(tokens), 10)
        for item in tokens:
            self.assertIsNone(item["value"])
            self.assertTrue(bool(item["resolveEn"]))
            self.assertTrue(bool(item["resolveJa"]))
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_non_email_and_policy_anchors(self) -> None:
        self.assertIsNone(verifier.EMAIL_PATTERN.search(self.en_text))
        self.assertIsNone(verifier.EMAIL_PATTERN.search(self.ja_text))
        self.assertIn("Private Vulnerability Reporting", self.en_text)
        self.assertIn("Private Vulnerability Reporting", self.ja_text)
        self.assertIn("7 days best effort", self.en_text)
        self.assertIn("7日以内ベストエフォート", self.ja_text)
        self.assertIn("90-day", self.en_text)
        self.assertIn("90 日前", self.ja_text)

    def test_numerator_and_held_counters(self) -> None:
        num = self.manifest["numerator"]
        self.assertEqual(num["before"], "0/1")
        self.assertEqual(num["after"], "1/1")
        self.assertEqual(num["liveCompatibilityResponseActual"], "0/1")
        self.assertEqual(num["liveAnnouncementActual"], "0/1")
        self.assertEqual(num["g1LiveConfirmedActual"], "0/1")
        self.assertEqual(num["phaseBLiveCutoverActual"], "0/2")
        self.assertEqual(num["seoLiveActual"], "0/6")
        self.assertEqual(num["upstreamApprovedActual"], "0/79")
        self.assertEqual(num["upstreamSentActual"], "0/79")

    def test_governance_flags_strict(self) -> None:
        gov = self.manifest["governance"]
        self.assertTrue(gov["stagingDraftPrOnly"])
        for k, v in gov.items():
            if k != "stagingDraftPrOnly":
                self.assertFalse(v, msg=f"{k} must remain False")


if __name__ == "__main__":
    unittest.main()
