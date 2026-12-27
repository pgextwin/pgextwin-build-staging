#!/usr/bin/env python3
"""Regression tests for G1 exact target owner presentation pack v3 (with dot #1615 join)."""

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

    def test_latest_verified_counters_and_preserved_zeros(self) -> None:
        facts = self.data["latestVerifiedFacts"]
        self.assertEqual(facts["cliEvidenceClosure"]["completedSlots"], 296)
        self.assertEqual(facts["cliEvidenceClosure"]["totalSlots"], 296)
        self.assertEqual(facts["cliEvidenceClosure"]["uncoveredSlotsRemaining"], 0)
        self.assertEqual(facts["cliEvidenceClosure"]["shaMismatchSlotsRemaining"], 0)
        self.assertEqual(
            facts["cliEvidenceClosure"]["reconciliationReferences"],
            [
                "pgextwin/pgextwin-build-staging#1604",
                "pgextwin/pgextwin-build-staging#1606",
                "pgextwin/pgextwin-build-staging#1607",
            ],
        )

        docs = facts["publicDocuments"]
        self.assertEqual(docs["candidateAppliedDocuments"], 60)
        self.assertEqual(docs["candidateAppliedPlacements"], 74)
        self.assertEqual(docs["cleanProductionAppliedDocuments"], 0)
        self.assertEqual(docs["waveA"]["cumulativeDocuments"], 66)
        self.assertEqual(docs["waveB"]["cumulativeDocuments"], 68)

        self.assertEqual(facts["notIncluded29"]["liveDisplayed"], "8/29")
        self.assertEqual(facts["notIncluded29"]["livePageCutover"], "0/21")
        self.assertEqual(facts["seo"], "0/6")
        self.assertEqual(facts["upstreamNotifications"], "0/79")

        num = self.data["numeratorEffect"]
        self.assertEqual(num["g1PresentationInputRefresh"]["after"], "1/1")
        self.assertEqual(num["g1ActualOwnerConfirmation"], "0/1")
        self.assertEqual(num["phaseBActualCutover"], "0/2")
        self.assertEqual(num["newGatesOrDenominatorsAdded"], 0)

    def test_unconfirmed_values_remain_null_and_dot_1615_connected(self) -> None:
        for k, v in self.data["pendingGenuineValues"].items():
            self.assertIsNone(v, f"{k} must remain null")
        for d in self.data["ownerDecisions"]:
            self.assertIsNone(d["ownerSelection"])
            self.assertEqual(sum(1 for o in d["options"] if o["recommended"]), 1)

        dot_conn = self.data["parallelWorkConnections"]["dotPhaseBSettingsDiff"]
        self.assertEqual(dot_conn["status"], "connected_verified")
        self.assertEqual(dot_conn["joinedPrNumber"], 1615)
        self.assertEqual(
            dot_conn["joinedPrHeadRefOid"], "1d137e3f93f370aca040d531824eb5ac6df30669"
        )
        self.assertEqual(
            dot_conn["joinedJsonSha256"],
            "f9f4b95102c30ff3536a6c4bf15008870d946241ebc1389e728bc1909c7c6136",
        )
        self.assertTrue(dot_conn["exact31RepoIdsVerifiedMatch"])
        self.assertEqual(dot_conn["actionReadbackRecords"]["total"], 23)
        self.assertEqual(dot_conn["existingPlannerUnsuppliedCount"], 21)
        self.assertFalse(dot_conn["existingPlannerSettingsReady"])
        self.assertIn("接続確認済み", self.md)
        self.assertIn("1d137e3f93f370aca040d531824eb5ac6df30669", self.md)

    def test_onepager_contains_nine_steps_and_numbered_owner_decisions(self) -> None:
        self.assertEqual(len(self.data["executionOrder"]), 9)
        for keyword in [
            "Phase B 切替",
            "registry/current.json",
            "真正署名 feed",
            "CLI 本番動作 6 件",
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
