#!/usr/bin/env python3
"""Offline mechanical verification for the 21 remaining non-included clean-catalog apply draft bundle."""

import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "not-included-21-clean-catalog-apply-bundle.json"
DOC_PATH = PACK_DIR / "NOT-INCLUDED-21-CLEAN-CATALOG-APPLY-BUNDLE.md"


class TestNotIncluded21ApplyBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.doc = DOC_PATH.read_text(encoding="utf-8")
        cls.items = cls.manifest["items"]

    def test_01_exactly_21_items_zero_duplicates_and_non_overlap(self):
        self.assertEqual(len(self.items), 21)
        ids = [x["id"] for x in self.items]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([x["applyIndex"] for x in self.items], list(range(1, 22)))

        existing8 = set(self.manifest["nonOverlapAnchors"]["existingDisplayed8Ids"])
        watch5 = set(self.manifest["nonOverlapAnchors"]["separateOfficialWatch5Ids"])
        self.assertEqual(len(existing8), 8)
        self.assertEqual(len(watch5), 5)
        self.assertEqual(set(ids) & existing8, set())
        self.assertEqual(set(ids) & watch5, set())
        self.assertNotIn("pg_stat_kcache", ids)
        self.assertFalse(self.manifest["pgStatKcacheDisposition"]["includedInRemaining21"])

    def test_02_zero_missing_fields_and_en_ja_parity(self):
        date_re = re.compile(r"^\d{4}-\d{2}-\d{2}$")
        for x in self.items:
            self.assertTrue(x["id"].strip())
            self.assertTrue(x["displayName"]["en"].strip())
            self.assertTrue(x["displayName"]["ja"].strip())
            self.assertTrue(x["reason"]["en"].strip())
            self.assertTrue(x["reason"]["ja"].strip())
            self.assertRegex(x["lastReviewedOn"], date_re)
            self.assertTrue(x["officialUrl"].startswith("https://"))
            self.assertTrue(x["enJaParityVerified"])
            self.assertFalse(x["appliedToCleanCatalog"])
            self.assertFalse(x["liveDisplayed"])
            self.assertIn(f"`{x['id']}`", self.doc)

        sc = self.manifest["summaryCounts"]
        self.assertEqual(sc["remaining21Count"], 21)
        self.assertEqual(sc["enEntriesCount"], 21)
        self.assertEqual(sc["jaEntriesCount"], 21)
        self.assertEqual(sc["totalPostCutoverCount"], 29)
        self.assertEqual(sc["duplicateIdCount"], 0)
        self.assertEqual(sc["missingRequiredFieldCount"], 0)

    def test_03_live_preimages_recorded_for_all_5_catalog_paths(self):
        pre = self.manifest["catalogCleanCandidatePreimages"]
        self.assertEqual(len(pre), 5)
        paths = [p["destinationPath"] for p in pre]
        self.assertEqual(
            paths,
            ["site/data/not-included.json", "site/en/index.html", "site/ja/index.html", "README.md", "README_ja.md"],
        )
        for p in pre:
            self.assertEqual(p["snapshotHeadSha"], "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7")
            self.assertEqual(len(p["gitBlobSha"]), 40)
            self.assertEqual(len(p["sha256"]), 64)
            self.assertTrue(p["bytes"] > 0)

    def test_04_governance_and_no_email_leak(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertTrue(gov["publicSafeFieldsOnly"])
        for k in (
            "privateMasterTranscribed",
            "fabricatedFields",
            "catalogCleanCandidateMutated",
            "liveDisplayedModified",
            "formalCatalogInclusion",
            "publication",
            "signing",
            "merging",
            "workflowDispatched",
            "upstreamSendPerformed",
            "externalRegistrationOrSubmission",
        ):
            self.assertFalse(gov[k])
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        self.assertIsNone(email_re.search(MANIFEST_PATH.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
