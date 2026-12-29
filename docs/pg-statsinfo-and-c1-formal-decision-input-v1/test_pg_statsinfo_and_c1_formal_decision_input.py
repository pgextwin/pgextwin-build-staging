#!/usr/bin/env python3
"""Lightweight static tests for pg_statsinfo + Group C1 formal decision input."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "pg-statsinfo-and-c1-formal-decision-input.json"
MD_PATH = BASE_DIR / "PG-STATSINFO-AND-C1-FORMAL-DECISION-INPUT.md"
FORBIDDEN_TOKENS = ("hold" + "48", "private" + "-prep", "private" + "_prep", "/working_dir/", "TBD", "TODO", "FIXME")


class TestPgStatsinfoAndC1FormalDecisionInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_flags_and_unchanged_parent_numerators(self) -> None:
        self.assertTrue(self.data["internalDecisionInputOnly"])
        self.assertFalse(self.data["publicCopyIncluded"])
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["signed"])
        self.assertFalse(self.data["merged"])
        self.assertFalse(self.data["upstreamSent"])
        self.assertFalse(self.data["newGatesOrDenominatorsAdded"])
        prog = self.data["progressTracking"]
        self.assertEqual(prog["internalDecisionInput"], "1/1")
        self.assertEqual(prog["parentPgStatsinfoUnchanged"], "0/1")
        self.assertEqual(prog["parentGroupC1Unchanged"], "0/3")

    def test_four_items_evidence_and_apply_steps(self) -> None:
        ids = [i["id"] for i in self.data["items"]]
        self.assertEqual(ids, ["pg_statsinfo", "pg_jieba", "pg_tokenizer", "zhparser"])
        for item in self.data["items"]:
            self.assertTrue(item["evidence"])
            self.assertEqual(len(item["ownerDecisionChoices"]), 2)
            self.assertGreaterEqual(len(item["postDecisionApply"]["steps"]), 2)
            self.assertIn(f"`{item['id']}`", self.md_text)
        # Verify pg_statsinfo Catalog/CLI completed Run 52399060195 / artifact 18092643053
        stats = self.data["items"][0]
        cli_ev = next(e for e in stats["evidence"] if e["scope"] == "catalog-cli-windows-native")
        self.assertEqual(cli_ev["runId"], 52399060195)
        self.assertEqual(cli_ev["artifactId"], 18092643053)
        self.assertEqual(cli_ev["status"], "PASS")

    def test_public_safety_and_no_mojibake(self) -> None:
        for label, text in (("json", self.json_text), ("md", self.md_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main()
