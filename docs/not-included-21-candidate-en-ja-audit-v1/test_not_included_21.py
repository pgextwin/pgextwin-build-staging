#!/usr/bin/env python3
"""Regression tests for the 21 not-yet-live non-included items EN/JA candidate audit."""

from __future__ import annotations

import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
REPORT_PATH = HERE / "not-included-21-en-ja-report.json"
PATCH_PATH = HERE / "candidate.patch"


class NotIncluded21CandidateEnJaAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        self.patch = PATCH_PATH.read_text(encoding="utf-8")

    def test_21_items_x_en_ja_42_displays_zero_data_defects(self) -> None:
        s = self.report["summary"]
        self.assertEqual(s["candidateTotalItems"], 29)
        self.assertEqual(s["existingLiveDisplayedItems"], 8)
        self.assertEqual(s["auditedNotYetLiveItems"], 21)
        self.assertEqual(s["auditedEnJaDisplays"], 42)
        self.assertEqual(s["dataAndRenderingDefects"], 0)
        self.assertEqual(len(self.report["items21"]), 21)
        for item in self.report["items21"]:
            self.assertTrue(item["enRenderedExact"], f"EN mismatch for {item['id']}")
            self.assertTrue(item["jaRenderedExact"], f"JA mismatch for {item['id']}")
            self.assertEqual(item["defects"], [])
            self.assertEqual(item["lastReviewedOn"], "2026-12-21")
            self.assertTrue(item["officialUrl"].startswith("https://"))

    def test_two_translation_link_defects_identified_and_patched(self) -> None:
        s = self.report["summary"]
        self.assertEqual(s["pageTranslationLinkDefects"], 2)
        self.assertEqual(s["totalDefects"], 2)
        self.assertTrue(s["patchProvided"])
        self.assertEqual(s["patchResolvesDefects"], 2)
        self.assertIn("--- a/site/en/index.html", self.patch)
        self.assertIn("+++ b/site/en/index.html", self.patch)
        self.assertIn("--- a/site/ja/index.html", self.patch)
        self.assertIn("+++ b/site/ja/index.html", self.patch)
        self.assertIn('<nav aria-label="Language"><a href="../ja/">日本語</a></nav>', self.patch)
        self.assertIn('<nav aria-label="Language"><a href="../en/">English</a></nav>', self.patch)

    def test_numerator_and_invariants_preserved(self) -> None:
        num = self.report["numeratorEffect"]
        self.assertEqual(num["notIncludedCandidateEnJaAudit"], {"before": "0/1", "after": "1/1"})
        self.assertEqual(num["liveDisplayedMaintained"], "8/29")
        self.assertEqual(num["livePageCutoverMaintained"], "0/21")
        self.assertEqual(num["newGatesOrDenominatorsAdded"], 0)
        self.assertTrue(
            self.report["candidateSources"]["catalogCleanCandidatePr2"][
                "notIncludedFilesIdenticalToMain"
            ]
        )


if __name__ == "__main__":
    unittest.main()
