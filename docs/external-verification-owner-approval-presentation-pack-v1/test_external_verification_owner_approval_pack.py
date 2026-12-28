#!/usr/bin/env python3
"""Regression tests for the external verification (0/1) owner approval presentation pack."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
MANIFEST_PATH = DIR / "external-verification-owner-approval-manifest.json"
ONEPAGER_PATH = DIR / "EXTERNAL-VERIFICATION-OWNER-APPROVAL-ONEPAGER.md"


class ExternalVerificationOwnerApprovalPackTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.onepager = ONEPAGER_PATH.read_text(encoding="utf-8")

    def test_three_stages_fifteen_checks_unexecuted(self) -> None:
        stages = self.manifest["stages"]
        self.assertEqual([s["stage"] for s in stages], [1, 2, 3])
        all_ids: list[str] = []
        for s in stages:
            self.assertEqual(len(s["checks"]), 5)
            for chk in s["checks"]:
                self.assertFalse(chk["executed"])
                all_ids.append(chk["id"])
        expected_ids = [
            f"S{st}-{idx}" for st in (1, 2, 3) for idx in (1, 2, 3, 4, 5)
        ]
        self.assertEqual(all_ids, expected_ids)

    def test_total_estimated_minutes_matches_stage_sum(self) -> None:
        stages = self.manifest["stages"]
        total_min = sum(s["estimatedMinutesMin"] for s in stages)
        total_max = sum(s["estimatedMinutesMax"] for s in stages)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["min"], total_min)
        self.assertEqual(self.manifest["totalEstimatedMinutes"]["max"], total_max)
        self.assertIn(f"約{total_min}〜{total_max}分", self.onepager)

    def test_hard_stop_triggers_and_reused_pr_refs_present(self) -> None:
        for cid in ("S1-5", "S2-2", "S2-4", "S2-5"):
            self.assertIn(cid, self.manifest["hardStopCheckIds"])
            self.assertIn(cid, self.onepager)
        for pr_ref in ("#1494", "#1507", "#1519", "#1625", "#1627"):
            self.assertIn(pr_ref, self.onepager)

    def test_metrics_integrity(self) -> None:
        m = self.manifest["metrics"]
        self.assertEqual(m["externalVerificationApprovalPresentationBefore"], 0)
        self.assertEqual(m["externalVerificationApprovalPresentationAfter"], 1)
        self.assertEqual(m["externalVerificationExecuted"], 0)
        self.assertEqual(m["phaseBCutoverExecuted"], 0)
        self.assertEqual(m["seoExternalMeasuresExecuted"], 0)


if __name__ == "__main__":
    main()
