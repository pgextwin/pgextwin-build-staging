#!/usr/bin/env python3
"""Offline mechanical tests for the 12 owner-decidable placeholders live fact-check re-audit."""

import json
import unittest
from collections import Counter
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "owner-12-live-factcheck-reaudit.json"


class TestOwner12FactcheckReaudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_01_all_12_tokens_audited_zero_duplicates_zero_missing(self):
        rows = self.data["reAuditResults"]
        self.assertEqual(len(rows), 12)
        toks = [r["token"] for r in rows]
        self.assertEqual(len(toks), len(set(toks)))
        self.assertEqual(
            dict(Counter(r["conditionGroup"] for r in rows)),
            {"dates_and_policy": 5, "contact_emails_and_ga": 5, "github_features": 2},
        )
        for r in rows:
            self.assertFalse(r["determinableWithoutOwner"])
            self.assertIsNone(r["currentValue"])
            self.assertTrue(r["liveFactCheckBasis"].strip())
            self.assertTrue(r["resolutionCondition"].strip())

    def test_02_six_live_repos_recorded_and_ready_stays_14_of_68(self):
        self.assertEqual(len(self.data["liveReadOnlyRepoSnapshots"]), 6)
        nr = self.data["numeratorResult"]
        self.assertEqual(nr["readyBefore"], "14/68")
        self.assertEqual(nr["readyAfter"], "14/68")
        self.assertEqual(nr["readyDelta"], 0)
        self.assertEqual(nr["blockedUnchanged"], "54/68")
        self.assertEqual(nr["cleanAppliedActualUnchanged"], "0/68")
        self.assertEqual(nr["determinableWithoutOwnerCount"], 0)
        self.assertEqual(nr["remainingOwnerDecidableNullCount"], 12)

    def test_03_governance_guardrails(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertTrue(gov["readOnlyAuditOnly"])
        self.assertTrue(gov["all12RemainNull"])
        self.assertTrue(gov["readyCountHonestNoInflation"])
        for k in ("formalCatalogInclusion", "publication", "signing", "merging", "workflowDispatched", "upstreamSendPerformed"):
            self.assertFalse(gov[k])


if __name__ == "__main__":
    unittest.main(verbosity=2)
