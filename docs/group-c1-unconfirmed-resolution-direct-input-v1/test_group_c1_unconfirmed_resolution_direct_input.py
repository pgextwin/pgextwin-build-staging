#!/usr/bin/env python3
"""Self-check test suite for group-c1-unconfirmed-resolution-direct-input-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "group-c1-unconfirmed-resolution-direct-input.json"
MD_PATH = BASE_DIR / "GROUP-C1-UNCONFIRMED-RESOLUTION-DIRECT-INPUT.md"

JA_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold48", "private-prep", "private_master", "hold-group-", "TBD", "TODO", "FIXME")


class TestGroupC1UnconfirmedResolutionDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_guards_and_progress(self) -> None:
        self.assertEqual(self.data["progressDelta"], {"before": "0/3", "after": "3/3"})
        self.assertEqual(self.data["formalInclusionState"], "0/3")
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertFalse(guards["published"])
        self.assertFalse(guards["merged"])
        self.assertFalse(guards["formallyIncluded"])
        self.assertFalse(guards["signed"])
        self.assertFalse(guards["sendUpstream"])
        self.assertFalse(guards["containsPrivateMaster"])

        sync = self.data["notIncludedSyncConfirmation"]
        self.assertEqual(sync["presentIds"], [])
        self.assertFalse(sync["removalRequired"])
        self.assertIsNone(JA_RE.search(sync["note_en"]))
        self.assertIsNotNone(JA_RE.search(sync["note_ja"]))

    def test_three_c1_extensions_confirmed_and_unconfirmed(self) -> None:
        exts = self.data["extensions"]
        self.assertEqual([e["id"] for e in exts], ["pg_jieba", "pg_tokenizer", "zhparser"])

        by_id = {e["id"]: e for e in exts}
        for ext_id, ext in by_id.items():
            self.assertEqual(ext["progress"], "0/1 -> 1/1")
            self.assertEqual(ext["releaseAction"], "new_formal_inclusion")
            self.assertFalse(ext["confirmedFacts"]["notIncludedRemovalRequired"])
            self.assertTrue(ext["confirmedFacts"]["officialUrl"].startswith("https://github.com/"))

            lic = ext["licenseNoticeCopy"]
            self.assertIsNone(JA_RE.search(lic["en"]), f"Japanese char in {ext_id} licenseNoticeCopy.en")
            self.assertIsNotNone(JA_RE.search(lic["ja"]), f"No Japanese char in {ext_id} licenseNoticeCopy.ja")
            self.assertIn(lic["en"], self.md_text)
            self.assertIn(lic["ja"], self.md_text)

            self.assertGreaterEqual(len(ext["unconfirmedItems"]), 4)
            for item in ext["unconfirmedItems"]:
                self.assertTrue(item["item"].strip())
                self.assertTrue(item["resolutionCondition"].strip())
                self.assertTrue(item["verificationSource"].strip())

            meta = ext["packageMetaTemplate"]
            for req_key in ("officialUrl", "hasPatches", "upstreamDateKind", "upstreamUpdatedOn", "packagePublishedOn"):
                self.assertIn(req_key, meta)

        tok = by_id["pg_tokenizer"]
        self.assertFalse(tok["confirmedFacts"]["pg19Supported"])
        self.assertTrue(tok["confirmedFacts"]["packageLimitationsEntryRequired"])
        lim = tok["packageLimitationsCopy"]
        self.assertIsNotNone(lim)
        self.assertIsNone(JA_RE.search(lim["en"]))
        self.assertIsNotNone(JA_RE.search(lim["ja"]))
        for kw in ("gemma2b", "wiki_tocken", "pgrx =0.16.1", "PostgreSQL 19"):
            self.assertIn(kw, lim["en"])
            self.assertIn(kw, lim["ja"])
        self.assertIn(lim["en"], self.md_text)
        self.assertIn(lim["ja"], self.md_text)

    def test_no_mojibake_or_forbidden_tokens(self) -> None:
        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
