#!/usr/bin/env python3
"""Offline mechanical tests for contact_emails_and_ga-only 4-doc direct execution input pack."""

import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "execution-input.json"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class TestContactEmailsAndGaOnly4ExecutionInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_4_docs_6_slots_no_duplicates_or_missing(self):
        rows = self.data["rows"]
        self.assertEqual(len(rows), 4)
        doc_ids = [r["docId"] for r in rows]
        self.assertEqual(
            doc_ids,
            ["code-of-conduct-en", "code-of-conduct-ja", "accessibility-en", "accessibility-ja"],
        )
        self.assertEqual(len(set(doc_ids)), 4)

        by_id = {r["docId"]: r for r in rows}
        self.assertEqual(sum(1 for r in rows if r["lang"] == "en"), 2)
        self.assertEqual(sum(1 for r in rows if r["lang"] == "ja"), 2)
        for r in rows:
            cp = by_id[r["counterpart"]]
            self.assertEqual(cp["counterpart"], r["docId"])
            self.assertNotEqual(cp["lang"], r["lang"])

        slots = [s for r in rows for s in r["writeSlots"]]
        self.assertEqual(len(slots), 6)
        self.assertEqual(len({s["slotId"] for s in slots}), 6)
        self.assertEqual(sum(1 for s in slots if s["destinationRepo"] == "pgextwin/build-clean-candidate"), 2)
        self.assertEqual(sum(1 for s in slots if s["destinationRepo"] == "pgextwin/catalog-clean-candidate"), 4)

        excluded = set(self.data["scope"]["excludeOtherContactEmailsAndGaMultiGroupDocs"])
        self.assertEqual(excluded, {"security-en", "security-ja", "privacy-en", "privacy-ja"})
        self.assertTrue(excluded.isdisjoint(set(doc_ids)))

    def test_2_all_values_null_and_actual_numerators_unchanged(self):
        self.assertEqual(self.data["directInput"]["before"], "0/4")
        self.assertEqual(self.data["directInput"]["after"], "4/4")
        actual = self.data["actual"]
        self.assertEqual(actual["ready"], "14/68")
        self.assertEqual(actual["blocked"], "54/68")
        self.assertEqual(actual["cleanApplied"], "0/68")
        self.assertEqual(actual["selectedReady"], "0/4")
        self.assertEqual(actual["selectedApplied"], "0/4")

        values_input = self.data["valuesInput"]
        self.assertEqual(
            set(values_input.keys()),
            {"{{CONDUCT_CONTACT_EMAIL}}", "{{ACCESSIBILITY_CONTACT_EMAIL}}"},
        )
        for token, val in values_input.items():
            self.assertIsNone(val, f"{token} must remain null")
        for od in self.data["ownerDecisions"]:
            self.assertIsNone(od["currentValue"])
            self.assertIsNone(od["selectedOption"])
        for r in self.data["rows"]:
            self.assertFalse(r["readyActual"])
            self.assertFalse(r["appliedActual"])

    def test_3_baseline_pr_refs_and_template_hashes(self):
        refs = self.data["sourceRefs"]
        self.assertEqual(refs["blockedConditionPR"], 1428)
        self.assertEqual(refs["g1PR"], 1431)
        self.assertEqual(refs["ownerDecisionPR"], 1422)
        self.assertEqual(refs["templateAndResolverPR"], 1416)
        for k in (
            "blockedConditionHead",
            "g1Head",
            "siblingGithubFeaturesHead",
            "siblingDatesAndPolicyHead",
            "ownerDecisionHead",
            "templateAndResolverHead",
        ):
            self.assertRegex(refs[k], HEX40)

        for r in self.data["rows"]:
            for s in r["writeSlots"]:
                tpl = s["template"]
                self.assertRegex(tpl["sha256"], HEX64)
                self.assertRegex(tpl["pre1414SourceSha256"], HEX64)
                self.assertGreater(tpl["bytes"], 0)
                self.assertGreater(tpl["lines"], 0)
                self.assertEqual(tpl["remainingTokens"], r["requiredTokens"])

    def test_4_live_preimages_and_rollback_verified(self):
        for r in self.data["rows"]:
            for s in r["writeSlots"]:
                self.assertEqual(s["applyAction"], "create")
                pre = s["preimage"]
                self.assertEqual(pre["expected"], "absent")
                self.assertTrue(pre["liveVerifiedAbsent"])
                self.assertRegex(pre["verifiedMainHead"], HEX40)
                self.assertIsNone(pre["sha256"])
                self.assertIsNone(s["postimage"]["sha256"])
                self.assertTrue(s["rollbackCommand"].startswith("git rm "))

    def test_5_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        for flag in (
            "actualApply",
            "ownerApproval",
            "formalInclusion",
            "publication",
            "signing",
            "merge",
            "dispatch",
            "upstreamSend",
            "repoMutation",
            "externalRegistration",
            "billing",
        ):
            self.assertFalse(gov[flag], f"governance.{flag} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
