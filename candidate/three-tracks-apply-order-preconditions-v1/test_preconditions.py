#!/usr/bin/env python3
"""Offline unit tests for 3-track apply-order preconditions table (#2104-#2122)."""
import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE_PATH = HERE / "preconditions-table.json"


class ThreeTracksPreconditionsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(TABLE_PATH.read_text(encoding="utf-8"))

    def test_boundary_flags_and_no_new_gates(self):
        d = self.doc
        self.assertTrue(d["candidateOnly"])
        self.assertFalse(d["ownerSelectionConfirmed"])
        self.assertFalse(d["formalInclusion"])
        self.assertFalse(d["formalPublication"])
        self.assertFalse(d["addsNewDenominatorsOrGates"])

    def test_pr_range_partition_and_40char_shas(self):
        d = self.doc
        self.assertEqual(d["scannedRange"]["fromPr"], 2104)
        self.assertEqual(d["scannedRange"]["toPr"], 2122)
        self.assertEqual(d["scannedRange"]["totalScanned"], 19)
        self.assertEqual(d["scannedRange"]["openDraftCount"], 18)
        self.assertEqual([x["pr"] for x in d["excludedClosedPrs"]], [2115])

        open_nums = [x["pr"] for x in d["openCandidatePrs"]]
        expected_open = [n for n in range(2104, 2123) if n != 2115]
        self.assertEqual(open_nums, expected_open)
        for item in d["openCandidatePrs"]:
            self.assertEqual(item["state"], "open")
            self.assertTrue(item["draft"])
            self.assertRegex(item["head"], r"^[0-9a-f]{40}$")

    def test_zero_staging_overlap_and_target_repo_points_recorded(self):
        d = self.doc
        self.assertEqual(d["stagingPathOverlap"]["pairCountChecked"], 153)
        self.assertEqual(d["stagingPathOverlap"]["conflictCount"], 0)
        self.assertEqual(d["stagingPathOverlap"]["conflicts"], [])

        ids = {x["id"] for x in d["targetRepoConflictPoints"]}
        self.assertEqual(
            ids,
            {
                "build_extension_directories_disjoint",
                "catalog_pages_deploy_yml",
                "catalog_build_site_py",
                "catalog_registry_and_fixed_counts_serialization",
                "catalog_cli_e2e_asset_count_369",
                "track3_internal_dependency_chain",
            },
        )


if __name__ == "__main__":
    unittest.main()
