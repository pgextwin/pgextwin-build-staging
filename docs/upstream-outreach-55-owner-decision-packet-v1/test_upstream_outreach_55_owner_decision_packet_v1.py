import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "upstream-outreach-55-owner-decision-packet-v1.json")
MD_PATH = os.path.join(BASE_DIR, "UPSTREAM-OUTREACH-55-OWNER-DECISION-PACKET-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestUpstreamOutreach55OwnerDecisionPacketV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            cls.data = json.load(f)
        with open(MD_PATH, "r", encoding="utf-8") as f:
            cls.md = f.read()

    def test_guards_and_totals(self):
        self.assertFalse(self.data["sent"])
        for k, v in self.data["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        self.assertEqual(self.data["groupCount"], 4)
        self.assertEqual(self.data["totalItemsCovered"], 55)
        all_ids = []
        bucket_sum = {"defer": 0, "watch": 0, "hold": 0}
        for g in self.data["groups"]:
            self.assertEqual(len(g["rowIds"]), g["count"])
            all_ids.extend(g["rowIds"])
            for b, n in g["bucketBreakdown"].items():
                bucket_sum[b] += n
        self.assertEqual(len(all_ids), 55)
        self.assertEqual(len(set(all_ids)), 55)
        self.assertEqual(bucket_sum, {"defer": 1, "watch": 6, "hold": 48})

    def test_group_fields_and_anonymization(self):
        for g in self.data["groups"]:
            for field in ("whatToDecide", "whyNotSentAndValue", "risksAndNotes"):
                self.assertTrue(g[field].strip())
            self.assertGreaterEqual(len(g["options"]), 2)
            self.assertTrue(any(o["recommended"] for o in g["options"]))
            if g["groupId"] == "G3":
                for lbl in g["publicLabels"]:
                    self.assertIn("PRIVATE_WATCH_", lbl)
            if g["groupId"] == "G4":
                for rid in g["rowIds"]:
                    self.assertTrue(rid.startswith("HOLD-"))

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
