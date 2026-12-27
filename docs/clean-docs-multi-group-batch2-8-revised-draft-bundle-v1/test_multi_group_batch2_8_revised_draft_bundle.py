#!/usr/bin/env python3
"""Offline mechanical tests for blocked multi-group 16 docs batch 2 final (8 docs / 8 files / 10 slots)."""

import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


class TestMultiGroupBatch2FinalRevisedDraftBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_8_docs_4_themes_10_slots_no_overlap_with_other_sets(self):
        batch = self.data["batch"]
        selected = set(batch["selectedThemes"])
        self.assertEqual(
            batch["selectedThemes"],
            ["changelog", "reference-catalog-feed", "api-json-automation", "docs-hub"],
        )
        self.assertTrue(selected.isdisjoint(set(batch["excludedMultiGroupBatch1Themes"])))
        self.assertTrue(selected.isdisjoint(set(batch["excludedCliOnly28Themes"])))
        self.assertTrue(selected.isdisjoint(set(batch["excludedFixed6Themes"])))
        self.assertEqual(len(self.data["files"]), 8)

        slots = [s for f in self.data["files"] for s in f["writeSlots"]]
        self.assertEqual(len(slots), 10)
        self.assertEqual(len({s["slotId"] for s in slots}), 10)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/build-clean-candidate"), 2)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/catalog-clean-candidate"), 8)

    def test_2_all_8_files_exist_and_match_manifest_hashes(self):
        for f in self.data["files"]:
            p = PACK_DIR / f["draftRelPath"]
            self.assertTrue(p.is_file(), f"Missing {p}")
            raw = p.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
            self.assertEqual(len(raw), f["bytes"])
            self.assertEqual(len(raw.decode("utf-8").splitlines()), f["lines"])
            self.assertNotEqual(f["sha256"], f["preRevisionSha256In1416"])

    def test_3_all_9_uninjected_tokens_strictly_null_with_locations(self):
        uninjected = self.data["uninjectedNullTokens"]
        expected_tokens = {
            "{{CLI_VERSION}}",
            "{{RELEASE_TAG}}",
            "{{CLI_RELEASE_VERSION}}",
            "{{CLI_RELEASE_TAG}}",
            "{{RELEASE_DATE}}",
            "{{REVIEW_DATE}}",
            "{{SIGNED_FEED_ENDPOINT_URL}}",
            "{{JSON_SCHEMA_URL}}",
            "{{EXIT_CODE_SPEC_URL}}",
        }
        self.assertEqual(set(uninjected.keys()), expected_tokens)
        for tok, info in uninjected.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")
            self.assertTrue(info["resolutionCondition"])
            self.assertGreater(len(info["locations"]), 0, f"{tok} must list locations")

        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            found = sorted(set(TOKEN_RE.findall(text)))
            self.assertEqual(found, f["remainingUninjectedTokens"])
            self.assertTrue(set(found).issubset(expected_tokens))

    def test_4_policy_reflected_no_personal_email_and_no_undetermined_draft_notes(self):
        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            self.assertNotIn("mailto:", text)
            self.assertNotIn("@", text)
            self.assertNotIn("public URL undetermined", text)
            self.assertNotIn("公開 URL 未確定", text)
            self.assertNotIn("undetermined until release publication", text)
            self.assertNotIn("正式公開まで未確定", text)
            self.assertIn("GitHub Private Vulnerability Reporting", text)
            self.assertIn("GitHub Discussions", text)

        hub_en = (PACK_DIR / "files/catalog-clean-candidate/site/en/docs/index.md").read_text(encoding="utf-8")
        hub_ja = (PACK_DIR / "files/catalog-clean-candidate/site/ja/docs/index.md").read_text(encoding="utf-8")
        self.assertIn("docs/releases/release-notes-en.md", hub_en)
        self.assertIn("docs/releases/release-notes-ja.md", hub_ja)
        self.assertIn("Google Analytics 4 (GA4)", hub_en)
        self.assertIn("Google Analytics 4（GA4）", hub_ja)
        self.assertIn("90-day advance notice", hub_en)
        self.assertIn("90 日前", hub_ja)
        self.assertIn("within 7 days, best-effort", hub_en)
        self.assertIn("7 日以内のベストエフォート", hub_ja)

    def test_5_numerators_preserved(self):
        num = self.data["numerator"]
        self.assertEqual(num["multiGroupRevisedDraftBefore"], "8/16")
        self.assertEqual(num["multiGroupRevisedDraftAfter"], "16/16")
        self.assertEqual(num["batch2RevisedDraft"], "8/8")
        self.assertEqual(self.data["actual"]["readyActual"], "14/68")
        self.assertEqual(self.data["actual"]["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(self.data["actual"]["cleanApplied"], "0/68")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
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
