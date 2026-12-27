#!/usr/bin/env python3
"""Offline mechanical tests for the missing 4 docs revised draft bundle (64/68->68/68, 80/84->84/84)."""

import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


class TestMissing4RevisedDraftBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_4_docs_4_slots_live_preimage_absent(self):
        batch = self.data["batch"]
        self.assertEqual(batch["selectedThemes"], ["terms", "troubleshooting"])
        self.assertEqual(
            batch["selectedDocIds"],
            ["terms-en", "terms-ja", "troubleshooting-en", "troubleshooting-ja"],
        )
        self.assertEqual(len(self.data["files"]), 4)
        slots = [s for f in self.data["files"] for s in f["writeSlots"]]
        self.assertEqual(len(slots), 4)
        self.assertEqual(len({s["slotId"] for s in slots}), 4)
        for s in slots:
            self.assertEqual(s["repo"], "pgextwin/catalog-clean-candidate")
            self.assertEqual(s["applyAction"], "create")
            self.assertEqual(s["livePreimage"], "ABSENT")

    def test_2_all_4_files_exist_match_hashes_and_differ_from_1416(self):
        for f in self.data["files"]:
            p = PACK_DIR / f["draftRelPath"]
            self.assertTrue(p.is_file(), f"Missing {p}")
            raw = p.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
            self.assertEqual(len(raw), f["bytes"])
            self.assertEqual(len(raw.decode("utf-8").splitlines()), f["lines"])
            self.assertNotEqual(f["sha256"], f["preRevisionSha256In1416"])

    def test_3_exact_2_uninjected_tokens_strictly_null(self):
        uninjected = self.data["uninjectedNullTokens"]
        self.assertEqual(set(uninjected.keys()), {"{{EFFECTIVE_DATE}}", "{{DISCUSSIONS_URL}}"})
        for tok, info in uninjected.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")
            self.assertTrue(info["resolutionCondition"])
            self.assertGreater(len(info["locations"]), 0)

        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            found = sorted(set(TOKEN_RE.findall(text)))
            self.assertEqual(found, f["remainingUninjectedTokens"])
            if f["themeId"] == "terms":
                self.assertEqual(found, ["{{EFFECTIVE_DATE}}"])
            else:
                self.assertEqual(found, ["{{DISCUSSIONS_URL}}"])

    def test_4_en_ja_counterparts_owner_policy_and_no_personal_email(self):
        expected_cp_links = {
            "terms-en": "../../ja/docs/terms.md",
            "terms-ja": "../../en/docs/terms.md",
            "troubleshooting-en": "../../ja/docs/troubleshooting.md",
            "troubleshooting-ja": "../../en/docs/troubleshooting.md",
        }
        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            self.assertIn(expected_cp_links[f["docId"]], text)
            self.assertNotIn("mailto:", text)
            self.assertNotIn("@", text)
            self.assertNotIn("public URL undetermined", text)
            self.assertNotIn("公開 URL 未確定", text)
            self.assertNotIn("undetermined until release publication", text)
            self.assertNotIn("正式公開まで未確定", text)
            self.assertIn("GitHub Discussions", text)
            self.assertIn("GitHub Private Vulnerability Reporting", text)

        terms_en = (PACK_DIR / "files/catalog-clean-candidate/site/en/docs/terms.md").read_text(encoding="utf-8")
        terms_ja = (PACK_DIR / "files/catalog-clean-candidate/site/ja/docs/terms.md").read_text(encoding="utf-8")
        self.assertIn("90-day advance notice", terms_en)
        self.assertIn("90日前告知", terms_ja)
        self.assertIn("Google Analytics 4 (GA4)", terms_en)
        self.assertIn("Google Analytics 4（GA4）", terms_ja)

    def test_5_numerators_preserved(self):
        num = self.data["numerator"]
        self.assertEqual(num["revisedDraftIntegrationDocsBefore"], "64/68")
        self.assertEqual(num["revisedDraftIntegrationDocsAfter"], "68/68")
        self.assertEqual(num["revisedDraftIntegrationSlotsBefore"], "80/84")
        self.assertEqual(num["revisedDraftIntegrationSlotsAfter"], "84/84")
        self.assertEqual(num["missing4RevisedDraft"], "4/4")
        self.assertEqual(self.data["actual"]["readyActual"], "14/68")
        self.assertEqual(self.data["actual"]["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(self.data["actual"]["cleanApplied"], "0/68")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["noOverlapWithDot1452Or1454"])
        self.assertTrue(gov["noEarlyPhaseBOrSeoOrOutreach"])
        for flag in (
            "actualApply",
            "formalInclusion",
            "publication",
            "signing",
            "merge",
            "dispatch",
            "repoMutation",
            "upstreamSend",
            "externalRegistration",
            "githubFeatureToggle",
        ):
            self.assertFalse(gov[flag], f"governance.{flag} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
