#!/usr/bin/env python3
"""Static verification tests for wrappers 1B stage2 dispatch input pack."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
PACK_JSON = PACK_DIR / "stage2-dispatch-input.json"
README_MD = PACK_DIR / "README.md"


class Stage2DispatchInputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(PACK_JSON.read_text(encoding="utf-8"))
        cls.readme = README_MD.read_text(encoding="utf-8")

    def test_boundaries_preserved(self) -> None:
        self.assertTrue(self.data["candidateOnly"])
        self.assertFalse(self.data["formalInclusion"])
        self.assertFalse(self.data["publication"])
        self.assertFalse(self.data["signature"])
        self.assertFalse(self.data["addsNewDenominatorsOrGates"])
        self.assertFalse(self.data["sourcePr"]["modifiedByThisPr"])

    def test_stage2_fdw_inventory_and_pg_slots(self) -> None:
        expected_fdws = [
            "auth0_fdw",
            "stripe_fdw",
            "logflare_fdw",
            "airtable_fdw",
            "firebase_fdw",
            "bigquery_fdw",
            "clickhouse_fdw",
            "cognito_fdw",
            "dynamodb_fdw",
            "s3vectors_fdw",
            "mssql_fdw",
            "mysql_fdw",
            "mongodb_fdw",
            "redis_fdw",
        ]
        actual_fdws = [row["fdw"] for row in self.data["stage2Fdws"]]
        self.assertEqual(actual_fdws, expected_fdws)
        self.assertEqual(self.data["stage2Summary"]["totalFdws"], 14)
        self.assertEqual(self.data["stage2Summary"]["stage1BaselineCount"], 5)
        self.assertEqual(self.data["stage2Summary"]["stage2AddedCount"], 9)
        for row in self.data["stage2Fdws"]:
            self.assertEqual(row["pgSlots"], ["15", "16", "17", "18"])

    def test_dispatch_order_and_workflow_inputs(self) -> None:
        self.assertEqual(
            self.data["workflow"]["path"], ".github/workflows/wrappers-win32-probe.yml"
        )
        self.assertEqual(
            self.data["workflow"]["inputKeys"], ["expected_commit", "probe_feature"]
        )
        order = self.data["dispatchOrder"]
        self.assertEqual([o["pgMajor"] for o in order], [18, 17, 16, 15])
        self.assertEqual(
            [o["inputs"]["probe_feature"] for o in order],
            ["stage2-pg18", "stage2-pg17", "stage2-pg16", "stage2-pg15"],
        )
        head = self.data["sourcePr"]["headAtExtraction"]
        self.assertEqual(len(head), 40)
        for o in order:
            self.assertEqual(o["inputs"]["expected_commit"], head)
            self.assertEqual(o["ref"], "candidate/wrappers-1b-staged-measurement-v1")

    def test_known_three_gaps_mapping(self) -> None:
        gaps = self.data["knownGapsImpactOnStage2"]
        self.assertTrue(gaps["cdlaPermissive20"]["blocksStage2"])
        self.assertEqual(
            gaps["cdlaPermissive20"]["blockingFdws"],
            ["bigquery_fdw", "mysql_fdw", "mongodb_fdw"],
        )
        self.assertFalse(gaps["apache20WithLlvmException"]["blocksStage2"])
        self.assertEqual(gaps["apache20WithLlvmException"]["blockingCount"], 0)
        self.assertFalse(gaps["duckdbLicenseOriginal"]["blocksStage2"])
        self.assertEqual(gaps["duckdbLicenseOriginal"]["blockingCount"], 0)

        blocked_rows = [
            row["fdw"]
            for row in self.data["stage2Fdws"]
            if row["knownGapImpact"]["cdlaPermissive20"]["blocksStage2"]
        ]
        self.assertEqual(blocked_rows, ["bigquery_fdw", "mysql_fdw", "mongodb_fdw"])

    def test_readme_contains_required_sections(self) -> None:
        for token in (
            "75f352a4e4581d35367777623591fb152ac5c56c",
            "stage2-pg18",
            "stage2-pg17",
            "stage2-pg16",
            "stage2-pg15",
            "CDLA-Permissive-2.0",
            "Apache-2.0 WITH LLVM-exception",
            "duckdb LICENSE 原本",
            "bigquery_fdw",
            "mysql_fdw",
            "mongodb_fdw",
        ):
            self.assertIn(token, self.readme)


if __name__ == "__main__":
    unittest.main()
