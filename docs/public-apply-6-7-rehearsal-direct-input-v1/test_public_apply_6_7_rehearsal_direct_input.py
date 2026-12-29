#!/usr/bin/env python3
"""Static tests verifying Track 6 & Track 7 public-apply rehearsal direct input."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "public-apply-6-7-rehearsal-direct-input.json"
MD_PATH = BASE_DIR / "PUBLIC-APPLY-6-7-REHEARSAL-DIRECT-INPUT.md"

EXPECTED_IN_PROGRESS = [
    "pg_uuidv7",
    "hll",
    "pg_jsonschema",
    "sqlite_fdw",
    "icu_ext",
    "pg_hashids",
    "pg_statsinfo",
    "pg_similarity",
    "pgsodium",
    "wrappers",
]
EXPECTED_COUNTS = {
    "in-progress": 10,
    "planned": 7,
    "ineligible-by-terms": 5,
    "out-of-scope": 9,
}
FORBIDDEN_TOKENS = ("hold" + "48", "private" + "-prep", "private" + "_prep", "/working_dir/", "TBD", "TODO", "FIXME")


class TestPublicApply6And7RehearsalDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_anchors_and_progress(self) -> None:
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["catalogRepoModified"])
        self.assertFalse(self.data["buildRepoModified"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["merged"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["signed"])
        self.assertFalse(self.data["upstreamSent"])
        self.assertFalse(self.data["newGatesOrDenominatorsAdded"])
        self.assertEqual(self.data["copyPolicy"], "reference-existing-approved-copy-only")

        anchors = self.data["verifiedSourceAnchors"]
        self.assertEqual(anchors["catalogPr32"]["mergeCommit"], "146be91bf9c7f8f3546b58daefffd40d85f5ee90")
        self.assertEqual(anchors["catalogPr33"]["head"], "030f20ae684f092b06c08577edd87559c50dc949")
        self.assertEqual(anchors["stagingPr1833"]["head"], "b6390fd38bc7aa199db23734332a9d73f8d4356c")
        self.assertEqual(anchors["stagingPr1834"]["head"], "8593ff916e49a54be60890ac801fd7d3d274c285")

        prog = self.data["progressTracking"]
        self.assertEqual(prog["internalPublicApplyRehearsalDirectInput"], "1/1")
        self.assertEqual(prog["parentTrack6NotIncludedClassification"], "0/1")
        self.assertEqual(prog["parentTrack7InProgressWebsiteReflection"], "0/1")

    def test_counts_31_and_in_progress_10_ids_exact(self) -> None:
        ca = self.data["countAlignment"]
        self.assertEqual(ca["totalNonIncludedBaseline"], 31)
        self.assertEqual(ca["inProgressWebsiteCount"], 10)
        self.assertEqual(ca["inProgressIds"], EXPECTED_IN_PROGRESS)
        self.assertEqual(ca["categories"]["in-progress"]["ids"], EXPECTED_IN_PROGRESS)

        all_ids: list[str] = []
        for cat_id, exp_count in EXPECTED_COUNTS.items():
            entry = ca["categories"][cat_id]
            self.assertEqual(entry["count"], exp_count)
            self.assertEqual(len(entry["ids"]), exp_count)
            all_ids.extend(entry["ids"])
            for item_id in entry["ids"]:
                self.assertIn(f"`{item_id}`", self.md_text)

        self.assertEqual(len(all_ids), 31)
        self.assertEqual(len(set(all_ids)), 31)

    def test_apply_sequence_checks_display_and_rollback(self) -> None:
        self.assertEqual([s["step"] for s in self.data["applySequence"]], [1, 2, 3, 4, 5, 6])
        self.assertGreaterEqual(len(self.data["targetFilesInCatalogRepo"]), 7)
        cmds = " ".join(c["command"] for c in self.data["preApplyChecks"])
        self.assertIn("build_site.py --check", cmds)
        self.assertIn("render_in_progress_candidate.py --check", cmds)
        self.assertGreaterEqual(len(self.data["postApplyDisplayChecks"]), 5)
        self.assertTrue(any("anonymous" in d["scope"].lower() for d in self.data["postApplyDisplayChecks"]))
        self.assertGreaterEqual(len(self.data["rollbackProcedure"]), 5)
        self.assertTrue(any("git revert" in r for r in self.data["rollbackProcedure"]))

    def test_public_safety_and_no_mojibake(self) -> None:
        for label, text in (("json", self.json_text), ("md", self.md_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main()
