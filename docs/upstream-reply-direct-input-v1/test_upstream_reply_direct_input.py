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
        self.assertEqual(item["decision"], "reply")
        self.assertEqual(item["repository"], "pgaudit/set_user")
        self.assertIn("@dwsteele", item["draft_en"])
        self.assertIn("unofficial Windows builds", item["draft_en"])
        self.assertIn("Windows CI", item["draft_en"])
        for n in ("1.", "2.", "3."):
            self.assertIn(n, item["draft_en"])
        self.assertTrue(re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", item["translation_ja"]))
        self.assertGreaterEqual(len(item["nuanceNotes_ja"]), 3)

    def test_pre_send_checklist_complete(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        chk = data["preSendChecklist"]
        self.assertEqual(chk["targetId"], "set_user#102")
        self.assertEqual(chk["recipient"]["mention"], "@dwsteele")
        self.assertEqual(chk["thread"]["repository"], "pgaudit/set_user")
        self.assertEqual(chk["thread"]["number"], 102)
        self.assertEqual(chk["thread"]["url"], "https://github.com/pgaudit/set_user/issues/102")
        self.assertTrue(chk["signature"]["checks"])
        self.assertGreaterEqual(len(chk["factChecks"]), 4)
        md_text = MD_PATH.read_text(encoding="utf-8")
        self.assertIn("送信前チェックリスト", md_text)
        self.assertIn("https://github.com/pgaudit/set_user/issues/102", md_text)

    def test_closed_items_no_reply_decision_and_no_forbidden_tokens(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        expected_repos = {"plpgsql_check#237": "okbob/plpgsql_check", "pg_repack#503": "reorg/pg_repack"}
        for item in data["items"][1:]:
            self.assertEqual(item["decision"], "no_reply_needed")
            self.assertEqual(item["recommendation"], "no_reply_needed")
            self.assertFalse(item["sendReply"])
            self.assertEqual(item["repository"], expected_repos[item["id"]])
            self.assertTrue(item["reason_ja"].strip())
            self.assertGreaterEqual(len(item["grounds_ja"]), 3)

        combined = JSON_PATH.read_text(encoding="utf-8") + "\n" + MD_PATH.read_text(encoding="utf-8")
        for token in FORBIDDEN:
            self.assertNotIn(token.lower(), combined.lower(), f"Forbidden token found: {token}")


    def test_unconfirmed_items_and_live_verification(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["unconfirmedItems"]), 5)
        ver = data["liveThreadVerification"]
        self.assertEqual(ver["targetId"], "set_user#102")
        self.assertEqual(ver["state"], "OPEN")
        self.assertEqual(ver["latestCommentAuthor"], "dwsteele")
        md_text = MD_PATH.read_text(encoding="utf-8")
        self.assertIn("未確定／未検証事項一覧", md_text)

if __name__ == "__main__":
    unittest.main()
