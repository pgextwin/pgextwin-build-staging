#!/usr/bin/env python3
"""Offline mechanical verification for the blocked-54 condition-based ready-promotion direct-input pack."""

import json
import unittest
from collections import Counter
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "blocked-54-condition-ready-direct-input-manifest.json"
PLAN_PATH = PACK_DIR / "BLOCKED-54-CONDITION-READY-PLAN.md"


class TestBlocked54ConditionReadyPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.plan = PLAN_PATH.read_text(encoding="utf-8")
        cls.docs = cls.manifest["documents"]

    def test_01_all_54_docs_zero_duplicates_and_exact_group_breakdown(self):
        self.assertEqual(len(self.docs), 54)
        self.assertEqual(sum(1 for d in self.docs if d["lang"] == "en"), 27)
        self.assertEqual(sum(1 for d in self.docs if d["lang"] == "ja"), 27)
        self.assertEqual([d["applyOrder"] for d in self.docs], list(range(1, 55)))

        doc_ids = [d["docId"] for d in self.docs]
        self.assertEqual(len(doc_ids), len(set(doc_ids)))
        slot_ids = [sl["slotId"] for d in self.docs for sl in d["writeSlots"]]
        self.assertEqual(len(slot_ids), 68)
        self.assertEqual(len(slot_ids), len(set(slot_ids)))

        buckets = Counter(d["groupBucket"] for d in self.docs)
        self.assertEqual(
            dict(buckets),
            {
                "cli_1_0_release": 28,
                "dates_and_policy": 4,
                "contact_emails_and_ga": 4,
                "github_features": 2,
                "multi_group": 16,
            },
        )
        self.assertEqual(sum(buckets.values()), 54)

    def test_02_zero_missing_required_fields_and_multi_group_guard(self):
        required = [
            "applyOrder",
            "docId",
            "lang",
            "counterpartDocId",
            "groupBucket",
            "isMultiGroup",
            "requireAllGroupsSatisfied",
            "blockingConditionGroups",
            "blockingTokens",
            "writeSlots",
            "conditionVerificationByGroup",
            "insertionSpecs",
            "readyDeterminationProcedure",
            "postApplyVerification",
            "abortConditions",
            "rollbackSteps",
            "currentStatus",
            "readyActual",
            "appliedActual",
        ]
        doc_id_set = {d["docId"] for d in self.docs}
        missing = 0
        for d in self.docs:
            for f in required:
                if f not in d:
                    missing += 1
            self.assertIn(d["counterpartDocId"], doc_id_set)
            self.assertTrue(d["requireAllGroupsSatisfied"])
            if d["groupBucket"] == "multi_group":
                self.assertTrue(d["isMultiGroup"])
                self.assertTrue(len(d["blockingConditionGroups"]) >= 2)
            else:
                self.assertFalse(d["isMultiGroup"])
                self.assertEqual(len(d["blockingConditionGroups"]), 1)
            self.assertEqual(len(d["insertionSpecs"]), len(d["blockingTokens"]))
            self.assertEqual(len(d["rollbackSteps"]), len(d["writeSlots"]))
            self.assertTrue(len(d["abortConditions"]) >= 3)
            self.assertIn(f"`{d['docId']}`", self.plan)
        self.assertEqual(missing, 0)
        self.assertEqual(self.manifest["summaryCounts"]["missingRequiredFieldCount"], 0)

    def test_03_all_24_values_remain_null_and_ready_14_clean_0_preserved(self):
        vals = self.manifest["undeterminedTokenValuesAllNull"]
        self.assertEqual(len(vals), 24)
        for tok, v in vals.items():
            self.assertIsNone(v, f"Token {tok} must remain null")

        for d in self.docs:
            self.assertFalse(d["readyActual"])
            self.assertFalse(d["appliedActual"])
            self.assertEqual(d["currentStatus"], "BLOCKED_NOT_READY_NOT_APPLIED")
            for spec in d["insertionSpecs"]:
                self.assertIsNone(spec["currentValue"])

        ni = self.manifest["numeratorImpact"]
        self.assertEqual(ni["before"], "0/54")
        self.assertEqual(ni["after"], "54/54")
        self.assertEqual(ni["readyDocumentsActualUnchanged"], "14/68")
        self.assertEqual(ni["blockedDocumentsActualUnchanged"], "54/68")
        self.assertEqual(ni["cleanAppliedActualUnchanged"], "0/68")

    def test_04_governance_guardrails(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertTrue(gov["all24TokenValuesRemainNull"])
        self.assertTrue(gov["readyDocsRemain14Of68"])
        self.assertTrue(gov["blockedDocsRemain54Of68"])
        self.assertEqual(gov["cleanRepoAppliedActualCount"], 0)
        for flag in (
            "formalCatalogInclusion",
            "publication",
            "signing",
            "merging",
            "workflowDispatched",
            "repositoryMutations",
            "upstreamSendPerformed",
            "externalRegistrationOrSubmission",
        ):
            self.assertFalse(gov[flag])


if __name__ == "__main__":
    unittest.main(verbosity=2)
