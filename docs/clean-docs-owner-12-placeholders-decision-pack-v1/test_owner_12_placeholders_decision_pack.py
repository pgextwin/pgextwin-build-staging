#!/usr/bin/env python3
"""Offline mechanical verification for the 12 owner-decidable placeholders decision presentation pack."""

import json
import re
import unittest
from collections import Counter
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "owner-12-placeholders-decision-manifest.json"
SHEET_PATH = PACK_DIR / "OWNER-12-PLACEHOLDERS-DECISION-SHEET.md"
README_PATH = PACK_DIR / "README.md"

EXPECTED_TOKENS_BY_GROUP = {
    "dates_and_policy": {
        "{{RELEASE_DATE}}",
        "{{EFFECTIVE_DATE}}",
        "{{REVIEW_DATE}}",
        "{{DEPRECATION_NOTICE_WINDOW}}",
        "{{SECURITY_RESPONSE_SLA}}",
    },
    "contact_emails_and_ga": {
        "{{SECURITY_CONTACT_EMAIL}}",
        "{{CONDUCT_CONTACT_EMAIL}}",
        "{{PRIVACY_CONTACT_EMAIL}}",
        "{{ACCESSIBILITY_CONTACT_EMAIL}}",
        "{{GA_ID}}",
    },
    "github_features": {
        "{{DISCUSSIONS_URL}}",
        "{{SECURITY_ADVISORY_URL}}",
    },
}

EXPECTED_DOC_COUNTS = {
    "{{RELEASE_DATE}}": 4,
    "{{EFFECTIVE_DATE}}": 4,
    "{{REVIEW_DATE}}": 2,
    "{{DEPRECATION_NOTICE_WINDOW}}": 2,
    "{{SECURITY_RESPONSE_SLA}}": 2,
    "{{SECURITY_CONTACT_EMAIL}}": 2,
    "{{CONDUCT_CONTACT_EMAIL}}": 2,
    "{{PRIVACY_CONTACT_EMAIL}}": 2,
    "{{ACCESSIBILITY_CONTACT_EMAIL}}": 2,
    "{{GA_ID}}": 2,
    "{{DISCUSSIONS_URL}}": 4,
    "{{SECURITY_ADVISORY_URL}}": 2,
}


class TestOwner12PlaceholdersDecisionPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.sheet = SHEET_PATH.read_text(encoding="utf-8")
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.placeholders = cls.manifest["placeholders"]

    def test_01_exactly_12_tokens_across_3_groups_and_zero_duplicates(self):
        self.assertEqual(len(self.placeholders), 12)
        tokens = [p["token"] for p in self.placeholders]
        self.assertEqual(len(tokens), len(set(tokens)))
        self.assertEqual([p["decisionIndex"] for p in self.placeholders], list(range(1, 13)))

        by_group = Counter(p["conditionGroup"] for p in self.placeholders)
        self.assertEqual(dict(by_group), {"dates_and_policy": 5, "contact_emails_and_ga": 5, "github_features": 2})

        for g, expected_set in EXPECTED_TOKENS_BY_GROUP.items():
            actual_set = {p["token"] for p in self.placeholders if p["conditionGroup"] == g}
            self.assertEqual(actual_set, expected_set)

        self.assertEqual(self.manifest["summaryCounts"]["totalDecisionTokens"], 12)
        self.assertEqual(self.manifest["summaryCounts"]["duplicateTokenCount"], 0)

    def test_02_zero_missing_required_fields_and_doc_counts_consistent(self):
        required = [
            "decisionIndex",
            "token",
            "conditionGroup",
            "currentValue",
            "affectedDocCount",
            "affectedEnDocCount",
            "affectedJaDocCount",
            "affectedEnDocIds",
            "affectedJaDocIds",
            "reasonCurrentlyNull",
            "ownerOptions",
            "museRecommendation",
            "museRationale",
            "readyAfterResolution",
            "ownerDecision",
            "valueFinalized",
        ]
        missing = 0
        unique_docs = set()
        for p in self.placeholders:
            for f in required:
                if f not in p:
                    missing += 1
            self.assertIsNone(p["currentValue"])
            self.assertFalse(p["valueFinalized"])
            self.assertEqual(p["ownerDecision"], "PENDING")
            self.assertEqual(p["affectedDocCount"], EXPECTED_DOC_COUNTS[p["token"]])
            self.assertEqual(p["affectedEnDocCount"], len(p["affectedEnDocIds"]))
            self.assertEqual(p["affectedJaDocCount"], len(p["affectedJaDocIds"]))
            self.assertEqual(p["affectedEnDocCount"], p["affectedJaDocCount"])
            self.assertEqual(p["affectedEnDocCount"] + p["affectedJaDocCount"], p["affectedDocCount"])
            self.assertTrue(len(p["ownerOptions"]) >= 2)
            self.assertTrue(p["reasonCurrentlyNull"].strip())
            self.assertTrue(p["museRecommendation"].strip())
            self.assertTrue(p["museRationale"].strip())
            unique_docs.update(p["affectedEnDocIds"])
            unique_docs.update(p["affectedJaDocIds"])

        self.assertEqual(missing, 0)
        self.assertEqual(len(unique_docs), 22)
        sc = self.manifest["summaryCounts"]
        self.assertEqual(sc["uniqueAffectedDocCount"], 22)
        self.assertEqual(sc["uniqueAffectedEnDocCount"], 11)
        self.assertEqual(sc["uniqueAffectedJaDocCount"], 11)
        self.assertEqual(sc["projectedReadyIfAll12ResolvedCount"], 14)
        self.assertEqual(sc["remainingBlockedAmongAffected22Count"], 8)
        self.assertEqual(sc["missingRequiredFieldCount"], 0)

    def test_03_no_fabricated_emails_or_ga_id_and_governance_intact(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertTrue(gov["all12ValuesRemainNull"])
        self.assertTrue(gov["blockedDocsRemain54Of68"])
        self.assertTrue(gov["noFabricatedEmailsOrGaId"])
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

        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        ga_re = re.compile(r"\bG-(?!XXXXXXXXXX\b)[A-Z0-9]{10}\b")
        for path in (MANIFEST_PATH, SHEET_PATH, README_PATH):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(email_re.search(text), f"Fabricated email found in {path.name}")
            self.assertIsNone(ga_re.search(text), f"Fabricated GA_ID found in {path.name}")

    def test_04_markdown_sheet_contains_all_12_tokens_and_owner_waiting_markers(self):
        for p in self.placeholders:
            self.assertIn(p["token"], self.sheet)
        self.assertIn("オーナー指定待ち", self.sheet)


if __name__ == "__main__":
    unittest.main(verbosity=2)
