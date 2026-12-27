#!/usr/bin/env python3
"""Regression tests for the 60-doc / 74-placement EN/JA link & display audit."""

from __future__ import annotations

import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
REPORT_PATH = HERE / "docs60-en-ja-link-display-report.json"


class Docs60EnJaLinkDisplayAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))

    def test_audited_counts_match_60_docs_74_placements(self) -> None:
        s = self.report["summary"]
        self.assertEqual(s["logicalDocumentsAudited"], 60)
        self.assertEqual(s["distinctRelativePathsAudited"], 62)
        self.assertEqual(s["totalPlacementsAudited"], 74)
        self.assertEqual(self.report["repositories"]["buildCleanCandidate"]["placementsAudited"], 22)
        self.assertEqual(self.report["repositories"]["catalogCleanCandidate"]["placementsAudited"], 52)
        self.assertGreater(s["totalRelativeLinksChecked"], 0)

    def test_zero_actual_defects_and_no_fabricated_patch(self) -> None:
        s = self.report["summary"]
        self.assertEqual(s["totalDefects"], 0)
        self.assertFalse(s["patchRequired"])
        for repo in self.report["repositories"].values():
            self.assertEqual(repo["defectCount"], 0)
            self.assertEqual(repo["missingPairFiles"], [])
            self.assertEqual(repo["missingPairLinks"], [])
            self.assertEqual(repo["brokenLinks"], [])
            self.assertEqual(repo["emptyLinks"], [])
            self.assertEqual(repo["fenceIssues"], [])
            self.assertEqual(repo["tableColumnMismatches"], [])
            self.assertEqual(repo["unexpectedTokens"], [])

    def test_deferred_wave_links_and_pending_cutover_tokens_tracked_transparently(self) -> None:
        s = self.report["summary"]
        self.assertEqual(s["expectedDeferredWaveLinksTotal"], 34)
        self.assertEqual(s["expectedPendingCutoverTokenFiles"], 6)
        self.assertEqual(
            self.report["repositories"]["buildCleanCandidate"]["expectedDeferredWaveLinksCount"], 8
        )
        self.assertEqual(
            self.report["repositories"]["catalogCleanCandidate"]["expectedDeferredWaveLinksCount"], 26
        )

    def test_numerator_and_non_mutation_invariants(self) -> None:
        num = self.report["numeratorEffect"]
        self.assertEqual(num["enJaLinkDisplayAudit"], {"before": "0/1", "after": "1/1"})
        self.assertEqual(num["candidateAppliedDocumentsMaintained"], "60/68")
        self.assertEqual(num["candidateAppliedPlacementsMaintained"], "74/84")
        self.assertEqual(num["cleanProductionAppliedMaintained"], "0/68")
        self.assertEqual(num["newGatesOrDenominatorsAdded"], 0)


if __name__ == "__main__":
    unittest.main()
