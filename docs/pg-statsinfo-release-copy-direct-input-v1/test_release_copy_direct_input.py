#!/usr/bin/env python3
"""Self-check test suite for pg-statsinfo-release-copy-direct-input-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "release-copy-direct-input.json"
MD_PATH = BASE_DIR / "RELEASE-COPY-DIRECT-INPUT.md"

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold48", "private-prep", "private_master", "hold-group-", "TBD", "TODO", "FIXME")


class TestPgStatsinfoReleaseCopyDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags(self) -> None:
        self.assertEqual(self.data["bundleId"], "pg-statsinfo-release-copy-direct-input-v1")
        self.assertEqual(self.data["progressDelta"], {"before": "0/1", "after": "1/1"})
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertFalse(guards["formallyIncluded"])
        self.assertFalse(guards["published"])
        self.assertFalse(guards["merged"])
        self.assertFalse(guards["signed"])
        self.assertFalse(guards["sendUpstream"])
        self.assertFalse(guards["containsPrivateMaster"])
        self.assertEqual(self.data["catalogRegistryCheck"]["newAdditionsCount"], 1)
        self.assertEqual(self.data["catalogRegistryCheck"]["existingUpdatesCount"], 0)

    def test_extension_metadata_summaries_and_announcements(self) -> None:
        ext = self.data["extension"]
        self.assertEqual(ext["id"], "pg_statsinfo")
        self.assertEqual(ext["releaseAction"], "new_formal_inclusion")
        self.assertTrue(ext["isNewAddition"])
        self.assertFalse(ext["existingCatalogExtension"])
        self.assertEqual(ext["candidateStatus"], "candidate_only_not_formally_included")
        self.assertEqual(ext["category"], "monitoring")
        self.assertEqual(ext["officialUrl"], "https://github.com/ossc-db/pg_statsinfo")
        self.assertTrue(ext["requiresSharedPreloadLibraries"])

        self.assertTrue(ext["summary_en"].strip())
        self.assertIsNone(
            JA_CHAR_RE.search(ext["summary_en"]),
            "summary_en must not contain Japanese characters",
        )
        self.assertTrue(ext["summary_ja"].strip())
        self.assertIsNotNone(
            JA_CHAR_RE.search(ext["summary_ja"]),
            "summary_ja must contain Japanese characters",
        )

        self.assertTrue(ext["announcement_en"].strip())
        self.assertIn("pg_statsinfo", ext["announcement_en"])
        self.assertTrue(ext["announcement_ja"].strip())
        self.assertIn("pg_statsinfo", ext["announcement_ja"])
        self.assertIsNotNone(JA_CHAR_RE.search(ext["announcement_ja"]))

        self.assertIn(ext["summary_en"], self.md_text)
        self.assertIn(ext["summary_ja"], self.md_text)
        self.assertIn(ext["announcement_en"], self.md_text)
        self.assertIn(ext["announcement_ja"], self.md_text)
        self.assertGreaterEqual(len(ext["verifiedSourcePrs"]), 5)
        self.assertGreaterEqual(len(ext["needsConfirmation"]), 7)
        self.assertTrue(
            any("要確認・真正値へ差し替え" in item for item in ext["needsConfirmation"])
        )

        # Verify PG19 is explicitly marked experimental/unconfirmed
        self.assertIn("unconfirmed", ext["candidateTrialStatusByPgMajor"]["19"])

    def test_discussion_announcements_and_checklist(self) -> None:
        ann = self.data["discussionAnnouncement"]
        self.assertEqual(ann["status"], "template_for_post_formal_release_only")
        en_sentences = ann["enSentences"]
        ja_sentences = ann["jaSentences"]

        self.assertGreaterEqual(len(en_sentences), 3)
        self.assertLessEqual(len(en_sentences), 5)
        self.assertGreaterEqual(len(ja_sentences), 3)
        self.assertLessEqual(len(ja_sentences), 5)

        en_joined = " ".join(en_sentences)
        ja_joined = " ".join(ja_sentences)
        self.assertIn("pg_statsinfo", en_joined)
        self.assertIn("pg_statsinfo", ja_joined)
        self.assertIsNotNone(JA_CHAR_RE.search(ja_joined))

        checklist = self.data["prePublishValueSwapChecklist"]
        self.assertGreaterEqual(len(checklist), 7)

    def test_text_hygiene_and_no_forbidden_tokens(self) -> None:
        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertIn("要確認・真正値へ差し替え", text, f"{label} missing placeholder marker")
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(
                    token.lower(),
                    lowered,
                    f"{label} contains forbidden token {token}",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
