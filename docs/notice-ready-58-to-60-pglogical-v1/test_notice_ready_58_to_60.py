#!/usr/bin/env python3
import csv
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "notice-ready-58-to-60-direct-inputs.json"
CSV_PATH = ROOT / "notice-ready-58-to-60-direct-inputs.csv"
README_PATH = ROOT / "README.md"

EXPECTED_SLOTS = [
    ("pglogical|18", 51897536299),
    ("pglogical|19", 51897723878),
]
EXPECTED_HEAD = "2f31be10fdd3cdfe8a2e34611d7f88e33ea52b10"


class TestNoticeReady58To60(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_progress_and_governance(self):
        p = self.data["progress"]
        self.assertEqual(p["totalNoticeSlots"], 83)
        self.assertEqual(p["readyBefore"], 58)
        self.assertEqual(p["readyAfter"], 60)
        self.assertEqual(p["increment"], 2)
        self.assertEqual(p["remainingAfterBatch"], 23)

        g = self.data["governance"]
        self.assertEqual(g["formalNoticeClosure"], "0/83")
        self.assertEqual(g["formalBindingCount"], 0)
        self.assertEqual(g["formalBindingRatio"], "0/296")
        for k in ("published", "signed", "merged", "workflowDispatched"):
            self.assertFalse(g[k])

    def test_02_two_slots_verified_ready(self):
        slots = self.data["slots"]
        self.assertEqual(len(slots), 2)
        self.assertEqual([(s["slot"], s["runId"]) for s in slots], EXPECTED_SLOTS)
        for s in slots:
            self.assertEqual(s["runStatus"], "completed")
            self.assertEqual(s["runConclusion"], "success")
            self.assertEqual(s["runHeadSha"], EXPECTED_HEAD)
            self.assertTrue(s["headMatchesExpected"])
            self.assertIn("readback.json", s["outerMembers"])
            self.assertIn("unsigned-inner.zip", s["outerMembers"])
            self.assertEqual(s["formalBindingCount"], 0)
            self.assertTrue(s["innerZipCrcOk"])
            self.assertTrue(s["hasStandardPackageInfo"])
            self.assertTrue(s["ready"])
            sc = s["sidecarSpec"]
            expected_content = f"{s['innerZipSha256']}  {sc['localZipName']}\n"
            self.assertEqual(sc["sha256SidecarExpectedContent"], expected_content)
            self.assertEqual(
                sc["sha256SidecarContentSha256"],
                hashlib.sha256(expected_content.encode("utf-8")).hexdigest(),
            )
            self.assertEqual(sc["spdxExpectedPackageChecksumSha256"], s["innerZipSha256"])

    def test_03_csv_json_parity(self):
        self.assertEqual(len(self.csv_rows), 2)
        for row, s in zip(self.csv_rows, self.data["slots"]):
            self.assertEqual(row["slot"], s["slot"])
            self.assertEqual(int(row["runId"]), s["runId"])
            self.assertEqual(row["innerZipSha256"], s["innerZipSha256"])
            self.assertEqual(int(row["innerZipBytes"]), s["innerZipBytes"])
            self.assertEqual(row["ready"], "True")

    def test_04_readme_sync(self):
        self.assertIn("58/83 → 60/83", self.readme)
        self.assertIn(EXPECTED_HEAD, self.readme)
        for slot, rid in EXPECTED_SLOTS:
            self.assertIn(slot, self.readme)
            self.assertIn(str(rid), self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
