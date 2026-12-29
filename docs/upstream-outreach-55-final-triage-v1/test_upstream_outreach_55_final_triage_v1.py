import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "upstream-outreach-55-final-triage-v1.json")
MD_PATH = os.path.join(BASE_DIR, "UPSTREAM-OUTREACH-55-FINAL-TRIAGE-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestUpstreamOutreach55FinalTriageV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            cls.data = json.load(f)
        with open(MD_PATH, "r", encoding="utf-8") as f:
            cls.md = f.read()

    def test_guards_and_bucket_totals(self):
        self.assertFalse(self.data["sent"])
        for k, v in self.data["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")

        rows = self.data["rows"]
        self.assertEqual(len(rows), 55)
        self.assertEqual(len({r["rowId"] for r in rows}), 55)

        for bucket in ("defer", "watch", "hold"):
            brows = [r for r in rows if r["bucket"] == bucket]
            s = self.data["summaryByBucket"][bucket]
            self.assertEqual(len(brows), s["total"])
            self.assertEqual(sum(1 for r in brows if r["worthSendingNow"]), s["worthSendingNow"])
            self.assertEqual(sum(1 for r in brows if r["premiseChanged"]), s["premiseChanged"])
            self.assertEqual(sum(1 for r in brows if r["needsOwnerDecision"]), s["needsOwnerDecision"])

        all_s = self.data["summaryByBucket"]["all55"]
        self.assertEqual(all_s, {"total": 55, "worthSendingNow": 0, "premiseChanged": 1, "needsOwnerDecision": 49})

    def test_anonymization_and_text_fields(self):
        for r in self.data["rows"]:
            self.assertTrue(r["summaryJa"].strip())
            self.assertTrue(r["summaryEn"].strip())
            if r["bucket"] == "hold":
                self.assertTrue(r["extensionOrLabel"].startswith("HOLD_ANONYMIZED_"))

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
