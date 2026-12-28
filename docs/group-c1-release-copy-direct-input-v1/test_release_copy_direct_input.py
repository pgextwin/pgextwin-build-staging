#!/usr/bin/env python3
"""Self-check for group-c1-release-copy-direct-input-v1."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent
JSON_PATH = DIR / "release-copy-direct-input.json"
MD_PATH = DIR / "RELEASE-COPY-DIRECT-INPUT.md"
JA_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
FORBIDDEN = ("hold48", "private-prep", "private_master", "hold-group-", "TBD", "TODO", "FIXME")


class TestGroupC1ReleaseCopyDirectInput(unittest.TestCase):
    def test_extensions_facts_announcements_and_safety_flags(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        md_text = MD_PATH.read_text(encoding="utf-8")

        self.assertEqual(data["progressDelta"], {"before": "0/3", "after": "3/3"})
        guards = data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertFalse(guards["formallyIncluded"])
        self.assertFalse(guards["published"])
        self.assertFalse(guards["merged"])
        self.assertFalse(guards["signed"])
        self.assertFalse(guards["sendUpstream"])
        self.assertFalse(guards["containsPrivateMaster"])
        self.assertEqual(data["catalogRegistryCheck"]["newAdditionsCount"], 3)
        self.assertEqual(data["catalogRegistryCheck"]["existingUpdatesCount"], 0)

        by_id = {e["id"]: e for e in data["extensions"]}
        self.assertEqual(list(by_id.keys()), ["pg_jieba", "pg_tokenizer", "zhparser"])

        for ext in data["extensions"]:
            ext_id = ext["id"]
            self.assertEqual(ext["releaseAction"], "new_formal_inclusion")
            self.assertTrue(ext["isNewAddition"])
            self.assertFalse(ext["existingCatalogExtension"])
            self.assertTrue(ext["summary_en"].strip())
            self.assertTrue(ext["summary_ja"].strip())
            self.assertFalse(JA_RE.search(ext["summary_en"]), f"Japanese char in {ext_id}.summary_en")
            self.assertTrue(JA_RE.search(ext["summary_ja"]), f"No Japanese char in {ext_id}.summary_ja")
            self.assertTrue(ext["announcement_en"].strip())
            self.assertIn(ext_id, ext["announcement_en"])
            self.assertTrue(ext["announcement_ja"].strip())
            self.assertIn(ext_id, ext["announcement_ja"])
            self.assertTrue(JA_RE.search(ext["announcement_ja"]), f"No Japanese char in {ext_id}.announcement_ja")
            self.assertIn(ext["announcement_en"], md_text)
            self.assertIn(ext["announcement_ja"], md_text)
            self.assertGreaterEqual(len(ext["needsConfirmation"]), 4)

        tok = by_id["pg_tokenizer"]
        self.assertIn("gemma2b", tok["summary_en"])
        self.assertIn("wiki_tocken", tok["summary_en"])
        self.assertIn("pgrx", tok["summary_en"])
        self.assertIn("PostgreSQL 19", tok["summary_en"])
        self.assertIn("gemma2b", tok["summary_ja"])
        self.assertIn("wiki_tocken", tok["summary_ja"])
        self.assertIn("pgrx", tok["summary_ja"])
        self.assertIn("gemma2b", tok["announcement_en"])
        self.assertIn("wiki_tocken", tok["announcement_en"])
        self.assertIn("gemma2b", tok["announcement_ja"])
        self.assertIn("wiki_tocken", tok["announcement_ja"])

    def test_discussion_announcement_and_checklist(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        ann = data["discussionAnnouncement"]
        self.assertTrue(3 <= len(ann["enSentences"]) <= 5)
        self.assertTrue(3 <= len(ann["jaSentences"]) <= 5)
        self.assertGreaterEqual(len(data["prePublishValueSwapChecklist"]), 7)

    def test_no_forbidden_tokens_or_mojibake(self) -> None:
        combined = JSON_PATH.read_text(encoding="utf-8") + "\n" + MD_PATH.read_text(encoding="utf-8")
        self.assertNotIn("\ufffd", combined)
        self.assertIn("要確認・真正値へ差し替え", combined)
        for token in FORBIDDEN:
            self.assertNotIn(token.lower(), combined.lower(), f"Forbidden token found: {token}")


if __name__ == "__main__":
    unittest.main()
