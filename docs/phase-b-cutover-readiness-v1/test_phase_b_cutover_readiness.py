#!/usr/bin/env python3
"""Unit tests for phase_b_cutover_readiness convergence pack."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import validate_phase_b_cutover_readiness as validator  # noqa: E402

READY_JSON = HERE / "phase-b-cutover-readiness.json"
OWNER_MD = HERE / "OWNER-SUMMARY-JA.md"


class TestPhaseBCutoverReadiness(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(READY_JSON.read_text(encoding="utf-8"))

    def test_committed_readiness_json_passes_all_validations(self) -> None:
        self.assertEqual(validator.validate_readiness(self.data), [])

    def test_detects_premature_g1_or_phase_b_execution(self) -> None:
        broken = copy.deepcopy(self.data)
        broken["status"]["g1ActualOwnerConfirmation"] = "1/1"
        broken["status"]["phaseBActualCutover"] = "1/2"
        errors = validator.validate_readiness(broken)
        self.assertTrue(any("g1ActualOwnerConfirmation" in e for e in errors))
        self.assertTrue(any("phaseBActualCutover" in e for e in errors))

    def test_detects_archive27_overlap_and_missing_dot_pr_binding(self) -> None:
        broken = copy.deepcopy(self.data)
        broken["exactTargets"]["archive27"]["rows"][0]["repositoryId"] = 1512723678
        broken["inputSourceBindings"] = [b for b in broken["inputSourceBindings"] if b["pr"] != 1596]
        errors = validator.validate_readiness(broken)
        self.assertTrue(any("overlap" in e for e in errors))
        self.assertTrue(any("#1596" in e for e in errors))

    def test_owner_summary_japanese_covers_required_figures_and_no_private_prep(self) -> None:
        md = OWNER_MD.read_text(encoding="utf-8")
        for token in (
            "1512723678",
            "1512723737",
            "60/68",
            "74/84",
            "46 枠",
            "52181849569",
            "66fb9539",
            "G1 実確認 `0/1`",
            "Phase B 実切替 `0/2`",
        ):
            self.assertIn(token, md)
        self.assertNotIn("private-prep", md.lower())


if __name__ == "__main__":
    unittest.main()
