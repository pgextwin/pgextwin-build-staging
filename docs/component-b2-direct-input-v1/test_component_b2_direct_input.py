import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_JSON = PACK_DIR / "component-b2-direct-input.json"
DOC_MD = PACK_DIR / "COMPONENT-B2-DIRECT-INPUT.md"

PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_WORD_RE = re.compile(r"hold\s*48", re.IGNORECASE)
EXPECTED_EXTS = ["redis_fdw", "pg_clickhouse", "tds_fdw", "mongo_fdw", "mysql_fdw"]


class TestComponentB2DirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        cls.md = DOC_MD.read_text(encoding="utf-8")

    def test_exact_5_b2_items_and_non_mutation_flags(self):
        self.assertFalse(self.data["sent"])
        self.assertFalse(self.data["approved"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["dispatched"])
        items = self.data["b2_items"]
        self.assertEqual(len(items), 5)
        self.assertEqual([it["extension"] for it in items], EXPECTED_EXTS)
        for it in items:
            self.assertEqual(len(it["commit_sha"]), 40)
            self.assertEqual(it["first_slot_pg_major"], 17)
            self.assertIn(it["extension"], self.md)
            self.assertIn(it["tag"], self.md)
            self.assertIn(it["commit_sha"], self.md)

    def test_required_libraries_gpl_openssl_and_group_counts(self):
        gc = self.data["group_counts"]
        self.assertEqual(
            gc["A_technical_product"]
            + gc["B_component_conditions"]
            + gc["C_license_permission"]
            + gc["D_out_of_scope"],
            48,
        )
        for token in (
            "Mongo C Driver",
            "MySQL Connector/C",
            "MariaDB Connector/C",
            "hiredis",
            "FreeTDS",
            "libcurl",
            "GPL-2.0",
            "LGPL-2.1",
            "EDB",
            "OpenSSL",
            "Schannel",
        ):
            self.assertIn(token, self.md)

    def test_zero_placeholders_and_no_forbidden_term(self):
        for path, content in ((DATA_JSON, DATA_JSON.read_text(encoding="utf-8")), (DOC_MD, self.md)):
            self.assertIsNone(PLACEHOLDER_RE.search(content), f"Placeholder in {path.name}")
            self.assertIsNone(FORBIDDEN_WORD_RE.search(content), f"Forbidden term in {path.name}")


if __name__ == "__main__":
    unittest.main()
