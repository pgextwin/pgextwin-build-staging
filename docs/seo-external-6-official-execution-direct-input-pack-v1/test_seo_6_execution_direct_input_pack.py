#!/usr/bin/env python3
"""Offline mechanical tests for the 6-measure SEO external-measures execution direct-input pack."""

import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "seo-6-execution-direct-input-manifest.json"
RUNBOOK_PATH = PACK_DIR / "SEO-6-EXTERNAL-EXECUTION-RUNBOOK.md"
README_PATH = PACK_DIR / "README.md"

EXPECTED_MEASURE_IDS = {
    "google-search-console",
    "bing-webmaster-tools",
    "analytics",
    "winget",
    "scoop",
    "awesome-postgres",
}

REQUIRED_MEASURE_FIELDS = [
    "measureId",
    "measureName",
    "executionOrder",
    "officialProcedureCitations",
    "requiredInputs",
    "prerequisites",
    "executionSteps",
    "postExecutionVerification",
    "rollbackSteps",
    "reusedStagingArtifacts",
    "newlyAddedDelta",
    "executed",
    "status",
]


class TestSeo6ExecutionDirectInputPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.runbook = RUNBOOK_PATH.read_text(encoding="utf-8")
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.measures = cls.manifest["measures"]

    def test_01_exactly_6_measures_and_strict_order(self):
        self.assertEqual(len(self.measures), 6)
        self.assertEqual(self.manifest["summaryCounts"]["totalMeasures"], 6)
        self.assertEqual({m["measureId"] for m in self.measures}, EXPECTED_MEASURE_IDS)
        self.assertEqual([m["executionOrder"] for m in self.measures], [1, 2, 3, 4, 5, 6])

    def test_02_official_procedure_citations_present_with_access_date(self):
        access_date = self.manifest["accessedDate"]
        self.assertRegex(access_date, r"^\d{4}-\d{2}-\d{2}$")
        for m in self.measures:
            cites = m["officialProcedureCitations"]
            self.assertTrue(isinstance(cites, list) and len(cites) >= 1, m["measureId"])
            urls = []
            for c in cites:
                self.assertTrue(c.get("title", "").strip())
                self.assertTrue(c.get("url", "").startswith("https://"), f"Non-HTTPS URL in {m['measureId']}")
                self.assertEqual(c.get("accessedDate"), access_date)
                urls.append(c["url"])
            self.assertEqual(len(urls), len(set(urls)), f"Duplicate citation URLs in {m['measureId']}")

    def test_03_required_inputs_prereqs_order_verification_rollback_present(self):
        missing = 0
        for m in self.measures:
            for field in REQUIRED_MEASURE_FIELDS:
                if field not in m:
                    missing += 1
            self.assertTrue(isinstance(m["requiredInputs"], list) and len(m["requiredInputs"]) >= 1)
            for inp in m["requiredInputs"]:
                self.assertTrue(inp.get("name", "").strip())
                self.assertTrue(inp.get("value", "").strip())
                self.assertTrue(inp.get("status", "").strip())
            self.assertTrue(isinstance(m["prerequisites"], list) and len(m["prerequisites"]) >= 1)
            self.assertTrue(isinstance(m["executionSteps"], list) and len(m["executionSteps"]) >= 1)
            self.assertTrue(isinstance(m["postExecutionVerification"], list) and len(m["postExecutionVerification"]) >= 1)
            self.assertTrue(isinstance(m["rollbackSteps"], list) and len(m["rollbackSteps"]) >= 1)
            self.assertTrue(isinstance(m["reusedStagingArtifacts"], list) and len(m["reusedStagingArtifacts"]) >= 1)
            self.assertTrue(isinstance(m["newlyAddedDelta"], str) and m["newlyAddedDelta"].strip())
        self.assertEqual(missing, 0)
        self.assertEqual(self.manifest["summaryCounts"]["missingRequiredFieldCount"], 0)

    def test_04_zero_duplicates(self):
        ids = [m["measureId"] for m in self.measures]
        names = [m["measureName"] for m in self.measures]
        orders = [m["executionOrder"] for m in self.measures]
        reused_prs = [r["pr"] for r in self.manifest["reuseVsNewlyAddedMatrix"]]

        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(orders), len(set(orders)))
        self.assertEqual(len(reused_prs), len(set(reused_prs)))
        self.assertEqual(self.manifest["summaryCounts"]["duplicateMeasureCount"], 0)

    def test_05_no_measure_marked_executed_and_governance_intact(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertTrue(gov["readOnlyResearchOnly"])
        self.assertFalse(gov["externalSubmissionPerformed"])
        self.assertEqual(gov["actualExternalExecutedCount"], 0)
        self.assertFalse(gov["formalCatalogInclusion"])
        self.assertFalse(gov["publication"])
        self.assertFalse(gov["signing"])
        self.assertFalse(gov["merging"])
        self.assertFalse(gov["workflowDispatched"])
        self.assertFalse(gov["repositoryMutations"])
        self.assertFalse(gov["upstreamSendPerformed"])
        self.assertFalse(gov["billingTriggered"])

        for m in self.measures:
            self.assertFalse(m["executed"], f"{m['measureId']} must not be marked executed")
            self.assertEqual(m["status"], "READY_POST_PUBLICATION_NOT_EXECUTED")
        self.assertEqual(self.manifest["summaryCounts"]["executedMeasures"], 0)
        self.assertEqual(self.manifest["numeratorImpact"]["actualExternalExecutedCount"], 0)

    def test_06_runbook_sync_and_no_fabricated_live_ga_id(self):
        for m in self.measures:
            self.assertIn(m["measureName"], self.runbook)
            self.assertIn(m["measureId"], self.runbook)
            for c in m["officialProcedureCitations"]:
                self.assertIn(c["url"], self.runbook)
        self.assertIn(self.manifest["accessedDate"], self.runbook)

        # Ensure no fabricated real GA4 Measurement ID like G-1A2B3C4D5E (excluding the literal format doc example G-XXXXXXXXXX)
        real_ga_re = re.compile(r"\bG-(?!XXXXXXXXXX\b)[A-Z0-9]{10}\b")
        for text in (MANIFEST_PATH.read_text(encoding="utf-8"), self.runbook, self.readme):
            self.assertIsNone(real_ga_re.search(text), "Unexpected concrete GA4 ID found")


if __name__ == "__main__":
    unittest.main(verbosity=2)
