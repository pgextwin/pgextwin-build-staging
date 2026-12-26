import hashlib
import json
import os
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
JSONL_PATH = os.path.join(HERE, "formal296-logical-replication-slots.jsonl")
SUMMARY_PATH = os.path.join(HERE, "formal296-logical-replication-slots-summary.json")


class TestFormal296LogicalReplicationSlots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JSONL_PATH, "rb") as f:
            raw = f.read()
        cls.jsonl_sha256 = hashlib.sha256(raw).hexdigest()
        cls.rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
        with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
            cls.summary = json.load(f)

    def test_row_counts_and_hash_match_summary(self):
        self.assertEqual(len(self.rows), 296)
        self.assertEqual(self.summary["artifact"]["slotCount"], 296)
        self.assertEqual(self.summary["artifact"]["jsonlSha256"], self.jsonl_sha256)
        slots = [r["slot"] for r in self.rows]
        self.assertEqual(len(set(slots)), 296)
        exts = {r["extension"] for r in self.rows}
        self.assertEqual(len(exts), 63)
        self.assertEqual(self.summary["artifact"]["extensionCount"], 63)
        pg_counts = dict(sorted(Counter(str(r["pgMajor"]) for r in self.rows).items()))
        self.assertEqual(pg_counts, self.summary["artifact"]["pgMajorBreakdown"])

    def test_version_aware_logical_replication_sql_and_pins(self):
        for r in self.rows:
            self.assertEqual(
                r["provenancePins"]["frozenHead"],
                "095ebfc6f48b97d6163b190e1e4e95f8feb2608f",
            )
            self.assertEqual(
                r["provenancePins"]["effectiveRecipesSha256"],
                "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63",
            )
            plan = r["logicalReplicationPlan"]
            self.assertEqual(plan["requiredGucs"]["wal_level"], "logical")
            self.assertEqual(plan["outputPlugin"], "test_decoding")
            self.assertEqual(len(plan["setupSql"]), 3)
            self.assertEqual(len(plan["probeSql"]), 7)
            self.assertEqual(len(plan["teardownSql"]), 3)
            slot_sql = plan["probeSql"][5]
            if r["pgMajor"] >= 17:
                self.assertTrue(plan["pg17FailoverColumnAvailable"])
                self.assertIn("failover, synced", slot_sql)
            else:
                self.assertFalse(plan["pg17FailoverColumnAvailable"])
                self.assertNotIn("failover, synced", slot_sql)

    def test_zero_execution_governance_guards(self):
        gov = self.summary["governance"]
        for k in [
            "logicalReplicationExecutedCount",
            "dispatchExecutedCount",
            "formalIntegrationCount",
            "formalPublishedCount",
            "formalSignedCount",
            "upstreamSentCount",
        ]:
            self.assertEqual(gov[k], 0)
        self.assertTrue(gov["frozenHeadUnmodified"])
        self.assertTrue(gov["holdOwn01Unmodified"])
        for r in self.rows:
            rec = r["executionReceiptTemplate"]
            self.assertIs(rec["logicalReplicationExecuted"], False)
            self.assertIsNone(rec["decodedChangeCount"])


if __name__ == "__main__":
    unittest.main()
