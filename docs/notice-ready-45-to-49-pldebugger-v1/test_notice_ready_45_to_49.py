#!/usr/bin/env python3
import csv
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "notice-ready-45-to-49-direct-inputs.json"
CSV_PATH = ROOT / "notice-ready-45-to-49-direct-inputs.csv"
README_PATH = ROOT / "README.md"

EXPECTED_SLOTS = [
    ("pldebugger|15", 51895677880),
    ("pldebugger|16", 51895821549),
    ("pldebugger|17", 51895969373),
    ("pldebugger|18", 51896090028),
]
EXPECTED_HEAD = "2f31be10fdd3cdfe8a2e34611d7f88e33ea52b10"


class TestNoticeReady45To49(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_progress_and_governance(self):
        p = self.data["progress"]
        self.assertEqual(p["totalNoticeSlots"], 83)
        self.assertEqual(p["readyBefore"], 45)
        self.assertEqual(p["readyAfter"], 49)
        self.assertEqual(p["increment"], 4)
        self.assertEqual(p["remainingAfterBatch"], 34)

        g = self.data["governance"]
        self.assertEqual(g["formalNoticeClosure"], "0/83")
        self.assertEqual(g["formalBindingCount"], 0)
        self.assertEqual(g["formalBindingRatio"], "0/296")
        for k in ("published", "signed", "merged", "workflowDispatched"):
            self.assertFalse(g[k])

    def test_02_four_slots_verified_ready(self):
        slots = self.data["slots"]
        self.assertEqual(len(slots), 4)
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
        self.assertEqual(len(self.csv_rows), 4)
        for row, s in zip(self.csv_rows, self.data["slots"]):
            self.assertEqual(row["slot"], s["slot"])
            self.assertEqual(int(row["runId"]), s["runId"])
            self.assertEqual(row["innerZipSha256"], s["innerZipSha256"])
            self.assertEqual(int(row["innerZipBytes"]), s["innerZipBytes"])
            self.assertEqual(row["ready"], "True")

    def test_04_readme_sync(self):
        self.assertIn("45/83 → 49/83", self.readme)
        self.assertIn(EXPECTED_HEAD, self.readme)
        for slot, rid in EXPECTED_SLOTS:
            self.assertIn(slot, self.readme)
            self.assertIn(str(rid), self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
