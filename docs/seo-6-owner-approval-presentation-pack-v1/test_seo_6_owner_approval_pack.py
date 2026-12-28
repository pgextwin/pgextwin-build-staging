#!/usr/bin/env python3
"""Regression tests for the SEO 6-measure owner approval presentation pack."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
MANIFEST_PATH = DIR / "seo-6-owner-approval-manifest.json"
ONEPAGER_PATH = DIR / "SEO-6-OWNER-APPROVAL-ONEPAGER.md"


class Seo6OwnerApprovalPresentationPackTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.onepager = ONEPAGER_PATH.read_text(encoding="utf-8")

    def test_six_measures_in_strict_order_and_unexecuted(self) -> None:
        measures = self.manifest["measures"]
        self.assertEqual(len(measures), 6)
        self.assertEqual([m["order"] for m in measures], [1, 2, 3, 4, 5, 6])
        self.assertEqual(
            [m["slug"] for m in measures],
            [
                "google-search-console",
                "bing-webmaster-tools",
                "analytics",
                "winget",
                "scoop",
                "awesome-postgres",
            ],
        )
        for m in measures:
            self.assertFalse(m["executed"])
            self.assertGreater(m["estimatedMinutesMin"], 0)
            self.assertGreaterEqual(m["estimatedMinutesMax"], m["estimatedMinutesMin"])
            self.assertIn(m["name"], self.onepager)

    def test_total_estimated_minutes_matches_sum(self) -> None:
        measures = self.manifest["measures"]
        total_min = sum(m["estimatedMinutesMin"] for m in measures)
        total_max = sum(m["estimatedMinutesMax"] for m in measures)
        self.assertEqual(self.manifest["totalEstimatedOwnerMinutes"]["min"], total_min)
        self.assertEqual(self.manifest["totalEstimatedOwnerMinutes"]["max"], total_max)
        self.assertIn(f"約{total_min}〜{total_max}分", self.onepager)

    def test_deduplication_and_metrics_integrity(self) -> None:
        dedup = self.manifest["deduplicationRecord"]
        self.assertEqual(dedup["upstreamOutreach79AlreadyCoveredByPr"], 1418)
        self.assertEqual(dedup["reusedSeoRunbookPr"], 1419)
        self.assertEqual(dedup["reusedSeoChecklistPr"], 1508)
        self.assertEqual(dedup["waveBGa4DocsDirectInputPr"], 1614)

        metrics = self.manifest["metrics"]
        self.assertEqual(metrics["seoApprovalPresentationBefore"], 0)
        self.assertEqual(metrics["seoApprovalPresentationAfter"], 1)
        self.assertEqual(metrics["seoExternalMeasuresExecuted"], 0)
        self.assertEqual(metrics["upstreamOutreachSent"], 0)

        for pr_ref in ("#1418", "#1419", "#1508", "#1614"):
            self.assertIn(pr_ref, self.onepager)


if __name__ == "__main__":
    main()
