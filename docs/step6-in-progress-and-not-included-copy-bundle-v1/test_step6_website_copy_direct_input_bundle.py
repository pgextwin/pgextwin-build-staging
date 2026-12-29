#!/usr/bin/env python3
"""Self-check test suite for step6-in-progress-and-not-included-copy-bundle-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "step6-website-copy-direct-input-bundle.json"
MD_PATH = BASE_DIR / "STEP6-WEBSITE-COPY-DIRECT-INPUT-BUNDLE.md"
FINAL_CHECK_MD_PATH = BASE_DIR / "STEP6-READY-TO-APPLY-FINAL-CHECK.md"

ALLOWED_PUBLIC_ITEM_KEYS = {
    "id",
    "category",
    "displayName",
    "reason",
    "lastReviewedOn",
    "officialUrl",
}
EXPECTED_COUNTS = {
    "in-progress": 9,
    "planned": 7,
    "ineligible-by-terms": 5,
    "out-of-scope": 9,
}
EXPECTED_IN_PROGRESS_IDS = [
    "pg_uuidv7",
    "hll",
    "pg_jsonschema",
    "sqlite_fdw",
    "icu_ext",
    "pg_hashids",
    "pg_statsinfo",
    "pg_similarity",
    "pgsodium",
]

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold" + "48", "private" + "-prep", "T" + "BD", "TO" + "DO", "FIX" + "ME", "PRIVATE_" + "MASTER")


class TestStep6WebsiteCopyDirectInputBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)
        cls.final_check_md_text = FINAL_CHECK_MD_PATH.read_text(encoding="utf-8")

    def test_safety_flags_and_structure(self) -> None:
        self.assertEqual(
            self.data["bundleId"], "step6-in-progress-and-not-included-copy-bundle-v1"
        )
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyIncluded"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["sendUpstream"])
        self.assertEqual(len(self.data["coversStep6DirectInputs"]), 2)
        self.assertEqual(self.data["sourceAnchor"]["catalogPr32"], 32)
        self.assertEqual(self.data["sourceAnchor"]["catalogPr"], 33)
        self.assertEqual(self.data["sourceAnchor"]["consolidatedDecisionInputPr"], 1889)

    def test_not_included_30_and_in_progress_9_consistency(self) -> None:
        ni = self.data["notIncludedSection"]
        ip = self.data["inProgressSection"]

        self.assertEqual(ni["totalCount"], 30)
        self.assertEqual(ni["categoryCounts"], EXPECTED_COUNTS)
        self.assertEqual([c["id"] for c in ni["categories"]], list(EXPECTED_COUNTS.keys()))

        all_ni_ids = []
        ni_in_progress_ids = set()
        ni_cat_by_id = {}
        for cat in ni["categories"]:
            self.assertEqual(cat["count"], EXPECTED_COUNTS[cat["id"]])
            self.assertEqual(len(cat["items"]), EXPECTED_COUNTS[cat["id"]])
            for it in cat["items"]:
                self.assertEqual(set(it.keys()), ALLOWED_PUBLIC_ITEM_KEYS)
                self.assertEqual(it["category"], cat["id"])
                self.assertIsNone(JA_CHAR_RE.search(it["displayName"]["en"]))
                self.assertIsNone(JA_CHAR_RE.search(it["reason"]["en"]))
                self.assertIsNotNone(JA_CHAR_RE.search(it["reason"]["ja"]))
                self.assertNotIn("要再確認", it["reason"]["ja"])
                self.assertNotIn("正式収録見送り", it["reason"]["ja"])
                self.assertTrue(it["officialUrl"].startswith("https://"))
                self.assertRegex(it["lastReviewedOn"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertIn(f"`{it['id']}`", self.md_text)
                all_ni_ids.append(it["id"])
                ni_cat_by_id[it["id"]] = cat["id"]
                if cat["id"] == "in-progress":
                    ni_in_progress_ids.add(it["id"])

        self.assertEqual(len(all_ni_ids), 30)
        self.assertEqual(len(set(all_ni_ids)), 30)

        # pgagent confirmed in out-of-scope; deferred 5 in exact categories
        self.assertEqual(ni_cat_by_id["pgagent"], "out-of-scope")
        self.assertEqual(ni_cat_by_id["citus"], "ineligible-by-terms")
        for out_id in ("zombodb", "pg_mooncake", "documentdb", "pg_net"):
            self.assertEqual(ni_cat_by_id[out_id], "out-of-scope")

        self.assertEqual(ip["count"], 9)
        self.assertEqual([it["id"] for it in ip["items"]], EXPECTED_IN_PROGRESS_IDS)
        self.assertEqual({it["id"] for it in ip["items"]}, ni_in_progress_ids)
        self.assertNotIn("pgagent", ni_in_progress_ids)
        for it in ip["items"]:
            self.assertEqual(set(it.keys()), ALLOWED_PUBLIC_ITEM_KEYS)

    def test_pgagent_reclassification_and_decision_sync_matrix(self) -> None:
        pg = self.data["pgagentClassificationConfirmed"]
        self.assertEqual(pg["id"], "pgagent")
        self.assertEqual(pg["previousCategory"], "in-progress")
        self.assertEqual(pg["confirmedCategory"], "out-of-scope")

        st = self.data["latestConfirmedState"]
        self.assertEqual(st["c1FunctionalGuarantee"], "3/3")
        self.assertEqual(st["b4Target4FunctionalGuarantee"], "4/4")
        self.assertEqual(st["b3PgParquetCentralRun"]["runId"], 52419530924)
        self.assertEqual(st["b3PgParquetCentralRun"]["status"], "completed")
        self.assertEqual(st["b3PgParquetCentralRun"]["conclusion"], "success")
        self.assertEqual(st["b3PgParquetCentralRun"]["artifactId"], 18104311785)

        mx = self.data["decisionSyncMatrix"]
        switch_ids = []
        for sw in mx["inProgressDecisionSwitches"]:
            self.assertEqual(len(sw["ids"]), sw["count"])
            switch_ids.extend(sw["ids"])
        self.assertEqual(len(switch_ids), 9)
        self.assertEqual(set(switch_ids), set(EXPECTED_IN_PROGRESS_IDS))

        scenarios = {s["id"]: s for s in mx["scenarios"]}
        self.assertEqual(set(scenarios.keys()), {"S0", "S1", "S2"})
        for sid, exp_k in (("S0", 0), ("S1", 8), ("S2", 9)):
            sc = scenarios[sid]
            self.assertEqual(sc["includedFromInProgress"], exp_k)
            cc = sc["categoryCounts"]
            self.assertEqual(cc["in-progress"], 9 - exp_k)
            self.assertEqual(cc["planned"], 7)
            self.assertEqual(cc["ineligible-by-terms"], 5)
            self.assertEqual(cc["out-of-scope"], 9)
            self.assertEqual(sc["notIncludedTotal"], 30 - exp_k)
            self.assertEqual(sc["inProgressListCount"], 9 - exp_k)
            self.assertEqual(len(sc["remainingInProgressIds"]), 9 - exp_k)

    def test_step6_ready_to_apply_final_check(self) -> None:
        fc = self.data["step6ReadyToApplyFinalCheck"]
        self.assertEqual(fc["status"], "1/1")
        self.assertEqual(fc["statusDelta"], "0/1->1/1")
        self.assertEqual(fc["file"], "STEP6-READY-TO-APPLY-FINAL-CHECK.md")
        self.assertFalse(fc["newDenominatorsOrGatesAdded"])
        self.assertEqual(
            fc["parentNumeratorsUnchanged"],
            {"notIncludedPageClassification": "0/1", "inProgressListWebsiteReflection": "0/1"},
        )
        self.assertEqual(fc["catalogPr33"]["observedCounts"], {"in-progress": 10, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 8})
        self.assertEqual(fc["conflictCheckMeasured"]["overlappingFiles"], ["tools/site/build_site.py"])
        self.assertEqual(fc["conflictCheckMeasured"]["mergeTreePr32Pr33ExitCode"], 0)
        self.assertEqual(
            fc["applyOrder"],
            ["catalog#32", "catalog#33", "not-included-4-category-classification", "in-progress-list-website-reflection"],
        )
        self.assertGreaterEqual(len(fc["postApplyVerificationCommands"]), 6)
        for token in (
            "10 / 7 / 5 / 8",
            "9 / 7 / 5 / 9",
            "pgagent",
            "tools/site/build_site.py",
            "git merge-tree --write-tree pr-32 pr-33",
            "18104311785",
            "8f8ded772ae8f0aaf30c29e12b25c02afbedde15",
            "python3 tools/site/build_site.py --check",
        ):
            self.assertIn(token, self.final_check_md_text, f"Missing token: {token}")

    def test_unverified_items_and_hygiene(self) -> None:
        self.assertGreaterEqual(len(self.data["unverifiedItems"]), 6)
        for label, text in (("markdown", self.md_text), ("json", self.json_text), ("final_check_md", self.final_check_md_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(
                    token.lower(),
                    lowered,
                    f"{label} contains forbidden token {token}",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
