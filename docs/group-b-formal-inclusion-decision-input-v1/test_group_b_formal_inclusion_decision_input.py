#!/usr/bin/env python3
"""Static tests for Group B formal inclusion decision input."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "group-b-formal-inclusion-decision-input.json"
MD_PATH = BASE_DIR / "GROUP-B-FORMAL-INCLUSION-DECISION-INPUT.md"
FORBIDDEN_TOKENS = ("hold" + "48", "private" + "-prep", "private" + "_prep", "/working_dir/", "TBD", "TODO", "FIXME")


class TestGroupBFormalInclusionDecisionInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_unchanged_parent_14_of_26(self) -> None:
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["catalogRepoModified"])
        self.assertFalse(self.data["buildRepoModified"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["signed"])
        self.assertFalse(self.data["merged"])
        self.assertFalse(self.data["upstreamSent"])
        self.assertFalse(self.data["workflowDispatched"])
        self.assertFalse(self.data["newGatesOrDenominatorsAdded"])
        prog = self.data["progressTracking"]
        self.assertEqual(prog["internalGroupBDecisionInput"], "1/1")
        self.assertEqual(prog["parentGroupBCandidatesUnchanged"], "14/26")
        self.assertEqual(prog["parentGroupB4Unchanged"], "0/5")

    def test_all_required_targets_present_with_live_evidence(self) -> None:
        sec = self.data["sections"]
        self.assertEqual([x["id"] for x in sec["b4Target4"]], ["pg_graphql", "pg_jsonschema", "vectorscale", "wrappers"])
        self.assertEqual([x["id"] for x in sec["groupBCentralContractCurrent4"]], ["icu_ext", "hll", "pg_hashids", "sqlite_fdw"])
        self.assertEqual(sec["b3PgParquet"]["id"], "pg_parquet")
        self.assertEqual(
            [x["id"] for x in sec["deferredItems"]],
            ["zombodb", "parquet_fdw", "parquet_s3_fdw", "pg_mooncake", "citus", "documentdb", "pg_net"],
        )
        # Ensure pg_hashids is not falsely marked PASS while queued
        hashids = next(x for x in sec["groupBCentralContractCurrent4"] if x["id"] == "pg_hashids")
        self.assertIn("queued", hashids["technicalReadiness"])
        for ext_id in (
            "pg_graphql", "pg_jsonschema", "vectorscale", "wrappers",
            "icu_ext", "hll", "pg_hashids", "sqlite_fdw", "pg_parquet",
            "zombodb", "parquet_fdw", "parquet_s3_fdw", "pg_mooncake", "citus", "documentdb", "pg_net",
        ):
            self.assertIn(f"`{ext_id}`", self.md_text)

    def test_public_safety_and_no_mojibake(self) -> None:
        for label, text in (("json", self.json_text), ("md", self.md_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main()
