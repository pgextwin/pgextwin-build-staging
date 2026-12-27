#!/usr/bin/env python3
"""Offline mechanical tests for the 68-doc / 84-slot final clean-apply manifest bundle."""

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "final-68-docs-84-slots-clean-apply-manifest.json"


class TestCleanDocs68FinalApplyManifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_68_docs_84_slots_and_apply_order_1_to_84(self):
        docs = self.data["documents"]
        slots = self.data["writeSlots"]
        self.assertEqual(len(docs), 68)
        self.assertEqual(len({d["docId"] for d in docs}), 68)
        self.assertEqual(len(slots), 84)
        self.assertEqual(len({s["slotId"] for s in slots}), 84)
        self.assertEqual([s["applyOrder"] for s in slots], list(range(1, 85)))

        s = self.data["summary"]
        self.assertEqual(s["writeSlotsByRepo"]["pgextwin/build-clean-candidate"], 24)
        self.assertEqual(s["writeSlotsByRepo"]["pgextwin/catalog-clean-candidate"], 60)
        self.assertEqual(sum(s["writeSlotsByFinalSourcePR"].values()), 84)

    def test_2_cross_repo_link_adjustments_integrated_and_zero_broken_links(self):
        slots = self.data["writeSlots"]
        adj_slots = [s for s in slots if s["crossRepoLinkAdjusted"]]
        self.assertEqual(len(adj_slots), 8)
        for s in adj_slots:
            self.assertEqual(s["sourcePR"], 1460)
            self.assertEqual(s["repo"], "pgextwin/catalog-clean-candidate")
        self.assertEqual(self.data["summary"]["crossRepoLinksAdjustedTotalCount"], 28)
        self.assertEqual(self.data["summary"]["residualBrokenRelativeLinksCount"], 0)
        self.assertEqual(self.data["summary"]["enJaCounterpartDefectsCount"], 0)

    def test_3_missing_4_docs_integrated_from_pr_1456(self):
        slots_1456 = [s for s in self.data["writeSlots"] if s["sourcePR"] == 1456]
        self.assertEqual(len(slots_1456), 4)
        self.assertEqual(
            sorted(s["docId"] for s in slots_1456),
            ["terms-en", "terms-ja", "troubleshooting-en", "troubleshooting-ja"],
        )

    def test_4_all_18_null_tokens_strictly_null_with_conditions(self):
        toks = self.data["nullTokens"]
        self.assertEqual(len(toks), 18)
        observed = {t for s in self.data["writeSlots"] for t in s["remainingNullTokens"]}
        self.assertEqual(set(toks.keys()), observed)
        for tok, info in toks.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")
            self.assertTrue(info["resolutionCondition"])
            self.assertGreater(info["docCount"], 0)
            self.assertGreater(info["slotCount"], 0)

    def test_5_verification_rollback_and_numerators_complete(self):
        self.assertGreaterEqual(len(self.data["verificationProcedure"]["preApplyGates"]), 3)
        self.assertGreaterEqual(len(self.data["verificationProcedure"]["postApplyChecks"]), 5)
        self.assertGreaterEqual(len(self.data["verificationProcedure"]["abortConditions"]), 3)
        for s in self.data["writeSlots"]:
            self.assertTrue(s["rollbackCommand"].startswith(("git checkout -- ", "git rm -f ")))

        self.assertEqual(self.data["numerator"]["cleanDocs68FinalApplyManifestBefore"], "0/1")
        self.assertEqual(self.data["numerator"]["cleanDocs68FinalApplyManifestAfter"], "1/1")
        actual = self.data["actual"]
        self.assertEqual(actual["revisedDraftIntegrationDocs"], "68/68")
        self.assertEqual(actual["revisedDraftIntegrationSlots"], "84/84")
        self.assertEqual(actual["readyActual"], "14/68")
        self.assertEqual(actual["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(actual["cleanApplied"], "0/68")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["noOverlapWithDotCliLane"])
        self.assertTrue(gov["noEarlyPhaseBOrSeoOrOutreach"])
        for flag in (
            "actualApply",
            "formalInclusion",
            "publication",
            "signing",
            "merge",
            "dispatch",
            "repoMutation",
            "upstreamSend",
            "externalRegistration",
            "githubFeatureToggle",
        ):
            self.assertFalse(gov[flag], f"governance.{flag} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
