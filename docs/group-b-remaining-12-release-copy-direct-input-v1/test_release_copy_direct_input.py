#!/usr/bin/env python3
"""Self-check test suite for group-b-remaining-12-release-copy-direct-input-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "release-copy-direct-input.json"
MD_PATH = BASE_DIR / "RELEASE-COPY-DIRECT-INPUT.md"

EXPECTED_BY_BATCH = {
    "B3": ["parquet_fdw", "parquet_s3_fdw", "pg_parquet", "pg_mooncake"],
    "B4": ["pg_graphql", "pg_jsonschema", "vectorscale", "wrappers", "zombodb"],
    "B6": ["citus", "documentdb", "pg_net"],
}

EXPECTED_PR1829_COMPLETED = {
    "hll",
    "pg_hashids",
    "icu_ext",
    "pgauditlogtofile",
    "pgextwlist",
    "sqlite_fdw",
    "mongo_fdw",
    "mysql_fdw",
    "redis_fdw",
    "tds_fdw",
    "pg_clickhouse",
    "pljava",
    "plv8",
    "pgsodium",
}

EXPECTED_PR33_CATEGORIES = {
    "pg_mooncake": "out-of-scope",
    "pg_jsonschema": "in-progress",
    "zombodb": "out-of-scope",
    "citus": "ineligible-by-terms",
    "documentdb": "out-of-scope",
    "pg_net": "out-of-scope",
}

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold48", "private-prep", "private_master", "hold-group-", "TBD", "TODO", "FIXME")


class TestGroupBRemaining12ReleaseCopyDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_scope_non_duplication(self) -> None:
        self.assertEqual(
            self.data["bundleId"], "group-b-remaining-12-release-copy-direct-input-v1"
        )
        self.assertEqual(self.data["progressDelta"], {"before": "0/12", "after": "12/12"})
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertFalse(guards["formallyIncluded"])
        self.assertFalse(guards["published"])
        self.assertFalse(guards["merged"])
        self.assertFalse(guards["signed"])
        self.assertFalse(guards["sendUpstream"])
        self.assertFalse(guards["containsPrivateMaster"])
        self.assertIn("PR #1829", self.data["nonDuplicationReference"]["completed14PackPr"])
        self.assertEqual(self.data["catalogRegistryCheck"]["newAdditionsCount"], 12)
        self.assertEqual(self.data["catalogRegistryCheck"]["existingUpdatesCount"], 0)

        scope = self.data["scopeSummary"]
        self.assertEqual(scope["groupBTotal"], 26)
        self.assertEqual(scope["alreadyCoveredByPr1829"], 14)
        self.assertEqual(scope["thisBundleIncompleteCount"], 12)
        self.assertEqual(
            scope["alreadyCoveredByPr1829"] + scope["thisBundleIncompleteCount"],
            scope["groupBTotal"],
        )
        self.assertEqual(scope["byBatch"], {"B3": 4, "B4": 5, "B6_remaining": 3})
        self.assertEqual(set(scope["pr1829CompletedIdsExcludedHere"]), EXPECTED_PR1829_COMPLETED)

    def test_exact_12_extensions_summaries_and_announcements(self) -> None:
        extensions = self.data["extensions"]
        self.assertEqual(len(extensions), 12)

        expected_pairs = [
            (batch, ext_id)
            for batch, ids in EXPECTED_BY_BATCH.items()
            for ext_id in ids
        ]
        actual_pairs = [(item["batch"], item["id"]) for item in extensions]
        self.assertEqual(actual_pairs, expected_pairs)

        this_ids = {item["id"] for item in extensions}
        self.assertEqual(len(this_ids), 12)
        self.assertTrue(this_ids.isdisjoint(EXPECTED_PR1829_COMPLETED))

        for item in extensions:
            ext_id = item["id"]
            self.assertEqual(
                item["candidateStatus"], "candidate_incomplete_not_formally_included"
            )
            self.assertEqual(item["releaseAction"], "new_formal_inclusion")
            self.assertTrue(item["isNewAddition"])
            self.assertFalse(item["existingCatalogExtension"])
            self.assertEqual(
                item["catalogPr33NotIncludedCategory"],
                EXPECTED_PR33_CATEGORIES.get(ext_id),
            )
            self.assertTrue(item["category"])
            self.assertTrue(item["summary_en"].strip())
            self.assertIsNone(
                JA_CHAR_RE.search(item["summary_en"]),
                f"summary_en for {ext_id} must not contain Japanese characters",
            )
            self.assertTrue(item["summary_ja"].strip())
            self.assertIsNotNone(
                JA_CHAR_RE.search(item["summary_ja"]),
                f"summary_ja for {ext_id} must contain Japanese characters",
            )
            self.assertTrue(item["announcement_en"].strip())
            self.assertIn(ext_id, item["announcement_en"])
            self.assertTrue(item["announcement_ja"].strip())
            self.assertIn(ext_id, item["announcement_ja"])
            self.assertIsNotNone(
                JA_CHAR_RE.search(item["announcement_ja"]),
                f"announcement_ja for {ext_id} must contain Japanese characters",
            )
            self.assertGreaterEqual(len(item["needsConfirmation"]), 5)
            self.assertTrue(
                any("要確認・真正値へ差し替え" in note for note in item["needsConfirmation"]),
                f"{ext_id} needsConfirmation must include 要確認・真正値へ差し替え",
            )
            self.assertIn(f"`{ext_id}`", self.md_text)
            self.assertIn(item["announcement_en"], self.md_text)
            self.assertIn(item["announcement_ja"], self.md_text)

    def test_discussion_announcements_and_checklist(self) -> None:
        ann = self.data["discussionAnnouncement"]
        self.assertEqual(
            ann["status"],
            "template_for_post_candidate_completion_and_formal_release_only",
        )
        en_sentences = ann["enSentences"]
        ja_sentences = ann["jaSentences"]

        self.assertGreaterEqual(len(en_sentences), 3)
        self.assertLessEqual(len(en_sentences), 5)
        self.assertGreaterEqual(len(ja_sentences), 3)
        self.assertLessEqual(len(ja_sentences), 5)

        en_joined = " ".join(en_sentences)
        ja_joined = " ".join(ja_sentences)
        self.assertIsNotNone(JA_CHAR_RE.search(ja_joined))

        for item in self.data["extensions"]:
            self.assertIn(item["id"], en_joined)
            self.assertIn(item["id"], ja_joined)

        checklist = self.data["prePublishValueSwapChecklist"]
        self.assertGreaterEqual(len(checklist), 8)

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
