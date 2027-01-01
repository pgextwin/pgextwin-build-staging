#!/usr/bin/env python3
"""Offline unit tests for PR #2124 vs PR #2123 preconditions audit record."""
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT_PATH = HERE / "audit-result.json"


class Pr2124VsPr2123AuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))

    def test_boundary_flags_and_pinned_heads(self):
        d = self.doc
        self.assertTrue(d["candidateOnly"])
        self.assertFalse(d["ownerSelectionConfirmed"])
        self.assertFalse(d["formalInclusion"])
        self.assertFalse(d["formalPublication"])
        self.assertFalse(d["addsNewDenominatorsOrGates"])
        self.assertEqual(d["auditedPrs"]["targetPlanPr"]["head"], "03d66e7eb90e2e0ad5d96473f6a0092ee443499d")
        self.assertEqual(d["auditedPrs"]["preconditionsTablePr"]["head"], "0e77f75d1f388070e4cb1d383d615ee83077e992")

    def test_verdict_and_six_of_six_satisfied(self):
        d = self.doc
        self.assertEqual(d["verdict"], "PASS")
        sc = d["summaryCounts"]
        self.assertEqual(sc["preconditionsTotal"], 6)
        self.assertEqual(sc["satisfiedCount"], 6)
        self.assertEqual(sc["gapCount"], 0)
        self.assertEqual(sc["sourceCandidateHeadChecked"], 17)
        self.assertEqual(sc["sourceCandidateHeadMatched"], 17)
        self.assertEqual(len(d["checks"]), 6)
        self.assertTrue(all(c["status"] == "satisfied" for c in d["checks"]))

    def test_live_numeric_progression(self):
        stages = self.doc["liveIsolatedExecution"]["numericStagesPassed"]
        self.assertEqual([(s["stage"], s["cliE2eTotal"], s["cliE2eCentral"]) for s in stages], [
            ("semver", 373, 347),
            ("pgsodium", 374, 348),
            ("wrappers", 378, 352),
        ])


if __name__ == "__main__":
    unittest.main()
