import csv
import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "not-included-12-to-18-direct-input.json"
CSV_PATH = BASE_DIR / "not-included-12-to-18-direct-input.csv"
README_PATH = BASE_DIR / "README.md"

EXPECTED_IDS = [
    "pldotnet",
    "timescaledb_toolkit",
    "pg_statsinfo",
    "citus",
    "pg_mooncake",
    "pg_net",
]

FORBIDDEN_SUBSTRINGS = [
    "OWNER_PRIVATE_EVIDENCE_STORE",
    "bbcb6e440e",
    "9cad39bc0e",
    "candidate/final-296-v1",
    "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
    "1717da22",
]

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class TestNotIncluded12To18Batch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_progress_and_governance(self):
        prog = self.data["progress"]
        self.assertEqual(prog["denominator"], 29)
        self.assertEqual(prog["previousLiveDisplayNumerator"], 12)
        self.assertEqual(prog["newBatchCount"], 6)
        self.assertEqual(prog["newNumerator"], 18)
        self.assertEqual(prog["remainingAfterBatch"], 11)
        self.assertTrue(self.data["headIndependent"])

        gov = self.data["governance"]
        self.assertTrue(gov["publicSafeFieldsOnly"])
        self.assertTrue(gov["draftPrOnly"])
        self.assertFalse(gov["privateMasterTranscribed"])
        self.assertFalse(gov["fabricationPerformed"])
        self.assertFalse(gov["merged"])
        self.assertFalse(gov["published"])
        self.assertFalse(gov["signed"])
        self.assertFalse(gov["dispatchPerformed"])
        self.assertFalse(gov["actualUpstreamSendPerformed"])
        self.assertFalse(gov["notice930Resumed"])
        self.assertFalse(gov["bridgeTouched"])

    def test_02_items_non_overlapping_and_public_safe(self):
        items = self.data["items"]
        self.assertEqual(len(items), 6)
        ids = [x["id"] for x in items]
        self.assertEqual(ids, EXPECTED_IDS)
        self.assertEqual(len(set(ids)), 6)

        prior = set(self.data["overlapCheck"]["checkedLiveCatalogNotIncludedIds"]) | set(
            self.data["overlapCheck"]["checkedPriorDisplayedAndStagedIds"]
        )
        self.assertTrue(set(ids).isdisjoint(prior))
        self.assertFalse(self.data["overlapCheck"]["duplicateFound"])

        for item in items:
            self.assertTrue(item["officialUrl"].startswith("https://"))
            self.assertEqual(item["lastReviewed"], "2026-12-27")
            self.assertTrue(item["displayName"]["en"])
            self.assertTrue(item["displayName"]["ja"])
            self.assertTrue(item["reason"]["en"])
            self.assertTrue(item["reason"]["ja"])
            self.assertTrue(item["officialLabel"]["en"])
            self.assertTrue(item["officialLabel"]["ja"])

    def test_03_csv_json_parity(self):
        self.assertEqual(len(self.csv_rows), 6)
        for row, item in zip(self.csv_rows, self.data["items"]):
            self.assertEqual(row["id"], item["id"])
            self.assertEqual(row["display_name_en"], item["displayName"]["en"])
            self.assertEqual(row["display_name_ja"], item["displayName"]["ja"])
            self.assertEqual(row["official_url"], item["officialUrl"])
            self.assertEqual(row["last_reviewed"], item["lastReviewed"])
            self.assertEqual(int(row["previous_numerator"]), 12)
            self.assertEqual(int(row["new_numerator"]), 18)
            self.assertEqual(int(row["denominator"]), 29)

    def test_04_no_private_master_leak_and_no_email(self):
        for path in (JSON_PATH, CSV_PATH, README_PATH):
            text = path.read_text(encoding="utf-8")
            for forbidden in FORBIDDEN_SUBSTRINGS:
                self.assertNotIn(forbidden, text, f"Forbidden token in {path.name}")
            self.assertIsNone(
                EMAIL_PATTERN.search(text), f"Email address found in {path.name}"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
