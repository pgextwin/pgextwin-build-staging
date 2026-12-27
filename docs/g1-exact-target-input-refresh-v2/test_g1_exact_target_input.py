#!/usr/bin/env python3
"""Unit tests for G1 exact target final confirmation input refresh v2."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import validate_g1_exact_target_input as validator  # noqa: E402

INPUT_JSON = HERE / "g1-exact-target-input-v2.json"


class TestG1ExactTargetInputRefreshV2(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(INPUT_JSON.read_text(encoding="utf-8"))

    def test_committed_input_passes_all_validations(self) -> None:
        errors = validator.validate_input(self.data)
        self.assertEqual(errors, [])

    def test_detects_overlap_between_targets_and_archive27(self) -> None:
        broken = copy.deepcopy(self.data)
        broken["archive27Handling"]["rows"][0]["repositoryId"] = broken["exactFourTargets"][0]["current"]["repositoryId"]
        errors = validator.validate_input(broken)
        self.assertTrue(any("overlap" in e for e in errors))

    def test_detects_premature_g1_approval_or_mutation(self) -> None:
        broken = copy.deepcopy(self.data)
        broken["g1Status"]["g1ActualOwnerConfirmation"] = "1/1"
        broken["exactFourTargets"][0]["conditionalPhaseBTarget"]["executed"] = True
        errors = validator.validate_input(broken)
        self.assertTrue(any("g1ActualOwnerConfirmation" in e for e in errors))
        self.assertTrue(any("executed must be False" in e for e in errors))

    def test_detects_archive27_count_mismatch(self) -> None:
        broken = copy.deepcopy(self.data)
        broken["archive27Handling"]["rows"].pop()
        errors = validator.validate_input(broken)
        self.assertTrue(any("expected 27 archive rows" in e for e in errors))

    def test_records_latest_candidate_draft_heads_and_completion_prs(self) -> None:
        drafts = {(d["repo"], d["pr"]): d["head"] for d in self.data["observedCandidateDrafts"]}
        self.assertEqual(
            drafts[("pgextwin/build-clean-candidate", 1)],
            "9e22892bddda8caf1484ed4fbeef4abc6c9c0fb6",
        )
        self.assertEqual(
            drafts[("pgextwin/catalog-clean-candidate", 1)],
            "6e81bedbb974eccd4b265c66c996e3415e9a8fb9",
        )
        self.assertEqual(
            drafts[("pgextwin/catalog-clean-candidate", 2)],
            "c7a910f2a86abe5ce05bb61d12b92b31d9bc92f3",
        )
        r = self.data["candidateReadinessState"]
        self.assertEqual(r["publicDocsCandidateApplied"], {"documents": "58/68", "placements": "72/84"})
        self.assertEqual(r["publicDocsEnJaLinkDisplayAudit"]["pr"], 1597)
        self.assertEqual(r["notIncluded29CandidateDisplayAudit"]["pr"], 1599)
        self.assertEqual(r["preCutoverInspection"]["prs"], [1593, 1594])


if __name__ == "__main__":
    unittest.main()
