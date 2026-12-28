import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_JSON = PACK_DIR / "pg-stat-monitor-destination-candidates.json"
DOC_MD = PACK_DIR / "PG-STAT-MONITOR-DESTINATION-FACTCHECK.md"

PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_LEAK_RE = re.compile(
    r"(private-prep|PRIVATE_MASTER_|CartoDB/odbc_fdw|EnterpriseDB/sslutils|"
    r"file_text_array_fdw|pgroonga/pgroonga|theory/pg-semver|"
    r"PERMISSION-20|PERMISSION-24|CONTRIBUTION-04)",
    re.IGNORECASE,
)


class TestPgStatMonitorDestinationFactcheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        cls.md = DOC_MD.read_text(encoding="utf-8")

    def test_max_3_candidates_ranked_and_http_200(self):
        cands = self.data["candidates"]
        self.assertGreaterEqual(len(cands), 1)
        self.assertLessEqual(len(cands), 3)
        self.assertEqual([c["rank"] for c in cands], [1, 2, 3])
        self.assertTrue(cands[0]["recommended"])
        self.assertFalse(cands[1]["recommended"])
        self.assertFalse(cands[2]["recommended"])
        for c in cands:
            self.assertEqual(c["http_status"], 200)
            self.assertIn(c["url"], self.md)

    def test_repo_facts_and_non_mutation_flags(self):
        meta = self.data["repo_metadata"]
        self.assertFalse(meta["has_discussions_enabled"])
        self.assertTrue(meta["has_issues_enabled"])
        self.assertFalse(meta["archived"])
        self.assertFalse(self.data["english_copy_modified"])
        self.assertFalse(self.data["sent"])
        self.assertFalse(self.data["owner_destination_confirmed"])

        sc = self.data["scope_counts"]
        self.assertEqual(sc["ready_total"] + sc["defer_out_of_scope"] + sc["watch_out_of_scope"] + sc["hold48_out_of_scope"], 79)

    def test_zero_placeholders_and_leaks(self):
        for path, content in ((DATA_JSON, DATA_JSON.read_text(encoding="utf-8")), (DOC_MD, self.md)):
            self.assertIsNone(PLACEHOLDER_RE.search(content), f"Placeholder in {path.name}")
            self.assertIsNone(FORBIDDEN_LEAK_RE.search(content), f"Leak in {path.name}")


if __name__ == "__main__":
    unittest.main()
