import json
from pathlib import Path
import unittest


PACK_DIR = Path(__file__).resolve().parent
JSONL_PATH = PACK_DIR / "upstream-defer1-watch6-english-final.jsonl"
COPY_MD_PATH = PACK_DIR / "UPSTREAM-DEFER1-WATCH6-ENGLISH-FINAL-COPY.md"
README_PATH = PACK_DIR / "README.md"


class TestUpstreamDefer1Watch6EnglishFinal(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = [
            json.loads(line)
            for line in JSONL_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.by_id = {r["canonicalId"]: r for r in cls.rows}
        cls.copy_md = COPY_MD_PATH.read_text(encoding="utf-8")
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_exact_7_items_breakdown_and_no_overlap_with_ready24(self) -> None:
        self.assertEqual(len(self.rows), 7)
        ready24_ids = {f"CONTRIBUTION-{i:02d}" for i in range(1, 26) if i != 4}
        for r in self.rows:
            self.assertNotIn(r["canonicalId"], ready24_ids)

        categories = {}
        for r in self.rows:
            categories[r["category"]] = categories.get(r["category"], 0) + 1
        self.assertEqual(
            categories,
            {
                "defer": 1,
                "watch_public_pool": 4,
                "watch_non_public": 2,
            },
        )
        self.assertIn("CONTRIBUTION-04", self.by_id)
        self.assertIn("PERMISSION-20", self.by_id)
        self.assertIn("PERMISSION-24", self.by_id)

    def test_cb69dec7_facts_and_explicit_placeholders(self) -> None:
        c04 = self.by_id["CONTRIBUTION-04"]
        self.assertEqual(c04["sqlExtensionName"], "odbc_fdw")
        self.assertIn("PostgreSQL 15-19", c04["subjectEn"])
        self.assertIn("{{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}", c04["bodyEn"])

        w1 = self.by_id["PUBLIC-WATCH-01"]
        self.assertEqual(w1["destinationUrl"], "https://github.com/EnterpriseDB/sslutils/issues/25")
        self.assertIn("on hold", w1["bodyEn"])
        self.assertNotIn("holiday", w1["bodyEn"].lower())

        w2 = self.by_id["PUBLIC-WATCH-02"]
        self.assertEqual(w2["sqlExtensionName"], "file_textarray_fdw")
        self.assertEqual(w2["destinationUrl"], "https://github.com/adunstan/file_text_array_fdw/issues/6")
        self.assertIn("file_textarray_fdw", w2["bodyEn"])

        w3 = self.by_id["PUBLIC-WATCH-03"]
        self.assertEqual(w3["destinationUrl"], "https://github.com/pgroonga/pgroonga/issues/1078")
        self.assertIn("{{PGROONGA_NEXT_VERSION}}", w3["bodyEn"])
        self.assertNotIn("<NEXT_VERSION>", w3["bodyEn"])

        w4 = self.by_id["PUBLIC-WATCH-04"]
        self.assertEqual(w4["sqlExtensionName"], "semver")
        self.assertEqual(w4["destinationUrl"], "https://github.com/theory/pg-semver/pull/82")
        self.assertIn("on hold", w4["bodyEn"])

    def test_non_public_watch_items_masked_and_no_raw_draft_artifacts(self) -> None:
        for pid in ("PERMISSION-20", "PERMISSION-24"):
            r = self.by_id[pid]
            self.assertEqual(r["upstreamProject"], "PRIVATE_MASTER_MASKED")
            self.assertEqual(r["sendEligibility"], "WATCH_ONLY_NO_NEW_CONTACT")
            self.assertIn("{{PRIVATE_MASTER_UPSTREAM_PROJECT}}", r["bodyEn"])
            self.assertIn("{{PRIVATE_MASTER_SQL_EXTENSION}}", r["bodyEn"])
            self.assertNotIn("想定件名", r["bodyEn"])
            self.assertNotIn("本文下書き", r["bodyEn"])

        for r in self.rows:
            self.assertTrue(r["doNotSendByDefault"])
            self.assertNotIn("clean-candidate", r["bodyEn"])
            self.assertNotIn("staging", r["bodyEn"])

    def test_all_7_polished_and_zero_approved_or_sent(self) -> None:
        for r in self.rows:
            self.assertTrue(r["polished"])
            self.assertFalse(r["approved"])
            self.assertFalse(r["sent"])
        self.assertIn("0/7 → 7/7", self.readme)
        self.assertIn("上流承認 `0/79`・実送信 `0/79`", self.readme)
        self.assertIn("CONTRIBUTION-04", self.copy_md)
        self.assertIn("PERMISSION-20", self.copy_md)
        self.assertIn("PERMISSION-24", self.copy_md)


if __name__ == "__main__":
    unittest.main()
