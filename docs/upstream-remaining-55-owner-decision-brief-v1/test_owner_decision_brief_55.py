#!/usr/bin/env python3
"""Self-check for upstream-remaining-55-owner-decision-brief-v1."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent
JSON_PATH = DIR / "owner-decision-brief-55.json"
MD_PATH = DIR / "OWNER-DECISION-BRIEF-55.md"
FORBIDDEN = ("hold48", "private-prep", "TBD", "TODO", "FIXME")


class TestOwnerDecisionBrief55(unittest.TestCase):
    def test_exact_counts_and_safety(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        self.assertTrue(data["draftOnly"])
        self.assertFalse(data["sendUpstream"])
        t = data["totals"]
        self.assertEqual(t["allUpstreamItems"], 79)
        self.assertEqual(t["approvedReady"], 24)
        self.assertEqual(t["remainingForDecision"], 55)
        self.assertEqual(t["approvedReady"] + t["remainingForDecision"], t["allUpstreamItems"])

        counts = {g["id"]: g["count"] for g in data["groups"]}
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
        self.assertEqual(counts["hold-group-a"] + counts["hold-group-b"] + counts["hold-group-c"] + counts["hold-group-d"], 48)

    def test_unconfirmed_items_marked_and_no_forbidden_tokens(self) -> None:
        md = MD_PATH.read_text(encoding="utf-8")
        js = JSON_PATH.read_text(encoding="utf-8")
        self.assertIn("要確認", md)
        for token in FORBIDDEN:
            self.assertNotIn(token.lower(), (md + "\n" + js).lower(), f"Forbidden token found: {token}")


if __name__ == "__main__":
    unittest.main()
