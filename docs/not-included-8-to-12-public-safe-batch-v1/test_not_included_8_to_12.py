import csv
import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "not-included-8-to-12-direct-input.json"
CSV_PATH = BASE_DIR / "not-included-8-to-12-direct-input.csv"
README_PATH = BASE_DIR / "README.md"

FORBIDDEN_SUBSTRINGS = [
    "OWNER_PRIVATE_EVIDENCE_STORE",
    "bbcb6e440e",
    "9cad39bc0e",
    "candidate/final-296-v1",
    "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
    "1717da22",
]

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class TestNotIncluded8To12Batch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_progress_governance_and_kcache_determination(self):
        prog = self.data["progress"]
        self.assertEqual(prog["denominator"], 29)
        self.assertEqual(prog["previousLiveDisplayNumerator"], 8)
        self.assertEqual(prog["newBatchCount"], 4)
        self.assertEqual(prog["newNumerator"], 12)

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

        kcache = self.data["pgStatKcacheDetermination"]
        self.assertEqual(kcache["id"], "pg_stat_kcache")
        self.assertFalse(kcache["centralInclusion"])
        self.assertTrue(kcache["kcacheNotCentral"])
        self.assertEqual(kcache["alreadyCoveredInStagingPr"], 813)
        self.assertFalse(kcache["duplicatedInThisBatch"])

    def test_02_items_disjoint_from_live_and_existing_prs(self):
        items = self.data["items"]
        self.assertEqual(len(items), 4)
        ids = [it["id"] for it in items]
        self.assertEqual(ids, ["pg_jsonschema", "sqlite_fdw", "icu_ext", "pg_hashids"])

        overlap = self.data["overlapCheck"]
        self.assertFalse(overlap["duplicateFound"])
        covered = set(overlap["checkedLiveCatalogNotIncludedIds"]) | set(
            overlap["checkedExistingStagingPrItemIds"]
        )
        for it in items:
            self.assertNotIn(it["id"], covered)
            self.assertTrue(it["officialUrl"].startswith("https://"))
            self.assertEqual(it["lastReviewed"], "2026-12-26")
            self.assertEqual(
                it["exactPrivateRowIdStatus"],
                "UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED",
            )
            self.assertTrue(it["displayName"]["en"])
            self.assertTrue(it["displayName"]["ja"])
            self.assertTrue(it["reason"]["en"])
            self.assertTrue(it["reason"]["ja"])

    def test_03_csv_json_parity(self):
        self.assertEqual(len(self.csv_rows), len(self.data["items"]))
        for row, item in zip(self.csv_rows, self.data["items"]):
            self.assertEqual(row["id"], item["id"])
            self.assertEqual(row["display_name_en"], item["displayName"]["en"])
            self.assertEqual(row["display_name_ja"], item["displayName"]["ja"])
            self.assertEqual(row["official_url"], item["officialUrl"])
            self.assertEqual(row["last_reviewed"], item["lastReviewed"])
            self.assertEqual(
                row["exact_private_row_id_status"], item["exactPrivateRowIdStatus"]
            )
            self.assertEqual(int(row["previous_numerator"]), 8)
            self.assertEqual(int(row["new_numerator"]), 12)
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
