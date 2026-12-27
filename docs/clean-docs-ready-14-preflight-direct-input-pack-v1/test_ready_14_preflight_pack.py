#!/usr/bin/env python3
"""Offline mechanical verification for the ready-14 clean-apply preflight direct-input pack."""

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "ready-14-preflight-direct-input-manifest.json"
PLAN_PATH = PACK_DIR / "READY-14-PREFLIGHT-EXECUTION-PLAN.md"
README_PATH = PACK_DIR / "README.md"


class TestReady14PreflightPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.plan = PLAN_PATH.read_text(encoding="utf-8")
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.docs = cls.manifest["documents"]

    def test_01_exactly_14_docs_16_slots_2_overwrite_14_create(self):
        self.assertEqual(len(self.docs), 14)
        self.assertEqual(sum(1 for d in self.docs if d["lang"] == "en"), 7)
        self.assertEqual(sum(1 for d in self.docs if d["lang"] == "ja"), 7)
        self.assertEqual([d["applyOrder"] for d in self.docs], list(range(1, 15)))

        slots = [sl for d in self.docs for sl in d["writeSlots"]]
        self.assertEqual(len(slots), 16)
        self.assertEqual(sum(1 for sl in slots if sl["applyAction"] == "overwrite"), 2)
        self.assertEqual(sum(1 for sl in slots if sl["applyAction"] == "create"), 14)

        sc = self.manifest["summaryCounts"]
        self.assertEqual(sc["readyDocumentsCount"], 14)
        self.assertEqual(sc["totalWriteSlots"], 16)
        self.assertEqual(sc["overwriteWriteSlots"], 2)
        self.assertEqual(sc["createWriteSlots"], 14)
        self.assertEqual(sc["excludedBlockedDocumentsCount"], 54)

    def test_02_zero_duplicates_and_zero_missing_required_fields(self):
        doc_ids = [d["docId"] for d in self.docs]
        self.assertEqual(len(doc_ids), len(set(doc_ids)))
        slot_ids = [sl["slotId"] for d in self.docs for sl in d["writeSlots"]]
        self.assertEqual(len(slot_ids), len(set(slot_ids)))

        required_doc = [
            "applyOrder",
            "docId",
            "themeIndex",
            "themeId",
            "lang",
            "counterpartDocId",
            "writeSlots",
            "postApplyVerification",
            "rollbackSteps",
            "appliedActual",
            "preflightStatus",
        ]
        missing = 0
        for d in self.docs:
            for f in required_doc:
                if f not in d:
                    missing += 1
            self.assertIn(d["counterpartDocId"], set(doc_ids))
            self.assertFalse(d["appliedActual"])
            self.assertEqual(d["preflightStatus"], "READY_PREFLIGHT_NOT_APPLIED")
            self.assertTrue(len(d["rollbackSteps"]) == len(d["writeSlots"]))
            v = d["postApplyVerification"]
            for vf in ("placeholderZeroCheck", "sha256MatchCheck", "enJaCounterpartLinkCheck", "crossLinkCheck", "verificationCommands"):
                self.assertTrue(v.get(vf))
        self.assertEqual(missing, 0)
        self.assertEqual(self.manifest["summaryCounts"]["duplicateDocIdCount"], 0)
        self.assertEqual(self.manifest["summaryCounts"]["duplicateSlotIdCount"], 0)
        self.assertEqual(self.manifest["summaryCounts"]["missingRequiredFieldCount"], 0)

    def test_03_checklist_4_stages_and_abort_conditions_present(self):
        stages = self.manifest["executionChecklistStages"]
        self.assertEqual(len(stages), 4)
        self.assertEqual(
            [s["stageId"] for s in stages],
            ["NOTICE_83_CONFIRMED", "PREFLIGHT_RECHECK", "APPLY_READY_14_DOCS", "POST_APPLY_VERIFICATION"],
        )
        for s in stages:
            self.assertTrue(len(s["steps"]) >= 2)
        self.assertTrue(len(self.manifest["abortConditions"]) >= 5)

    def test_04_governance_blocked54_excluded_and_plan_sync(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftPrOnly"])
        self.assertTrue(gov["reusedPr1415WithoutDuplicatingRenderedFiles"])
        self.assertTrue(gov["blocked54ExcludedAndUntouched"])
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

        for d in self.docs:
            self.assertIn(f"`{d['docId']}`", self.plan)
        self.assertIn("blocked 54/68", self.plan)


if __name__ == "__main__":
    unittest.main(verbosity=2)
