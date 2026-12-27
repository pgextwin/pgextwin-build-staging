#!/usr/bin/env python3
"""Offline mechanical tests for the 68-doc / 84-slot revised draft integration direct-input bundle."""

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "integrated-68-docs-84-slots-direct-input-manifest.json"
LEDGER_PATH = PACK_DIR / "null-tokens-resolution-ledger.json"


class TestCleanDocs68IntegrationDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))

    def test_1_exact_68_docs_84_slots_zero_duplicates(self):
        docs = self.manifest["documents"]
        slots = self.manifest["writeSlots"]
        self.assertEqual(len(docs), 68)
        self.assertEqual(len({d["docId"] for d in docs}), 68)
        self.assertEqual(len(slots), 84)
        self.assertEqual(len({s["slotId"] for s in slots}), 84)

        cov = self.manifest["coverageSummary"]
        self.assertEqual(cov["duplicateSlotCount"], 0)
        self.assertEqual(cov["writeSlotsByRepo"]["pgextwin/build-clean-candidate"], 24)
        self.assertEqual(cov["writeSlotsByRepo"]["pgextwin/catalog-clean-candidate"], 60)

    def test_2_exact_64_integrated_and_4_missing_breakdown(self):
        docs = self.manifest["documents"]
        slots = self.manifest["writeSlots"]
        covered_docs = [d for d in docs if d["hasRevisedOrReadyDraft"]]
        missing_docs = [d for d in docs if not d["hasRevisedOrReadyDraft"]]
        covered_slots = [s for s in slots if s["hasRevisedOrReadyDraft"]]
        missing_slots = [s for s in slots if not s["hasRevisedOrReadyDraft"]]

        self.assertEqual(len(covered_docs), 64)
        self.assertEqual(len(missing_docs), 4)
        self.assertEqual(len(covered_slots), 80)
        self.assertEqual(len(missing_slots), 4)
        self.assertEqual(
            sorted(d["docId"] for d in missing_docs),
            ["terms-en", "terms-ja", "troubleshooting-en", "troubleshooting-ja"],
        )

        # ready14 (14) + fixed6 (6) must have 0 remaining tokens
        for d in docs:
            if d["sourceBucket"] in ("ready_14", "fixed_6_ready_projected"):
                self.assertEqual(d["remainingNullTokens"], [], f"{d['docId']} must have 0 remaining tokens")

    def test_3_all_18_remaining_tokens_strictly_null_with_resolution_conditions(self):
        tokens = self.ledger["tokens"]
        self.assertEqual(len(tokens), 18)
        self.assertTrue(self.ledger["allValuesNull"])

        observed_from_slots = {t for s in self.manifest["writeSlots"] for t in s["remainingNullTokens"]}
        self.assertEqual(set(tokens.keys()), observed_from_slots)

        for tok, info in tokens.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")
            self.assertTrue(info["resolutionCondition"])
            self.assertGreater(info["docCountIn68Total"], 0)
            self.assertGreater(info["slotCountIn84Total"], 0)

    def test_4_en_ja_counterparts_and_cross_link_audit_integrity(self):
        audit = self.manifest["auditChecks"]
        self.assertEqual(audit["enJaCounterpartMissingDocsCount"], 0)
        self.assertEqual(audit["enJaSameRepoLinkMissingSlotsCount"], 0)
        self.assertEqual(audit["crossRepoBrokenRelativeLinksInBuildRepoCount"], 0)
        self.assertEqual(
            audit["crossRepoBrokenRelativeLinksCount"],
            audit["crossRepoBrokenRelativeLinksInCatalogRepoCount"],
        )
        self.assertEqual(len(audit["crossRepoBrokenRelativeLinks"]), audit["crossRepoBrokenRelativeLinksCount"])
        for item in audit["crossRepoBrokenRelativeLinks"]:
            self.assertTrue(item["remediationBeforeCleanApply"])

    def test_5_numerators_preserved(self):
        num = self.manifest["numerator"]
        self.assertEqual(num["publicDocsRevisedDraftIntegrationBefore"], "0/1")
        self.assertEqual(num["publicDocsRevisedDraftIntegrationAfter"], "1/1")
        actual = self.manifest["actual"]
        self.assertEqual(actual["readyActual"], "14/68")
        self.assertEqual(actual["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(actual["cleanApplied"], "0/68")

    def test_6_governance_safety_invariants(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["noOverlapWithDotCliIntegrationOrWindowsFixture"])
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
