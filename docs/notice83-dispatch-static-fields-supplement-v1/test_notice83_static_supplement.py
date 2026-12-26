#!/usr/bin/env python3
"""Offline check for NOTICE-83 static dispatch fields supplement (v1)."""
import json
import pathlib
import unittest

BASE = pathlib.Path(__file__).resolve().parent
EXPECTED_HEAD = "3525b403ee04f0a4150b42670fbd0a0f23b75715"


class TestNotice83StaticSupplement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(l)
            for l in (BASE / "notice83-static-dispatch-fields.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        cls.summary = json.loads((BASE / "audit-and-supplement-summary.json").read_text(encoding="utf-8"))
        cls.readme = (BASE / "README.md").read_text(encoding="utf-8")

    def test_01_exact_83_unique_notice_slots_and_tiers(self):
        self.assertEqual(len(self.rows), 83)
        self.assertEqual(len({r["slot"] for r in self.rows}), 83)
        self.assertEqual(sum(1 for r in self.rows if r["routeTier"] == "notice_61"), 61)
        self.assertEqual(sum(1 for r in self.rows if r["routeTier"] == "priority_45"), 22)

    def test_02_non_empty_static_fields_and_extra_flags(self):
        for r in self.rows:
            self.assertEqual(r["expected_commit"], EXPECTED_HEAD)
            self.assertTrue(r["planned_scope"].startswith("build-final-"))
            self.assertTrue(r["source_intake_mode"].startswith("SAME_RUN_PINNED_"))
            self.assertTrue(r["sdkUrl"].startswith("https://get.enterprisedb.com/"))
        self.assertEqual(sum(1 for r in self.rows if r["needsWinflex"]), 8)
        self.assertEqual(sum(1 for r in self.rows if r["needsCurl"]), 5)
        self.assertEqual(sum(1 for r in self.rows if r["adapterExternalFetchKind"] == "h3-core-cmake-fetchcontent"), 5)
        self.assertEqual(sum(1 for r in self.rows if r["adapterExternalFetchKind"] == "meson-ninja-pypi-wheels"), 10)

    def test_03_three_cohort_audit_counts(self):
        ab = self.summary["auditedBundles"]
        self.assertEqual(ab["bridge28"]["count"], "28/28")
        self.assertEqual(ab["bridge28"]["staticInputGaps"], 0)
        self.assertEqual(ab["notice83"]["count"], "83/83")
        self.assertEqual(ab["notice83"]["staticInputGapsClosedInThisPr"], 83)
        self.assertEqual(ab["plpgsqlCheck5"]["count"], "5/5")
        self.assertEqual(ab["plpgsqlCheck5"]["staticInputGaps"], 0)

    def test_04_governance_and_readme_sync(self):
        gov = self.summary["governance"]
        self.assertEqual(gov["formalBridgeClosedCount"], 0)
        self.assertEqual(gov["formalNoticeCount"], 0)
        self.assertEqual(gov["formalPlpgsqlCheckCount"], 0)
        self.assertEqual(gov["formalBindingCount"], 0)
        for k in ("noFormalInclusion", "noPublication", "noSigning", "noMerge", "noDispatchExecuted", "existingPrsUntouched"):
            self.assertIs(gov[k], True)
        self.assertIn(EXPECTED_HEAD, self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
