#!/usr/bin/env python3
"""Self-check for upstream-reply-direct-input-v1."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent
JSON_PATH = DIR / "upstream-reply-direct-input.json"
MD_PATH = DIR / "UPSTREAM-REPLY-DIRECT-INPUT.md"
FORBIDDEN = ("hold48", "private-prep", "TBD", "TODO", "FIXME", "[Insert")


class TestUpstreamReplyDirectInput(unittest.TestCase):
    def test_schema_and_safety_flags(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        self.assertTrue(data["draftOnly"])
        self.assertFalse(data["sendUpstream"])
        ids = [item["id"] for item in data["items"]]
        self.assertEqual(ids, ["set_user#102", "plpgsql_check#237", "pg_repack#503"])

    def test_set_user_draft_and_nuance(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        item = data["items"][0]
        self.assertEqual(item["recommendation"], "reply")
        self.assertIn("@dwsteele", item["draft_en"])
        self.assertIn("unofficial Windows builds", item["draft_en"])
        self.assertIn("Windows CI", item["draft_en"])
        self.assertTrue(re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", item["translation_ja"]))
        self.assertGreaterEqual(len(item["nuanceNotes_ja"]), 3)

    def test_closed_items_and_no_forbidden_tokens(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        for item in data["items"][1:]:
            self.assertEqual(item["recommendation"], "no_reply_needed")
            self.assertTrue(item["reason_ja"].strip())
            self.assertTrue(item["optionalShortThanks_en"].strip())
            self.assertTrue(item["optionalShortThanks_ja"].strip())

        combined = JSON_PATH.read_text(encoding="utf-8") + "\n" + MD_PATH.read_text(encoding="utf-8")
        for token in FORBIDDEN:
            self.assertNotIn(token.lower(), combined.lower(), f"Forbidden token found: {token}")


if __name__ == "__main__":
    unittest.main()
