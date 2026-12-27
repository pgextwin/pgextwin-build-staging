#!/usr/bin/env python3
"""Offline mechanical verification for the 79-item upstream actual-send execution direct-input pack."""

import json
import re
import unittest
from collections import Counter
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "upstream-79-actual-send-execution-manifest.json"
PLAN_PATH = PACK_DIR / "UPSTREAM-79-ACTUAL-SEND-EXECUTION-PLAN.md"
README_PATH = PACK_DIR / "README.md"

REQUIRED_ITEM_FIELDS = [
    "executionIndex",
    "id",
    "type",
    "presentationStatusFromPr1418",
    "executionClassification",
    "sendChannelType",
    "sendOrder",
    "watchCorrespondence",
    "pr1092OverlapCheckRequired",
    "preSendChecks",
    "sendReceiptRecordFields",
    "replyMonitoring",
    "exclusionAndReevaluation",
    "sourcePackRef",
    "approved",
    "sent",
]

REQUIRED_RECEIPT_FIELDS = [
    "sentAtUtc",
    "sentAtJst",
    "postedThreadUrlOrId",
    "replyWatchStartedAtUtc",
    "ownerApprovalReceiptId",
    "sendResultStatus",
]


class TestUpstream79ActualSendExecutionPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.plan = PLAN_PATH.read_text(encoding="utf-8")
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.items = cls.manifest["items"]

    def test_01_total_79_and_non_inflated_breakdown(self):
        self.assertEqual(len(self.items), 79)
        by_type = Counter(x["type"] for x in self.items)
        self.assertEqual(by_type["contribution_or_report"], 25)
        self.assertEqual(by_type["permission_request"], 54)

        by_class = Counter(x["executionClassification"] for x in self.items)
        self.assertEqual(
            dict(by_class),
            {
                "SENDABLE_AFTER_GATES": 24,
                "EXCLUDED_DEFER": 1,
                "EXCLUDED_WATCH": 6,
                "EXCLUDED_HOLD": 48,
            },
        )
        self.assertEqual(sum(by_class.values()), 79)

        sc = self.manifest["summaryCounts"]
        self.assertEqual(sc["totalItems"], 79)
        self.assertEqual(sc["contributionOrReportCount"], 25)
        self.assertEqual(sc["permissionRequestCount"], 54)
        self.assertEqual(sc["sendableAfterGatesCount"], 24)
        self.assertEqual(sc["excludedDeferCount"], 1)
        self.assertEqual(sc["excludedWatchCount"], 6)
        self.assertEqual(sc["excludedHoldCount"], 48)

    def test_02_zero_duplicates(self):
        ids = [x["id"] for x in self.items]
        self.assertEqual(len(ids), len(set(ids)))
        expected_ids = (
            [f"CONTRIBUTION-{i:02d}" for i in range(1, 26)]
            + [f"PERMISSION-{i:02d}" for i in range(1, 55)]
        )
        self.assertEqual(ids, expected_ids)

        indices = [x["executionIndex"] for x in self.items]
        self.assertEqual(indices, list(range(1, 80)))

        send_seqs = [
            x["sendOrder"]["sendSequence"]
            for x in self.items
            if x["sendOrder"]["sendSequence"] is not None
        ]
        self.assertEqual(sorted(send_seqs), list(range(1, 25)))
        self.assertEqual(len(send_seqs), len(set(send_seqs)))

        batch_ids_flat = [i for b in self.manifest["batchScheduleForSendable24"] for i in b["ids"]]
        self.assertEqual(len(batch_ids_flat), 24)
        self.assertEqual(len(batch_ids_flat), len(set(batch_ids_flat)))

        self.assertEqual(self.manifest["summaryCounts"]["duplicateIdCount"], 0)
        self.assertEqual(self.manifest["summaryCounts"]["duplicateSendSequenceCount"], 0)

    def test_03_zero_missing_required_fields_and_exclusion_rules(self):
        missing = 0
        for item in self.items:
            for f in REQUIRED_ITEM_FIELDS:
                if f not in item:
                    missing += 1
            self.assertTrue(isinstance(item["sendChannelType"], str) and item["sendChannelType"].strip())
            self.assertTrue(isinstance(item["preSendChecks"], list) and len(item["preSendChecks"]) >= 2)
            self.assertTrue(isinstance(item["sendOrder"].get("intervalGuidance", ""), str) and item["sendOrder"]["intervalGuidance"].strip())

            rec = item["sendReceiptRecordFields"]
            for rf in REQUIRED_RECEIPT_FIELDS:
                if rf not in rec:
                    missing += 1
            self.assertEqual(rec["sendResultStatus"], "NOT_SENT")
            self.assertIsNone(rec["sentAtUtc"])
            self.assertIsNone(rec["postedThreadUrlOrId"])

            ex = item["exclusionAndReevaluation"]
            self.assertTrue(isinstance(ex["reevaluationCondition"], str) and ex["reevaluationCondition"].strip())
            if item["executionClassification"] == "SENDABLE_AFTER_GATES":
                self.assertFalse(ex["excludedFromSend"])
                self.assertTrue(item["sendOrder"]["eligibleForPlannedSend"])
                self.assertIsNotNone(item["sendOrder"]["sendSequence"])
            else:
                self.assertTrue(ex["excludedFromSend"])
                self.assertFalse(item["sendOrder"]["eligibleForPlannedSend"])
                self.assertIsNone(item["sendOrder"]["sendSequence"])
                self.assertTrue(isinstance(ex["exclusionCondition"], str) and ex["exclusionCondition"].strip())

        self.assertEqual(missing, 0)
        self.assertEqual(self.manifest["summaryCounts"]["missingRequiredFieldCount"], 0)

    def test_04_watch_correspondence_4_public_plus_2_non_public(self):
        pub_watch = [x["id"] for x in self.items if x["watchCorrespondence"] == "PUBLIC_WATCH_POOL_4_OF_6"]
        non_pub_watch = [x["id"] for x in self.items if x["watchCorrespondence"] == "NON_PUBLIC_WATCH_2_OF_6"]
        self.assertEqual(pub_watch, ["PERMISSION-05", "PERMISSION-34", "PERMISSION-43", "PERMISSION-45"])
        self.assertEqual(non_pub_watch, ["PERMISSION-20", "PERMISSION-24"])
        for x in self.items:
            if x["id"] in set(pub_watch + non_pub_watch):
                self.assertEqual(x["executionClassification"], "EXCLUDED_WATCH")
                self.assertEqual(x["sendChannelType"], "existing_thread_only")

    def test_05_no_actual_destinations_private_bodies_or_emails_transcribed(self):
        url_re = re.compile(r"https?://")
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        for path in (MANIFEST_PATH, PLAN_PATH, README_PATH):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(url_re.search(text), f"Actual URL leaked into {path.name}")
            self.assertIsNone(email_re.search(text), f"Email-like string leaked into {path.name}")

    def test_06_zero_sent_zero_approved_and_markdown_sync(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertTrue(gov["channelTypeOnlyNoDestinationOrPrivateBodyTranscribed"])
        self.assertEqual(gov["actualSentCount"], 0)
        self.assertEqual(gov["ownerApprovedCount"], 0)
        self.assertFalse(gov["formalCatalogInclusion"])
        self.assertFalse(gov["publication"])
        self.assertFalse(gov["signing"])
        self.assertFalse(gov["merging"])
        self.assertFalse(gov["workflowDispatched"])
        self.assertFalse(gov["repositoryMutations"])
        self.assertFalse(gov["externalRegistrationOrSubmission"])

        for x in self.items:
            self.assertFalse(x["approved"])
            self.assertFalse(x["sent"])
            self.assertIn(f"`{x['id']}`", self.plan)


if __name__ == "__main__":
    unittest.main(verbosity=2)
