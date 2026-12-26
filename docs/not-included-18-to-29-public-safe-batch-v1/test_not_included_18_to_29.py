import csv
import json
import pathlib
import re
import unittest

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "not-included-18-to-29-direct-input.json"
CSV_PATH = PACK_DIR / "not-included-18-to-29-direct-input.csv"
README_PATH = PACK_DIR / "README.md"

EXPECTED_IDS = [
    "semver",
    "pg_uuidv7",
    "hll",
    "periods",
    "sslutils",
    "file_textarray_fdw",
    "plpgsql_sec",
    "documentdb",
    "pg_similarity",
    "pgsodium",
    "vectors",
]

FORBIDDEN_STRINGS = [
    "OWNER_PRIVATE_EVIDENCE_STORE",
    "bbcb6e440e",
    "9cad39bc0e",
    "candidate/final-296-v1",
    "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
    "1717da22",
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class TestNotIncluded18To29Batch(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_01_progress_and_governance(self):
        prog = self.data["progress"]
        self.assertEqual(prog["denominator"], 29)
        self.assertEqual(prog["previousLiveDisplayNumerator"], 18)
        self.assertEqual(prog["newBatchCount"], 11)
        self.assertEqual(prog["newNumerator"], 29)
        self.assertEqual(prog["remainingAfterBatch"], 0)
        self.assertEqual(prog["numeratorTransition"], "18/29 -> 29/29 (+11)")

        gov = self.data["governance"]
        self.assertTrue(gov["publicPrimarySourcesOnly"])
        self.assertFalse(gov["privateMasterTranscribed"])
        self.assertFalse(gov["formalCatalogInclusion"])
        self.assertFalse(gov["publicationOrSigning"])
        self.assertFalse(gov["mergedOrReady"])
        self.assertFalse(gov["upstreamActualSend"])
        self.assertFalse(gov["noticeReadyBatchResumed"])
        self.assertFalse(gov["bridgeIntegrationTouched"])

    def test_02_items_non_overlapping_and_canonical_29_complete(self):
        items = self.data["items"]
        ids = [it["id"] for it in items]
        self.assertEqual(ids, EXPECTED_IDS)
        self.assertEqual(len(set(ids)), 11)

        ov = self.data["overlapCheck"]
        prior_18 = (
            ov["priorLiveCliUnsupported8Ids"]
            + ov["priorPr1016Batch4Ids"]
            + ov["priorPr1065Batch6Ids"]
        )
        self.assertEqual(len(prior_18), 18)
        self.assertEqual(len(set(prior_18)), 18)
        self.assertFalse(set(ids) & set(prior_18))
        self.assertEqual(len(set(prior_18) | set(ids)), 29)
        self.assertFalse(ov["duplicateWithPrior18Found"])

        for it in items:
            self.assertEqual(it["lastReviewed"], "2026-12-27")
            self.assertTrue(it["officialUrl"].startswith("https://"))
            self.assertTrue(it["displayName"]["en"].strip())
            self.assertTrue(it["displayName"]["ja"].strip())
            self.assertTrue(it["reason"]["en"].strip())
            self.assertTrue(it["reason"]["ja"].strip())
            self.assertTrue(it["officialLabel"]["en"].strip())
            self.assertTrue(it["officialLabel"]["ja"].strip())

    def test_03_csv_json_parity(self):
        with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(self.data["items"]))
        for row, it in zip(rows, self.data["items"]):
            self.assertEqual(row["id"], it["id"])
            self.assertEqual(row["displayName_en"], it["displayName"]["en"])
            self.assertEqual(row["displayName_ja"], it["displayName"]["ja"])
            self.assertEqual(row["reason_en"], it["reason"]["en"])
            self.assertEqual(row["reason_ja"], it["reason"]["ja"])
            self.assertEqual(row["lastReviewed"], it["lastReviewed"])
            self.assertEqual(row["officialUrl"], it["officialUrl"])
            self.assertEqual(row["officialLabel_en"], it["officialLabel"]["en"])
            self.assertEqual(row["officialLabel_ja"], it["officialLabel"]["ja"])

    def test_04_no_private_master_leak_and_no_email(self):
        for path in [JSON_PATH, CSV_PATH, README_PATH]:
            text = path.read_text(encoding="utf-8")
            for forbidden in FORBIDDEN_STRINGS:
                self.assertNotIn(forbidden, text, f"Forbidden string in {path.name}")
            self.assertIsNone(EMAIL_RE.search(text), f"Email found in {path.name}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
