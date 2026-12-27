#!/usr/bin/env python3
"""Unit tests for inventory-296-live-consistency-audit-v1."""

from __future__ import annotations

import json
import unittest

from verify_inventory_296_live_audit import PACK_DIR, verify_audit


class TestInventory296LiveAudit(unittest.TestCase):
    def setUp(self) -> None:
        self.report = json.loads((PACK_DIR / "live-audit-report.json").read_text(encoding="utf-8"))

    def test_verify_audit_passes_cleanly(self) -> None:
        result = verify_audit(PACK_DIR)
        self.assertTrue(result["ok"], msg=f"Verification failed: {result['errors']}")
        self.assertEqual(result["extensionsMatched"], 63)
        self.assertEqual(result["slotsMatched"], 296)
        self.assertEqual(result["notIncludedVerified"], 29)
        self.assertEqual(result["discrepancyCount"], 0)

    def test_remaining_public_docs_zero_patchable(self) -> None:
        rem = self.report["remainingPublicDocsCheck"]
        self.assertEqual(rem["appliedOnCandidatePrs"], 54)
        self.assertEqual(rem["candidatePatchedInPr1576"], 4)
        self.assertEqual(rem["remainingBlockedDocsCount"], 10)
        self.assertEqual(rem["patchableWithoutDateGaIdOrOfficialShaCount"], 0)

    def test_slot_counts_and_per_pg_totals(self) -> None:
        b = self.report["measuredRepos"]["buildCleanCandidate"]
        c = self.report["measuredRepos"]["catalogCleanCandidate"]
        expected_pg = {"15": 59, "16": 61, "17": 61, "18": 62, "19": 53}
        self.assertEqual(b["perPgSlotCounts"], expected_pg)
        self.assertEqual(c["perPgSlotCounts"], expected_pg)
        self.assertEqual(sum(expected_pg.values()), 296)

    def test_full_and_partial_coverage_sum_to_296(self) -> None:
        full_cnt = self.report["fullCoverageExtensionCount"]
        partial = self.report["partialCoverageExtensions"]
        self.assertEqual(full_cnt, 52)
        self.assertEqual(len(partial), 11)
        self.assertEqual(full_cnt * 5 + sum(len(x["buildMajors"]) for x in partial), 296)

    def test_set_disjointness_and_subset_invariants(self) -> None:
        inc = set(self.report["includedExtensionNames"])
        ni = set(self.report["notIncludedIds"])
        ow = set(self.report["officialWatchIds"])
        self.assertEqual(len(inc), 63)
        self.assertEqual(len(ni), 29)
        self.assertEqual(len(ow), 5)
        self.assertEqual(inc & ni, set())
        self.assertEqual(ni & ow, set())
        self.assertTrue(ow.issubset(inc))

    def test_governance_and_numerator_delta(self) -> None:
        self.assertEqual(self.report["ownerAuthor"], "Muse")
        nd = self.report["numeratorDelta"]
        self.assertEqual(nd["before"], "0/1")
        self.assertEqual(nd["after"], "1/1")
        self.assertEqual(nd["delta"], 1)
        for k, v in self.report["governance"].items():
            self.assertFalse(v, msg=f"governance.{k} must be False")


if __name__ == "__main__":
    unittest.main()
