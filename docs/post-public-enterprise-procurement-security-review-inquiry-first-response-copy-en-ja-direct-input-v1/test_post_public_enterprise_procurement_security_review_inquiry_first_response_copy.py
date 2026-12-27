#!/usr/bin/env python3
"""Unit tests for Post-Public Enterprise Procurement / Security Review Inquiry First-Response Copy (EN/JA) Direct-Input Pack."""

import json
import unittest
from pathlib import Path

import verify_post_public_enterprise_procurement_security_review_inquiry_first_response_copy as verifier

BASE_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "post-public-enterprise-procurement-security-review-inquiry-first-response-copy-manifest.json"


class TestPostPublicEnterpriseProcurementSecurityReviewInquiryFirstResponseCopy(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.en_text = (BASE_DIR / self.manifest["files"]["enCopy"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["files"]["jaCopy"]).read_text(encoding="utf-8")

    def test_verify_passes(self) -> None:
        result = verifier.verify_pack()
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["sections"], 6)
        self.assertEqual(result["nullTokens"], 10)
        self.assertEqual(result["duplicates"], 0)
        self.assertEqual(result["missing"], 0)

    def test_sections_symmetric_en_ja(self) -> None:
        expected_ids = [f"EP-0{i}" for i in range(1, 7)]
        actual_ids = [s["id"] for s in self.manifest["sections"]]
        self.assertEqual(actual_ids, expected_ids)
        for sec in self.manifest["sections"]:
            self.assertIn(f"## {sec['enHeading']}", self.en_text)
            self.assertIn(f"## {sec['jaHeading']}", self.ja_text)

    def test_all_null_tokens_strictly_null_with_resolution_conditions(self) -> None:
        tokens = self.manifest["nullMaintainedTokens"]
        self.assertEqual(len(tokens), 10)
        for entry in tokens:
            self.assertIsNone(entry["value"])
            self.assertTrue(entry["resolutionCondition"].strip())
            self.assertIn(entry["token"], self.en_text)
            self.assertIn(entry["token"], self.ja_text)

    def test_non_email_and_security_policy(self) -> None:
        policy = self.manifest["contactPolicy"]
        self.assertTrue(policy["personalEmailUndisclosed"])
        self.assertEqual(policy["allowedMailtoCount"], 0)
        self.assertEqual(policy["allowedEmailAddressCount"], 0)
        self.assertNotIn("mailto:", self.en_text.lower())
        self.assertNotIn("mailto:", self.ja_text.lower())
        self.assertEqual(verifier.EMAIL_RE.findall(self.en_text), [])
        self.assertEqual(verifier.EMAIL_RE.findall(self.ja_text), [])
        self.assertIn("7 days", self.en_text)
        self.assertIn("7日以内", self.ja_text)

    def test_numerator_and_held_counters(self) -> None:
        c = self.manifest["counters"]
        self.assertEqual(c["directInputReadyBefore"], "0/1")
        self.assertEqual(c["directInputReadyAfter"], "1/1")
        self.assertEqual(c["liveEnterpriseProcurementResponseActual"], "0/1")
        self.assertEqual(c["liveAnnouncementActual"], "0/1")
        self.assertEqual(c["g1ActualCheck"], "0/1")
        self.assertEqual(c["phaseBActualCutover"], "0/2")
        self.assertEqual(c["seoLiveActual"], "0/6")
        self.assertEqual(c["upstreamApprovedActual"], "0/79")
        self.assertEqual(c["upstreamSentActual"], "0/79")

    def test_governance_flags_strict(self) -> None:
        gov = self.manifest["governance"]
        self.assertTrue(gov["stagingDraftPrOnly"])
        for key, value in gov.items():
            if key != "stagingDraftPrOnly":
                self.assertFalse(value, f"{key} must remain False")


if __name__ == "__main__":
    unittest.main()
