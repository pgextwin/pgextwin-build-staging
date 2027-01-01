#!/usr/bin/env python3
"""Offline unit tests for wrappers Option 1B FDW decision material."""
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_PATH = HERE / "wrappers-1b-candidates.json"

EXPECTED_DECLARED_19 = {
    "airtable_fdw",
    "auth0_fdw",
    "bigquery_fdw",
    "clickhouse_fdw",
    "cognito_fdw",
    "duckdb_fdw",
    "dynamodb_fdw",
    "firebase_fdw",
    "helloworld_fdw",
    "iceberg_fdw",
    "logflare_fdw",
    "mongodb_fdw",
    "mssql_fdw",
    "mysql_fdw",
    "redis_fdw",
    "s3_fdw",
    "s3vectors_fdw",
    "stripe_fdw",
    "wasm_fdw",
}


class Wrappers1BDecisionMaterialTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    def test_boundary_flags_and_no_new_gates(self):
        d = self.doc
        self.assertTrue(d["candidateOnly"])
        self.assertFalse(d["ownerSelectionConfirmed"])
        self.assertFalse(d["formalInclusion"])
        self.assertFalse(d["formalPublication"])
        self.assertFalse(d["addsNewDenominatorsOrGates"])

    def test_complete_partition_of_19_upstream_fdws(self):
        d = self.doc
        self.assertEqual(d["totalDeclaredIndividualFdws"], 19)
        self.assertEqual(d["baseline1AFdw"], "auth0_fdw")
        self.assertEqual(d["nonAuth0CandidateCount"], 18)

        names = [c["fdw"] for c in d["candidates"]]
        self.assertEqual(len(names), 18)
        self.assertEqual(len(set(names)), 18)
        self.assertNotIn("auth0_fdw", names)
        self.assertEqual(set(names) | {"auth0_fdw"}, EXPECTED_DECLARED_19)

    def test_alias_membership_and_unmeasured_windows_status(self):
        d = self.doc
        native = {c["fdw"] for c in d["candidates"] if c["inNativeFdws"]} | {"auth0_fdw"}
        all_fdws = {c["fdw"] for c in d["candidates"] if c["inAllFdws"]} | {"auth0_fdw"}
        self.assertEqual(len(native), 17)
        self.assertNotIn("wasm_fdw", native)
        self.assertNotIn("helloworld_fdw", native)
        self.assertEqual(all_fdws, native | {"wasm_fdw"})
        for c in d["candidates"]:
            self.assertFalse(c["windowsMeasured"], f"{c['fdw']} must not claim Windows measurement")
            self.assertIn("PG15-18", c["pgRange"])


if __name__ == "__main__":
    unittest.main()
