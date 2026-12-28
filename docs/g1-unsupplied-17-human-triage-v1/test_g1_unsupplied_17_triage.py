#!/usr/bin/env python3
"""Regression tests for G1 unsupplied 17 items human triage (anchored to PR #1622)."""

from __future__ import annotations

import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
MD_PATH = HERE / "G1_UNSUPPLIED_17_HUMAN_TRIAGE.md"
JSON_PATH = HERE / "g1-unsupplied-17-triage.json"

EXPECTED_17_KEYS = {
    "clean_build.actions_policy",
    "clean_build.has_discussions",
    "clean_build.has_wiki",
    "clean_build.homepage",
    "clean_build.main_protection",
    "clean_build.topics",
    "clean_build.workflow_permissions",
    "clean_catalog.actions_policy",
    "clean_catalog.has_wiki",
    "clean_catalog.homepage",
    "clean_catalog.main_protection",
    "clean_catalog.pages",
    "clean_catalog.topics",
    "clean_catalog.workflow_permissions",
    "legacy_build.actions_policy",
    "legacy_catalog.actions_policy",
    "legacy_catalog.existing_pages_stop_observed",
}


class G1Unsupplied17TriageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.md = MD_PATH.read_text(encoding="utf-8")
        self.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_exact_17_keys_partitioned_16_0_1_without_overlap(self) -> None:
        cats = self.data["categories"]
        a = [x["key"] for x in cats["owner_batch_approval"]]
        b = [x["key"] for x in cats["pre_approval_measurable"]]
        c = [x["key"] for x in cats["phase_b_execution_time_observed"]]

        self.assertEqual(len(a), 16)
        self.assertEqual(len(b), 0)
        self.assertEqual(len(c), 1)
        all_keys = a + b + c
        self.assertEqual(len(all_keys), 17)
        self.assertEqual(set(all_keys), EXPECTED_17_KEYS)

        s = self.data["summary"]
        self.assertEqual(s["totalUnsuppliedItems"], 17)
        self.assertEqual(s["ownerBatchApprovalConfirmedCount"], 16)
        self.assertEqual(s["preApprovalMeasurableCount"], 0)
        self.assertEqual(s["phaseBExecutionTimeObservedCount"], 1)
        self.assertEqual(s["newGatesOrDenominatorsAdded"], 0)

    def test_all_owner_approved_values_remain_null_and_markdown_lists_every_key(self) -> None:
        for cat_items in self.data["categories"].values():
            for item in cat_items:
                self.assertIsNone(item["ownerApprovedValue"])
                self.assertIn(item["key"], self.md)

    def test_source_anchor_and_remaining8_duplicate_record(self) -> None:
        src = self.data["sourceReference"]
        self.assertEqual(src["prNumber"], 1622)
        self.assertEqual(src["headRefOid"], "a621eb5104155576a31f54663d178e148ca78b0b")
        dup = self.data["remaining8DocsDuplicateCheck"]
        self.assertEqual(dup["deltaDocuments"], 0)
        self.assertEqual(dup["deltaPlacements"], 0)
        self.assertEqual(dup["remainingDocuments"], 8)
        self.assertEqual(dup["remainingPlacements"], 10)
        self.assertEqual([p["prNumber"] for p in dup["duplicatePrs"]], [1602, 1610, 1614])


if __name__ == "__main__":
    unittest.main()
