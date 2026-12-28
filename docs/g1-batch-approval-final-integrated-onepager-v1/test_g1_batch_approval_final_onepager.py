#!/usr/bin/env python3
"""Regression tests for the final integrated G1 owner batch-approval 1-pager."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
MANIFEST_PATH = DIR / "g1-batch-approval-final-manifest.json"
ONEPAGER_PATH = DIR / "G1-BATCH-APPROVAL-FINAL-ONEPAGER.md"


class G1BatchApprovalFinalOnepagerTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.onepager = ONEPAGER_PATH.read_text(encoding="utf-8")

    def test_required_prs_referenced_in_manifest_and_onepager(self) -> None:
        prs = self.manifest["integratedPrs"]
        numbers = {v["number"] for v in prs.values()}
        for required in (1616, 1626, 1627, 1629, 1614, 1625, 1628, 1574, 1418):
            self.assertIn(required, numbers)
            self.assertIn(f"#{required}", self.onepager)

    def test_three_candidate_runs_and_candidate_only_sha256(self) -> None:
        runs = self.manifest["verifiedCandidateRuns"]["runs"]
        self.assertEqual([r["runId"] for r in runs], [52199960324, 52199960358, 52199992931])
        for r in runs:
            self.assertEqual(r["conclusion"], "success")
            self.assertIn(str(r["runId"]), self.onepager)
        build_run = runs[1]
        self.assertEqual(
            build_run["exeSha256"],
            "bd376f116abc50f1ca5e64b1904fb5bbc5002fb13a1dc687a4674fea2c255230",
        )
        self.assertFalse(build_run["signed"])
        self.assertFalse(build_run["published"])
        self.assertIn(build_run["exeSha256"], self.onepager)

    def test_maintained_numerators_not_inflated(self) -> None:
        m = self.manifest["metrics"]
        self.assertEqual(m["g1FinalIntegratedPresentationUpdated"], 1)
        self.assertEqual(m["g1ActualVerification"], 0)
        self.assertEqual(m["phaseBActualCutover"], 0)
        self.assertEqual(m["publicDocsCandidateApplied"], 60)
        self.assertEqual(m["publicDocsPlacementsApplied"], 74)
        self.assertEqual(m["publicDocsCleanMainApplied"], 0)
        self.assertEqual(m["externalVerificationExecuted"], 0)
        self.assertEqual(m["seoExternalMeasuresExecuted"], 0)
        self.assertEqual(m["cliEvidenceClosedSlots"], 296)


if __name__ == "__main__":
    main()
