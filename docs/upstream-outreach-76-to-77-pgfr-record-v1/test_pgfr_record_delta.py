import csv
import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "pgfr-record-direct-input.json"
CSV_PATH = BASE_DIR / "pgfr-record-direct-input.csv"
README_PATH = BASE_DIR / "README.md"

PRIOR_COVERED_EXTENSIONS = {
    "file_textarray_fdw",
    "sslutils",
    "pgroonga",
    "semver",
    "pldebugger",
    "hypopg",
    "pg_cron",
    "pg_partman",
    "pgaudit",
    "orafce",
    "pg_hint_plan",
    "wal2json",
    "pgmq",
    "vector",
    "pg_ivm",
    "pg_bigm",
    "pgtap",
    "pg_wait_sampling",
    "pg_profile",
    "pg_permissions",
    "pg_track_settings",
    "pgbouncer_fdw",
    "tdigest",
    "pg_statviz",
    "pg_dbms_metadata",
    "pgfaceting",
    "pg_textsearch",
    "timeseries",
    "index_advisor",
    "pgfr_analyze",
    "pg_incremental",
    "credcheck",
    "pg_tle",
    "duckdb_fdw",
    "http",
    "rum",
    "pg_qualstats",
    "pg_store_plans",
    "pg_variables",
    "pg_squeeze",
    "pg_repack",
    "plpgsql_check",
    "pg_stat_monitor",
    "pglogical",
    "pgq",
    "wrappers",
    "roaringbitmap",
    "set_user",
    "pg_show_plans",
    "pg_failover_slots",
    "powa",
    "system_stats",
    "timescaledb",
}

FORBIDDEN_SUBSTRINGS = [
    "OWNER_PRIVATE_EVIDENCE_STORE",
    "bbcb6e440e",
    "9cad39bc0e",
    "candidate/final-296-v1",
    "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
    "1717da22",
]

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class TestPgfrRecordOutreachDelta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_progress_and_governance(self):
        prog = self.data["progress"]
        self.assertEqual(prog["denominator"], 79)
        self.assertEqual(prog["previousNumerator"], 76)
        self.assertEqual(prog["newNumerator"], 77)
        self.assertEqual(prog["delta"], 1)
        self.assertTrue(self.data["headIndependent"])

        gov = self.data["governance"]
        self.assertTrue(gov["publicPrimarySourcesOnly"])
        self.assertTrue(gov["draftPrOnly"])
        self.assertFalse(gov["actualUpstreamSendPerformed"])
        self.assertFalse(gov["formalInclusionOrPublicationPerformed"])
        self.assertFalse(gov["signingOrMergePerformed"])
        self.assertFalse(gov["notice930Resumed"])
        self.assertFalse(gov["bridgeTouched"])
        self.assertFalse(gov["privateMasterTranscribed"])
        self.assertFalse(gov["personalEmailPublished"])

    def test_02_item_validity_and_disjoint_from_pr960_to_pr1059(self):
        items = self.data["items"]
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["extensionName"], "pgfr_record")
        self.assertNotIn(item["extensionName"], PRIOR_COVERED_EXTENSIONS)
        self.assertEqual(
            item["upstreamRepository"], "neptunestation-com/pg_flight_recorder"
        )
        self.assertEqual(item["pinnedVersion"], "2.32.1")
        self.assertEqual(item["pinnedRef"], "v2.32.1")
        self.assertEqual(
            item["pinnedCommit"], "9510407846835cf38152fc5abc93485c006aeb9d"
        )
        self.assertEqual(item["postgresqlMajors"], [15, 16, 17, 18])
        self.assertEqual(
            item["exactRowIdStatus"], "UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED"
        )
        self.assertEqual(item["draftOutreach"]["status"], "DRAFT_NOT_SENT")
        self.assertFalse(self.data["overlapCheck"]["duplicateFound"])
        self.assertGreaterEqual(len(item["primarySourceUrls"]), 6)
        self.assertGreaterEqual(len(item["unconfirmedItems"]), 3)

    def test_03_csv_json_parity(self):
        self.assertEqual(len(self.csv_rows), 1)
        row = self.csv_rows[0]
        item = self.data["items"][0]
        self.assertEqual(row["item_id"], item["itemId"])
        self.assertEqual(row["extension_name"], item["extensionName"])
        self.assertEqual(row["upstream_repository"], item["upstreamRepository"])
        self.assertEqual(row["pinned_version"], item["pinnedVersion"])
        self.assertEqual(row["pinned_commit"], item["pinnedCommit"])
        self.assertEqual(row["exact_row_id_status"], item["exactRowIdStatus"])
        self.assertEqual(
            row["primary_contact_channel"], item["primaryContactChannel"]["url"]
        )
        self.assertEqual(int(row["previous_numerator"]), 76)
        self.assertEqual(int(row["new_numerator"]), 77)
        self.assertEqual(int(row["denominator"]), 79)

    def test_04_no_private_master_leak_no_email_and_head_independent(self):
        for path in (JSON_PATH, CSV_PATH, README_PATH):
            text = path.read_text(encoding="utf-8")
            for forbidden in FORBIDDEN_SUBSTRINGS:
                self.assertNotIn(forbidden, text, f"Forbidden token in {path.name}")
            self.assertIsNone(
                EMAIL_PATTERN.search(text), f"Email address found in {path.name}"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
