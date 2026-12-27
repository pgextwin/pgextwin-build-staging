#!/usr/bin/env python3
"""Offline unit tests for the upstream-79 owner approval human summary copy direct-input bundle."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import verify_upstream_79_approval_summary as verifier

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


class TestUpstream79ApprovalSummary(unittest.TestCase):
    def test_01_bundle_passes_verification(self) -> None:
        self.assertEqual(verifier.verify_bundle(BUNDLE_DIR), [])

    def test_02_counts_79_split_25_54_and_statuses_exact(self) -> None:
        m = verifier.load_manifest()
        rc = m["reconciledCounts"]
        self.assertEqual(rc["totalItems"], 79)
        self.assertEqual(rc["contributionOrReportCount"], 25)
        self.assertEqual(rc["permissionRequestCount"], 54)
        self.assertEqual((rc["readyCount"], rc["deferCount"], rc["watchCount"], rc["holdCount"]), (24, 1, 6, 48))
        self.assertEqual(rc["duplicateIdCount"], 0)
        self.assertEqual(rc["missingItemCount"], 0)

    def test_03_numerators_preserved_zero_approved_and_sent(self) -> None:
        m = verifier.load_manifest()
        num = m["numerator"]
        self.assertEqual(num["upstream79OwnerApprovalHumanSummaryDirectInput"]["before"], 0)
        self.assertEqual(num["upstream79OwnerApprovalHumanSummaryDirectInput"]["after"], 1)
        self.assertEqual(num["upstreamOwnerApprovedActual"]["actual"], 0)
        self.assertEqual(num["upstreamActualSent"]["actual"], 0)

    def test_04_unconfirmed_values_strictly_null_and_governance_enforced(self) -> None:
        m = verifier.load_manifest()
        for k, v in m["unconfirmedValuesNullRegistry"].items():
            self.assertIsNone(v, f"{k} must remain null")
        gov = m["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertFalse(gov["actualUpstreamSendExecuted"])
        self.assertFalse(gov["ownerApprovalCollected"])

    def test_05_negative_count_mismatch_or_email_leak_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "upstream-79-owner-approval-summary-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["reconciledCounts"]["readyCount"] = 25
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            doc = tmp / "UPSTREAM-79-OWNER-APPROVAL-HUMAN-SUMMARY-JA.md"
            doc.write_text(doc.read_text(encoding="utf-8") + "\ncontact: leak@example.com\n", encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("status split must be ready24/defer1/watch6/hold48" in e for e in errs))
            self.assertTrue(any("must not contain email addresses" in e for e in errs))

    def test_06_negative_non_null_or_inflated_approval_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "upstream-79-owner-approval-summary-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            m["numerator"]["upstreamOwnerApprovedActual"]["actual"] = 24
            m["unconfirmedValuesNullRegistry"]["ownerSelectedOptionNumber"] = 1
            mp.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("upstreamOwnerApprovedActual must stay 0/79" in e for e in errs))
            self.assertTrue(any("must remain null" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
