#!/usr/bin/env python3
"""Offline mechanical verification for the G1 owner final-confirmation presentation pack."""

import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "g1-owner-final-confirmation-manifest.json"
BRIEF_PATH = PACK_DIR / "G1-OWNER-FINAL-CONFIRMATION-BRIEF.md"
README_PATH = PACK_DIR / "README.md"

EXPECTED_WORK_ITEM_IDS = [
    "W1_NOTICE_FORMAL_CLOSURE",
    "W2_PUBLIC_DOCS_68",
    "W3_PHASE_B_CLEAN_CUTOVER",
    "W4_NON_INCLUDED_29",
    "W5_SEO_EXTERNAL_6",
    "W6_UPSTREAM_APPROVAL_79",
    "W7_UPSTREAM_ACTUAL_SEND_79",
]

EXPECTED_PRS = list(range(1412, 1421))


class TestG1OwnerFinalConfirmationPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.brief = BRIEF_PATH.read_text(encoding="utf-8")
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.work_items = cls.manifest["remainingWorkItems"]
        cls.packs = cls.manifest["directInputPacksTable"]

    def test_01_exactly_7_remaining_work_items_no_duplicates_no_missing(self):
        self.assertEqual(len(self.work_items), 7)
        ids = [w["workItemId"] for w in self.work_items]
        self.assertEqual(ids, EXPECTED_WORK_ITEM_IDS)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([w["workItemOrder"] for w in self.work_items], list(range(1, 8)))

        required_fields = [
            "workItemOrder",
            "workItemId",
            "name",
            "currentState",
            "directInputState",
            "ownerDecisionPoints",
            "operationsAfterOwnerConfirmation",
            "operationsNotPerformed",
            "linkedPrs",
        ]
        missing = 0
        for w in self.work_items:
            for f in required_fields:
                if f not in w:
                    missing += 1
            self.assertTrue(w["name"].strip())
            self.assertTrue(w["currentState"].strip())
            self.assertTrue(w["directInputState"].strip())
            self.assertTrue(len(w["ownerDecisionPoints"]) >= 1)
            self.assertTrue(len(w["operationsAfterOwnerConfirmation"]) >= 1)
            self.assertTrue(len(w["operationsNotPerformed"]) >= 1)
        self.assertEqual(missing, 0)
        self.assertEqual(self.manifest["summaryCounts"]["duplicateWorkItemCount"], 0)
        self.assertEqual(self.manifest["summaryCounts"]["missingRequiredFieldCount"], 0)

    def test_02_all_9_direct_input_prs_1412_to_1420_exact_no_duplicates(self):
        self.assertEqual(len(self.packs), 9)
        pr_nums = [p["pr"] for p in self.packs]
        self.assertEqual(pr_nums, EXPECTED_PRS)
        self.assertEqual(len(pr_nums), len(set(pr_nums)))

        sha_re = re.compile(r"^[0-9a-f]{40}$")
        shas = []
        for p in self.packs:
            self.assertRegex(p["headSha"], sha_re)
            shas.append(p["headSha"])
            self.assertTrue(p["changedFiles"] > 0)
            self.assertTrue(p["additions"] > 0)
            self.assertEqual(p["deletions"], 0)
            self.assertIn("PASS", p["testResult"])
            self.assertTrue(p["scope"].strip())
            self.assertTrue(len(p["linkedWorkItemIds"]) >= 1)
        self.assertEqual(len(shas), len(set(shas)))
        self.assertEqual(self.manifest["summaryCounts"]["duplicatePrCount"], 0)

        # Cross-check: every PR in packs appears in its linked work item(s), and vice versa
        linked_from_items = sorted({pr for w in self.work_items for pr in w["linkedPrs"]})
        self.assertEqual(linked_from_items, EXPECTED_PRS)

    def test_03_notice_remaining_10_slots_dot_boundary_preserved(self):
        notice_item = self.work_items[0]
        self.assertEqual(notice_item["workItemId"], "W1_NOTICE_FORMAL_CLOSURE")
        self.assertIn("73/83", notice_item["currentState"])
        self.assertIn("roaringbitmap", notice_item["currentState"])
        self.assertIn("set_user", notice_item["currentState"])
        self.assertIn("dot", notice_item["currentState"])
        self.assertEqual(notice_item["linkedPrs"], [])
        self.assertFalse(self.manifest["governance"]["touchedDotNoticeRemaining10Slots"])

    def test_04_governance_and_numerator_guardrails(self):
        ni = self.manifest["numeratorImpact"]
        self.assertEqual(ni["before"], "0/1")
        self.assertEqual(ni["after"], "1/1")
        self.assertEqual(ni["delta"], 1)
        self.assertEqual(ni["g1OwnerConfirmedCount"], 0)

        gov = self.manifest["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertEqual(gov["g1OwnerConfirmedCount"], 0)
        for flag in (
            "formalCatalogInclusion",
            "publication",
            "signing",
            "merging",
            "workflowDispatched",
            "repositoryMutations",
            "upstreamSendPerformed",
            "externalRegistrationOrSubmission",
            "rebuiltExistingPrs1412To1420",
            "touchedDotNoticeRemaining10Slots",
        ):
            self.assertFalse(gov[flag], f"Governance flag {flag} must remain False")

    def test_05_owner_brief_markdown_sync_and_no_email_leak(self):
        for w in self.work_items:
            self.assertIn(w["name"], self.brief)
            self.assertIn(w["workItemId"], self.brief)
        for p in self.packs:
            self.assertIn(f"#{p['pr']}", self.brief)
            self.assertIn(p["headSha"], self.brief)
            self.assertIn(p["testResult"], self.brief)

        # Ensure owner-facing prose section exists
        self.assertIn("オーナー向け提示文案", self.brief)

        # Ensure no personal email addresses leaked
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        for text in (MANIFEST_PATH.read_text(encoding="utf-8"), self.brief, self.readme):
            self.assertIsNone(email_re.search(text))


if __name__ == "__main__":
    unittest.main(verbosity=2)
