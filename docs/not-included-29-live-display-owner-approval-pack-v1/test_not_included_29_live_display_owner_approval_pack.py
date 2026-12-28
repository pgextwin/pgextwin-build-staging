#!/usr/bin/env python3
"""Regression tests for the non-included 29 live display owner approval pack."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
MANIFEST_PATH = DIR / "not-included-29-live-display-owner-approval-manifest.json"
ONEPAGER_PATH = DIR / "NOT-INCLUDED-29-LIVE-DISPLAY-OWNER-APPROVAL-ONEPAGER.md"


class NotIncluded29LiveDisplayOwnerApprovalPackTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.onepager = ONEPAGER_PATH.read_text(encoding="utf-8")

    def test_four_steps_unexecuted_and_time_sum(self) -> None:
        steps = self.manifest["steps"]
        self.assertEqual([s["order"] for s in steps], [1, 2, 3, 4])
        self.assertEqual([s["id"] for s in steps], ["NI-1", "NI-2", "NI-3", "NI-4"])
        for s in steps:
            self.assertFalse(s["executed"])
        total_min = sum(s["estimatedMinutesMin"] for s in steps)
        total_max = sum(s["estimatedMinutesMax"] for s in steps)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["min"], total_min)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["max"], total_max)
        self.assertIn(f"約{total_min}〜{total_max}分", self.onepager)

    def test_dedup_and_pr_references(self) -> None:
        dedup = self.manifest["priorityDeduplicationCheck"]
        self.assertEqual(dedup["candidate1PublicDocs68"]["existingPr"], 1636)
        self.assertEqual(dedup["candidate2NotIncludedLiveDisplay"]["status"], "SELECTED_NEW")
        for token in ("#1636", "#1625", "#1621", "#1629", "#1630", "sslutils"):
            self.assertIn(token, self.onepager)

    def test_metrics_integrity_and_maintained_values(self) -> None:
        m = self.manifest["metrics"]
        self.assertEqual(m["notIncludedLiveDisplayApprovalPresentationBefore"], 0)
        self.assertEqual(m["notIncludedLiveDisplayApprovalPresentationAfter"], 1)
        self.assertEqual(m["notIncludedLiveDisplayed"], 8)
        self.assertEqual(m["notIncludedTotal"], 29)
        self.assertEqual(m["notIncludedLivePageCutover"], 0)
        self.assertEqual(m["g1ActualVerification"], 0)
        self.assertEqual(m["phaseBCutoverExecuted"], 0)
        self.assertEqual(m["publicDocsCandidateApplied"], 60)
        self.assertEqual(m["publicDocsCleanMainApplied"], 0)
        self.assertEqual(m["upstreamOutreachSent"], 0)


if __name__ == "__main__":
    main()
