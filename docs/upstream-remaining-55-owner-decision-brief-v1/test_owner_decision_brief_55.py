#!/usr/bin/env python3
"""Self-check for upstream-remaining-55-owner-decision-brief-v1."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent
JSON_PATH = DIR / "owner-decision-brief-55.json"
MD_PATH = DIR / "OWNER-DECISION-BRIEF-55.md"
FORBIDDEN = ("hold" + "48", "private" + "-prep", "T" + "BD", "TO" + "DO", "FIX" + "ME")


class TestOwnerDecisionBrief55(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.js = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.js)

    def test_exact_counts_24_1_6_48_equals_79_and_safety(self) -> None:
        d = self.data
        self.assertTrue(d["draftOnly"])
        for k in ("formallyIncluded", "published", "merged", "signed", "sendUpstream"):
            self.assertFalse(d[k], f"{k} must be False")

        t = d["totals"]
        self.assertEqual(t["allUpstreamItems"], 79)
        self.assertEqual(t["approvedReady"], 24)
        self.assertEqual(t["sentActual"], 24)
        self.assertEqual(t["remainingForDecision"], 55)
        self.assertEqual(t["presentationReadyRemaining"], 55)
        self.assertEqual(t["presentationReadyTotal"], 79)
        self.assertEqual(t["defer"], 1)
        self.assertEqual(t["watch"], 6)
        self.assertEqual(t["hold"], 48)
        self.assertEqual(t["approvedReady"] + t["defer"] + t["watch"] + t["hold"], 79)
        self.assertEqual(t["approvedReady"] + t["remainingForDecision"], t["allUpstreamItems"])

        counts = {g["id"]: g["count"] for g in d["groups"]}
        self.assertEqual(
            counts,
            {
                "defer": 1,
                "watch": 6,
                "hold-group-a": 8,
                "hold-group-b": 26,
                "hold-group-c": 12,
                "hold-group-d": 2,
            },
        )
        self.assertEqual(sum(counts.values()), 55)
        self.assertEqual(
            counts["hold-group-a"] + counts["hold-group-b"] + counts["hold-group-c"] + counts["hold-group-d"],
            48,
        )

    def test_reused_final_copy_prs_and_presentation_order(self) -> None:
        reused = self.data["reusedFinalCopyPrs"]
        self.assertEqual(sum(v["count"] for v in reused.values()), 55)
        self.assertEqual(
            {v["pr"] for v in reused.values()},
            {1838, 1839, 1840, 1842, 1844, 1846, 1849},
        )

        order = self.data["presentationOrder"]
        self.assertEqual(
            order,
            ["defer", "hold-group-d", "watch", "hold-group-a", "hold-group-b", "hold-group-c"],
        )
        self.assertEqual([g["id"] for g in self.data["groups"]], order)
        self.assertEqual([g["presentationOrder"] for g in self.data["groups"]], [1, 2, 3, 4, 5, 6])

    def test_synced_candidate_and_not_included_inputs(self) -> None:
        sync = self.data["syncedCandidateAndNotIncludedInputs"]
        self.assertEqual(sync["consolidatedDecisionInputPr"], 1889)
        self.assertEqual(sync["step6NotIncludedCopyPr"], 1850)
        ni = sync["notIncludedFourCategoriesBaseline"]
        self.assertEqual(ni["pgagentReclassifiedTo"], "out-of-scope")
        self.assertEqual(
            ni["counts"],
            {"in-progress": 9, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 9},
        )
        self.assertEqual(sum(ni["counts"].values()), 30)
        self.assertEqual(ni["total"], 30)
        self.assertEqual(ni["inProgressListCount"], 9)

        st = self.data["sendTimingClassification"]
        self.assertTrue(st["sendAfterFormalInclusionConfirmed"])
        self.assertTrue(st["doNotSendNow"])

    def test_unconfirmed_items_marked_and_no_forbidden_tokens(self) -> None:
        self.assertIn("要確認", self.md)
        for token in FORBIDDEN:
            self.assertNotIn(token.lower(), (self.md + "\n" + self.js).lower(), f"Forbidden token found: {token}")


if __name__ == "__main__":
    unittest.main()
