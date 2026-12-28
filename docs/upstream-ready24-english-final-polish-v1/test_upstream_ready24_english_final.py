import json
from pathlib import Path
import re
import unittest


PACK_DIR = Path(__file__).resolve().parent
JSONL_PATH = PACK_DIR / "upstream-ready24-english-final.jsonl"
COPY_MD_PATH = PACK_DIR / "UPSTREAM-READY24-ENGLISH-FINAL-COPY.md"
README_PATH = PACK_DIR / "README.md"


class TestUpstreamReady24EnglishFinal(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = [
            json.loads(line)
            for line in JSONL_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.by_id = {r["rowId"]: r for r in cls.rows}
        cls.copy_md = COPY_MD_PATH.read_text(encoding="utf-8")
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_exact_24_ready_canonical_ids_and_channel_counts(self) -> None:
        expected_ids = [f"CONTRIBUTION-{i:02d}" for i in range(1, 26) if i != 4]
        self.assertEqual([r["rowId"] for r in self.rows], expected_ids)
        self.assertEqual(len(self.rows), 24)
        self.assertNotIn("CONTRIBUTION-04", self.by_id)

        channels = {}
        for r in self.rows:
            channels[r["channelType"]] = channels.get(r["channelType"], 0) + 1
        self.assertEqual(
            channels,
            {
                "GitHub Issues": 21,
                "GitHub Discussions": 2,
                "GitLab Work Items (Public Issue Tracker)": 1,
            },
        )

    def test_pg_15_18_factual_corrections_and_sql_extension_names(self) -> None:
        pg18_ids = {"CONTRIBUTION-09", "CONTRIBUTION-13", "CONTRIBUTION-18"}
        for rid, r in self.by_id.items():
            if rid in pg18_ids:
                self.assertEqual(r["pgMajorsVerified"], [15, 16, 17, 18])
                self.assertIn("PostgreSQL 15-18", r["subjectEn"])
                self.assertIn("PostgreSQL 15-18", r["bodyEn"])
                self.assertNotIn("PostgreSQL 15-19", r["subjectEn"])
                self.assertNotIn("PostgreSQL 15-19", r["bodyEn"])
            else:
                self.assertEqual(r["pgMajorsVerified"], [15, 16, 17, 18, 19])
                self.assertIn("PostgreSQL 15-19", r["subjectEn"])
                self.assertIn("PostgreSQL 15-19", r["bodyEn"])

        expected_sql = {
            "CONTRIBUTION-05": "roaringbitmap",
            "CONTRIBUTION-21": "powa",
            "CONTRIBUTION-22": "http",
            "CONTRIBUTION-25": "anon",
        }
        for rid, sql_name in expected_sql.items():
            r = self.by_id[rid]
            self.assertEqual(r["sqlExtensionName"], sql_name)
            self.assertIn(f"({sql_name})", r["subjectEn"])
            self.assertIn(f"`{sql_name}`", r["bodyEn"])

    def test_zero_placeholders_zero_leaks_and_consistent_english_style(self) -> None:
        forbidden = re.compile(
            r"\{\{|\}\}|\bTBD\b|\bTODO\b|staging|clean-candidate|wording/attribution",
            re.IGNORECASE,
        )
        for r in self.rows:
            combined = r["subjectEn"] + "\n" + r["bodyEn"]
            self.assertIsNone(
                forbidden.search(combined),
                f"Forbidden placeholder or unpolished token in {r['rowId']}",
            )
            self.assertIn("https://pgextwin.github.io/catalog/", r["bodyEn"])
            self.assertIn("https://github.com/pgextwin/catalog", r["bodyEn"])
            self.assertIn("strictly an informational notice", r["bodyEn"])
            self.assertIn("wording or attribution", r["bodyEn"])
            self.assertTrue(r["destinationUrl"].startswith("https://"))
            self.assertIn(r["rowId"], self.copy_md)

    def test_all_24_polished_and_zero_approved_or_sent(self) -> None:
        for r in self.rows:
            self.assertTrue(r["polished"])
            self.assertFalse(r["approved"])
            self.assertFalse(r["sent"])
        self.assertIn("0/24 → 24/24", self.readme)
        self.assertIn("上流承認 `0/79`・実送信 `0/79`", self.readme)


if __name__ == "__main__":
    unittest.main()
