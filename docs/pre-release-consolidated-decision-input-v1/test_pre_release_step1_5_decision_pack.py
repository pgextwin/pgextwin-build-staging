#!/usr/bin/env python3
"""Static verification tests for Release Preparation 1-5 consolidated decision pack."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "pre-release-step1-5-decision-pack.json"
MD_PATH = BASE_DIR / "PRE-RELEASE-STEP1-5-DECISION-PACK.md"

FORBIDDEN_TOKENS = (
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working_dir/",
    "TBD",
    "TODO",
    "FIXME",
)
JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")


class TestPreReleaseStep1To5DecisionPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_and_unchanged_parent_numerators(self) -> None:
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["signed"])
        self.assertFalse(self.data["merged"])
        self.assertFalse(self.data["upstreamSent"])
        self.assertFalse(self.data["workflowDispatched"])
        self.assertFalse(self.data["newDenominatorsOrGatesAdded"])

        prog = self.data["progressTracking"]
        self.assertEqual(prog["internalConsolidatedDecisionInput"], "1/1")
        parents = prog["parentNumeratorsUnchanged"]
        self.assertEqual(parents["step1_pg_statsinfo"], "0/1")
        self.assertEqual(parents["step2_group_b_candidates"], "14/26")
        self.assertEqual(parents["step3_group_c1"], "0/3")
        self.assertEqual(parents["step4_group_a"], "0/3")
        self.assertEqual(parents["step5_odbc_fdw"], "0/1")

    def test_all_five_tracks_complete_and_verified(self) -> None:
        tracks = self.data["tracks"]
        self.assertEqual([t["trackNumber"] for t in tracks], [1, 2, 3, 4, 5])
        expected_counts = {1: 1, 2: 26, 3: 3, 4: 3, 5: 1}
        for t in tracks:
            num = t["trackNumber"]
            self.assertEqual(len(t["targetExtensions"]), expected_counts[num])
            self.assertEqual(len(set(t["targetExtensions"])), expected_counts[num])
            self.assertFalse(t["newPrepPerformed"])
            self.assertTrue(t["evidence"])
            for opt in ("include", "defer", "skip"):
                self.assertTrue(t["decisionOptions"][opt].strip())
            self.assertTrue(t["recommendation"].strip())
            self.assertGreaterEqual(len(t["postApprovalApplySteps"]), 3)
            for ext in t["targetExtensions"]:
                self.assertIn(f"`{ext}`", self.md_text)

    def test_owner_facing_notice_en_ja_and_anchors(self) -> None:
        notice = self.data["ownerFacingNotice"]
        self.assertIsNotNone(JA_CHAR_RE.search(notice["ja"]))
        self.assertIsNone(JA_CHAR_RE.search(notice["en"]))
        anchors = self.data["sourceAnchors"]
        self.assertEqual(anchors["evidenceDeltaHead"], "fd4c50a23f9b1007af47c321b5b58412fc1ee00a")
        self.assertEqual(anchors["catalogPr33Head"], "030f20ae684f092b06c08577edd87559c50dc949")
        self.assertEqual(anchors["notIncludedPublicApplyHead"], "b6390fd38bc7aa199db23734332a9d73f8d4356c")

    def test_public_safety_and_no_mojibake(self) -> None:
        for label, text in (("json", self.json_text), ("markdown", self.md_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main()
