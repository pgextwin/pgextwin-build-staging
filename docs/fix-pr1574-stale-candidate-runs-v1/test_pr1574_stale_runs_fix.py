#!/usr/bin/env python3
"""Regression tests for PR #1574 stale candidate HEAD/Run IDs/SHA-256 fix."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR))
import apply_pr1574_stale_runs_fix as mod  # noqa: E402

MANIFEST_PATH = DIR / "contradiction-fix-manifest.json"


class FixPr1574StaleCandidateRunsTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_all_ten_existing_approval_packs_recorded(self) -> None:
        packs = self.manifest["allTenApprovalPacksAlreadyExist"]
        self.assertEqual(len(packs), 10)
        pr_nums = {p["pr"] for p in packs}
        self.assertEqual(
            pr_nums,
            {1630, 1574, 1632, 1633, 1634, 1636, 1637, 1629, 1627, 1418},
        )

    def test_patch_check_passes(self) -> None:
        self.assertEqual(mod.main(["--check"]), 0)

    def test_transform_replaces_all_stale_values_cleanly(self) -> None:
        sample = (
            "HEAD `9db2ef3` runs `52164260529` `52164295745` `52164260518` "
            "sha `ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863` "
            "short `ff25d23ee9c5...`\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "summary.md"
            p.write_text(sample, encoding="utf-8")
            self.assertEqual(mod.main(["--apply", str(p)]), 0)
            after = p.read_text(encoding="utf-8")
            for old, new in mod.REPLACEMENTS:
                self.assertNotIn(old, after)
                self.assertIn(new, after)

    def test_metrics_maintained_unchanged(self) -> None:
        m = self.manifest["metrics"]
        self.assertEqual(m["contradictionFixBefore"], 0)
        self.assertEqual(m["contradictionFixAfter"], 1)
        self.assertEqual(m["g1ActualVerification"], 0)
        self.assertEqual(m["phaseBCutoverExecuted"], 0)
        self.assertEqual(m["publicDocsCandidateApplied"], 60)
        self.assertEqual(m["publicDocsPlacementsApplied"], 74)
        self.assertEqual(m["publicDocsCleanMainApplied"], 0)
        self.assertEqual(m["notIncludedLiveDisplayed"], 8)
        self.assertEqual(m["notIncludedLivePageCutover"], 0)
        self.assertEqual(m["upstreamOutreachSent"], 0)


if __name__ == "__main__":
    main()
