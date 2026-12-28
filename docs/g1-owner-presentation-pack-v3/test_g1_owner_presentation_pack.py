#!/usr/bin/env python3
"""Regression tests for G1 exact target owner presentation pack v3 (synced through #1622)."""

from __future__ import annotations

import json
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
MD_PATH = HERE / "G1_OWNER_PRESENTATION_ONEPAGER.md"
JSON_PATH = HERE / "g1-owner-presentation-pack.json"


class G1OwnerPresentationPackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.md = MD_PATH.read_text(encoding="utf-8")
        self.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_exact_31_targets_unique_and_consistent(self) -> None:
        core = self.data["exactTargets"]["coreMutationTargets"]
        arch = self.data["exactTargets"]["archive27Targets"]
        self.assertEqual(len(core), 4)
        self.assertEqual(len(arch), 27)
        self.assertEqual(self.data["exactTargets"]["totalCount"], 31)

        all_ids = [r["repositoryId"] for r in core] + [r["repositoryId"] for r in arch]
        self.assertEqual(len(set(all_ids)), 31)
        for repo_id in all_ids:
            self.assertIn(str(repo_id), self.md)
        for r in core:
            self.assertFalse(r["executed"])
        for r in arch:
            self.assertEqual(r["phaseBAction"], "retain_public_archived")
            self.assertIsNone(r["separateLaterDecision"])

    def test_latest_verified_counters_through_pr1622(self) -> None:
        facts = self.data["latestVerifiedFacts"]
        cli = facts["cliEvidenceClosure"]
        self.assertEqual(cli["completedSlots"], 296)
        self.assertEqual(cli["totalSlots"], 296)
        self.assertEqual(cli["uncoveredSlotsRemaining"], 0)
        self.assertEqual(cli["shaMismatchSlotsRemaining"], 0)
        self.assertEqual(cli["genuineRegistryReleaseAssetsNull"], 296)
        self.assertEqual(cli["genuineRegistryStatus"], "0/1")

        docs = facts["publicDocuments"]
        self.assertEqual(docs["candidateAppliedDocuments"], 60)
        self.assertEqual(docs["candidateAppliedPlacements"], 74)
        self.assertEqual(docs["cleanProductionAppliedDocuments"], 0)
        self.assertEqual(docs["enJaLinkDisplayAudit"]["reference"], "pgextwin/pgextwin-build-staging#1619")
        self.assertEqual(docs["enJaLinkDisplayAudit"]["defects"], 0)

        ni = facts["notIncluded29"]
        self.assertEqual(ni["candidate21EnJaAudit"]["reference"], "pgextwin/pgextwin-build-staging#1621")
        self.assertEqual(ni["candidate21EnJaAudit"]["auditedDisplays"], 42)
        self.assertEqual(ni["candidate21EnJaAudit"]["translationLinkDefectsPatched"], 2)
        self.assertEqual(ni["liveDisplayed"], "8/29")
        self.assertEqual(ni["livePageCutover"], "0/21")

        self.assertEqual(facts["seo"], "0/6")
        self.assertEqual(facts["upstreamNotifications"], "0/79")

        num = self.data["numeratorEffect"]
        self.assertEqual(num["g1PresentationInputRefresh"]["after"], "1/1")
        self.assertEqual(num["g1ActualOwnerConfirmation"], "0/1")
        self.assertEqual(num["phaseBActualCutover"], "0/2")
        self.assertEqual(num["newGatesOrDenominatorsAdded"], 0)

    def test_dot_pr1620_and_pr1622_unsupplied_17_synced_and_nulls_preserved(self) -> None:
        for k, v in self.data["pendingGenuineValues"].items():
            self.assertIsNone(v, f"{k} must remain null")
        for d in self.data["ownerDecisions"]:
            self.assertIsNone(d["ownerSelection"])
            self.assertEqual(sum(1 for o in d["options"] if o["recommended"]), 1)

        dot_conn = self.data["parallelWorkConnections"]["dotPhaseBSettingsDiff"]
        self.assertEqual(dot_conn["status"], "connected_verified")
        self.assertEqual(dot_conn["adminReadbackPrNumber"], 1620)
        self.assertEqual(dot_conn["adminReadbackComplete"], "4/4")
        self.assertEqual(dot_conn["joinedPrNumber"], 1622)
        self.assertEqual(
            dot_conn["joinedPrHeadRefOid"], "a621eb5104155576a31f54663d178e148ca78b0b"
        )
        self.assertEqual(
            dot_conn["joinedJsonSha256"],
            "cde442445448406a06e43199fe8205c7ea7bde8be707bb0966617d6d476a985a",
        )
        self.assertEqual(dot_conn["existingPlannerUnsuppliedCount"], 17)
        self.assertEqual(len(dot_conn["existingPlannerUnsupplied"]), 17)
        self.assertEqual(sum(dot_conn["existingPlannerUnsuppliedBreakdown"].values()), 17)
        self.assertFalse(dot_conn["existingPlannerSettingsReady"])
        self.assertIn("a621eb5104155576a31f54663d178e148ca78b0b", self.md)
        self.assertIn("#1619", self.md)
        self.assertIn("#1621", self.md)
        self.assertIn("17 件", self.md)

    def test_onepager_contains_nine_steps_and_numbered_owner_decisions(self) -> None:
        self.assertEqual(len(self.data["executionOrder"]), 9)
        for keyword in [
            "Phase B 切替",
            "registry/current.json",
            "真正署名 feed",
            "CLI 本番動作",
            "公開ドキュメント clean 本適用",
            "非収録実表示",
            "外部検証",
            "SEO",
            "上流連絡",
            "【推奨】",
            "判断 1:",
            "判断 5:",
        ]:
            self.assertIn(keyword, self.md)


if __name__ == "__main__":
    unittest.main()
