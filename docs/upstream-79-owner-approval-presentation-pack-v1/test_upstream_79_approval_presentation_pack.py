#!/usr/bin/env python3
"""Offline mechanical verification for the 79-item upstream-contact approval presentation pack."""

import json
import re
import unittest
from collections import Counter
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "upstream-79-approval-presentation-manifest.json"
SHEET_PATH = PACK_DIR / "UPSTREAM-79-OWNER-APPROVAL-SHEET.md"
README_PATH = PACK_DIR / "README.md"

REQUIRED_ITEM_FIELDS = [
    "presentationIndex",
    "id",
    "type",
    "upstreamProject",
    "destinationType",
    "publicDestinationUrl",
    "presentationStatus",
    "sendEligibility",
    "sendConditions",
    "postSeoBatch",
    "watchCorrespondence",
    "publicReferenceInPr610",
    "receiptPr",
    "draftPr",
    "dispositionPr",
    "sourcePrRefs",
    "pr1092RepoOverlapWarning",
    "pr1092OverlapRefs",
    "ownerDecision",
    "approved",
    "sent",
]

REQUIRED_WATCH_FIELDS = [
    "watchIndex",
    "repository",
    "destinationType",
    "publicThreadUrl",
    "canonicalWatchPoolIds",
    "bindingPolicy",
    "pr1092UnverifiedPackLabel",
    "pr1092SourcePr",
    "sendPolicy",
    "note",
]

EXPECTED_PUBLIC_WATCH_URLS = {
    "https://github.com/EnterpriseDB/sslutils/issues/25",
    "https://github.com/adunstan/file_text_array_fdw/issues/6",
    "https://github.com/pgroonga/pgroonga/issues/1078",
    "https://github.com/theory/pg-semver/pull/82",
}


class TestUpstream79ApprovalPresentationPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.sheet = SHEET_PATH.read_text(encoding="utf-8")
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.items = cls.manifest["items"]

    def test_01_total_79_equals_25_plus_54(self):
        self.assertEqual(len(self.items), 79)
        counts = Counter(x["type"] for x in self.items)
        self.assertEqual(counts["contribution_or_report"], 25)
        self.assertEqual(counts["permission_request"], 54)
        self.assertEqual(counts["contribution_or_report"] + counts["permission_request"], 79)

        sc = self.manifest["summaryCounts"]
        self.assertEqual(sc["totalItems"], 79)
        self.assertEqual(sc["contributionOrReportCount"], 25)
        self.assertEqual(sc["permissionRequestCount"], 54)

        expected_ids = (
            [f"CONTRIBUTION-{i:02d}" for i in range(1, 26)]
            + [f"PERMISSION-{i:02d}" for i in range(1, 55)]
        )
        self.assertEqual([x["id"] for x in self.items], expected_ids)

    def test_02_zero_duplicates(self):
        ids = [x["id"] for x in self.items]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate canonical IDs detected")

        indices = [x["presentationIndex"] for x in self.items]
        self.assertEqual(indices, list(range(1, 80)), "Presentation indices must be 1..79 without duplicates")

        contrib_urls = [
            x["publicDestinationUrl"]
            for x in self.items
            if x["type"] == "contribution_or_report" and x["publicDestinationUrl"]
        ]
        self.assertEqual(len(contrib_urls), 24)
        self.assertEqual(len(contrib_urls), len(set(contrib_urls)), "Duplicate contribution destination URLs detected")

        watch_urls = [w["publicThreadUrl"] for w in self.manifest["alreadyPostedPublicWatchItems"]]
        self.assertEqual(len(watch_urls), 4)
        self.assertEqual(len(watch_urls), len(set(watch_urls)), "Duplicate watch URLs detected")
        self.assertEqual(set(contrib_urls) & set(watch_urls), set(), "Cross-list URL overlap detected")

        sc = self.manifest["summaryCounts"]
        self.assertEqual(sc["duplicateIdCount"], 0)
        self.assertEqual(sc["duplicatePresentationIndexCount"], 0)
        self.assertEqual(sc["duplicateContributionUrlCount"], 0)
        self.assertEqual(sc["duplicateWatchUrlCount"], 0)
        self.assertEqual(sc["crossListUrlOverlapInCanonical610"], 0)

    def test_03_zero_missing_required_fields(self):
        missing = 0
        for item in self.items:
            for field in REQUIRED_ITEM_FIELDS:
                if field not in item:
                    missing += 1
            self.assertTrue(isinstance(item["id"], str) and item["id"].strip())
            self.assertTrue(isinstance(item["upstreamProject"], str) and item["upstreamProject"].strip())
            self.assertTrue(isinstance(item["destinationType"], str) and item["destinationType"].strip())
            self.assertTrue(isinstance(item["presentationStatus"], str) and item["presentationStatus"].strip())
            self.assertTrue(isinstance(item["sendEligibility"], str) and item["sendEligibility"].strip())
            self.assertTrue(isinstance(item["sendConditions"], list) and len(item["sendConditions"]) >= 1)
            self.assertTrue(isinstance(item["sourcePrRefs"], list) and len(item["sourcePrRefs"]) >= 2)
            if item["presentationStatus"] == "ready":
                self.assertTrue(isinstance(item["publicDestinationUrl"], str) and item["publicDestinationUrl"].startswith("https://"))
                self.assertIsNotNone(item["postSeoBatch"])

        for w in self.manifest["alreadyPostedPublicWatchItems"]:
            for field in REQUIRED_WATCH_FIELDS:
                if field not in w:
                    missing += 1
                elif w[field] in (None, "", []):
                    missing += 1

        self.assertEqual(missing, 0)
        self.assertEqual(self.manifest["summaryCounts"]["missingRequiredFieldCount"], 0)

    def test_04_status_and_destination_type_totals(self):
        by_status = Counter(x["presentationStatus"] for x in self.items)
        self.assertEqual(dict(by_status), {"ready": 24, "defer": 1, "watch": 6, "hold": 48})
        self.assertEqual(sum(by_status.values()), 79)

        by_dest = Counter(x["destinationType"] for x in self.items)
        self.assertEqual(
            dict(by_dest),
            {
                "GitHub Issues": 21,
                "GitHub Discussions": 2,
                "GitLab Work Items (Public Issue Tracker)": 1,
                "NONE_ARCHIVED_READ_ONLY": 1,
                "existing_thread_only": 6,
                "private_route_unverified": 48,
            },
        )
        self.assertEqual(sum(by_dest.values()), 79)

    def test_05_four_already_posted_watch_items_correspondence(self):
        watch_items = self.manifest["alreadyPostedPublicWatchItems"]
        self.assertEqual(len(watch_items), 4)
        self.assertEqual({w["publicThreadUrl"] for w in watch_items}, EXPECTED_PUBLIC_WATCH_URLS)

        public_pool = [x["id"] for x in self.items if x["watchCorrespondence"] == "PUBLIC_WATCH_POOL_4_OF_6"]
        non_public_pool = [x["id"] for x in self.items if x["watchCorrespondence"] == "NON_PUBLIC_WATCH_2_OF_6"]
        self.assertEqual(public_pool, ["PERMISSION-05", "PERMISSION-34", "PERMISSION-43", "PERMISSION-45"])
        self.assertEqual(non_public_pool, ["PERMISSION-20", "PERMISSION-24"])

        for x in self.items:
            if x["id"] in set(public_pool + non_public_pool):
                self.assertEqual(x["presentationStatus"], "watch")
                self.assertEqual(x["sendEligibility"], "WATCH_ONLY_NO_NEW_CONTACT")
                self.assertEqual(x["destinationType"], "existing_thread_only")

    def test_06_governance_public_safe_and_markdown_sync(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertTrue(gov["publicSafeFieldsOnly"])
        self.assertFalse(gov["actualUpstreamSendPerformed"])
        self.assertEqual(gov["ownerApprovedCount"], 0)
        self.assertEqual(gov["actualSentCount"], 0)
        self.assertFalse(gov["privateMasterTranscribed"])
        self.assertFalse(gov["personalEmailAddressesIncluded"])

        for x in self.items:
            self.assertEqual(x["ownerDecision"], "PENDING")
            self.assertFalse(x["approved"])
            self.assertFalse(x["sent"])

        # Ensure zero email addresses leaked into any pack file
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        for text in (MANIFEST_PATH.read_text(encoding="utf-8"), self.sheet, self.readme):
            self.assertIsNone(email_re.search(text), "Unexpected email-like string found in public-safe pack")

        # Ensure markdown sheet lists all 79 canonical IDs and all 4 public watch URLs
        for x in self.items:
            self.assertIn(f"`{x['id']}`", self.sheet)
        for url in EXPECTED_PUBLIC_WATCH_URLS:
            self.assertIn(url, self.sheet)


if __name__ == "__main__":
    unittest.main(verbosity=2)
