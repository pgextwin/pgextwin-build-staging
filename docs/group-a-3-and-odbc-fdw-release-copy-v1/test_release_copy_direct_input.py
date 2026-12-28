#!/usr/bin/env python3
"""Self-check for group-a-3-and-odbc-fdw-release-copy-v1."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent
JSON_PATH = DIR / "release-copy-direct-input.json"
MD_PATH = DIR / "RELEASE-COPY-DIRECT-INPUT.md"
JA_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
FORBIDDEN = ("hold48", "private-prep", "private_master", "hold-group-", "tbd", "todo", "fixme")


class TestReleaseCopyDirectInput(unittest.TestCase):
    def test_extensions_and_safety_flags(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["progressDelta"], {"before": "0/4", "after": "4/4"})

        guards = data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertFalse(guards["published"])
        self.assertFalse(guards["merged"])
        self.assertFalse(guards["formallyIncluded"])
        self.assertFalse(guards["signed"])
        self.assertFalse(guards["sendUpstream"])
        self.assertFalse(guards["containsPrivateMaster"])

        ids = [e["id"] for e in data["extensions"]]
        self.assertEqual(ids, ["pg_stat_kcache", "pg_uuidv7", "pg_similarity", "odbc_fdw"])
        for ext in data["extensions"]:
            self.assertTrue(ext["summary_en"].strip())
            self.assertTrue(ext["summary_ja"].strip())
            self.assertTrue(ext["announcement_en"].strip())
            self.assertTrue(ext["announcement_ja"].strip())
            self.assertFalse(JA_RE.search(ext["summary_en"]), f"Japanese char in {ext['id']}.summary_en")
            self.assertTrue(JA_RE.search(ext["summary_ja"]), f"No Japanese char in {ext['id']}.summary_ja")
            self.assertTrue(JA_RE.search(ext["announcement_ja"]), f"No Japanese char in {ext['id']}.announcement_ja")
            self.assertGreaterEqual(len(ext["verifiedSources"]), 2)
            self.assertGreaterEqual(len(ext["needsConfirmation"]), 3)

    def test_odbc_fdw_is_fork_switch_update_not_new_addition(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        by_id = {e["id"]: e for e in data["extensions"]}
        for new_id in ("pg_stat_kcache", "pg_uuidv7", "pg_similarity"):
            self.assertEqual(by_id[new_id]["releaseAction"], "new_formal_inclusion")
            self.assertTrue(by_id[new_id]["isNewAddition"])
            self.assertFalse(by_id[new_id]["existingCatalogExtension"])

        odbc = by_id["odbc_fdw"]
        self.assertEqual(odbc["releaseAction"], "formal_source_switch_update")
        self.assertFalse(odbc["isNewAddition"])
        self.assertTrue(odbc["existingCatalogExtension"])
        self.assertEqual(odbc["existingCatalogCountContext"], 63)
        self.assertEqual(odbc["version"], "0.5.2.3")
        self.assertEqual(odbc["packagingRevision"], "windows.2")
        self.assertEqual(odbc["buildSourceFork"], "ShutenOishi/odbc_fdw")
        self.assertIn("not a new addition", odbc["announcement_en"])
        self.assertIn("0.5.2.3", odbc["announcement_en"])
        self.assertIn("windows.2", odbc["announcement_en"])
        self.assertIn("新規追加ではなく", odbc["announcement_ja"])
        self.assertIn("0.5.2.3", odbc["announcement_ja"])
        self.assertIn("windows.2", odbc["announcement_ja"])
        self.assertIn("既収録 63 拡張", odbc["announcement_ja"])

    def test_discussion_announcement_length(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        ann = data["discussionAnnouncement"]
        self.assertTrue(3 <= len(ann["enSentences"]) <= 5)
        self.assertTrue(3 <= len(ann["jaSentences"]) <= 5)
        self.assertIn("0.5.2.3", " ".join(ann["enSentences"]))
        self.assertIn("windows.2", " ".join(ann["enSentences"]))
        self.assertIn("0.5.2.3", " ".join(ann["jaSentences"]))
        self.assertIn("windows.2", " ".join(ann["jaSentences"]))
        self.assertGreaterEqual(len(data["prePublishValueSwapChecklist"]), 6)

    def test_no_forbidden_tokens_or_mojibake(self) -> None:
        combined = JSON_PATH.read_text(encoding="utf-8") + "\n" + MD_PATH.read_text(encoding="utf-8")
        self.assertNotIn("\ufffd", combined)
        self.assertIn("要確認", combined)
        for token in FORBIDDEN:
            self.assertNotIn(token, combined.lower(), f"Forbidden token found: {token}")


if __name__ == "__main__":
    unittest.main()
