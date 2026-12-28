import json
import pathlib
import re
import unittest

BASE = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE / "COMPONENT-B4-DIRECT-INPUT.md"
JSON_PATH = BASE / "component-b4-direct-input.json"
EXPECTED_NAMES = {"pg_graphql", "pg_jsonschema", "vectorscale", "wrappers", "zombodb"}
FORBIDDEN = "hold" + "48"


class TestComponentB4DirectInput(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        self.md = MD_PATH.read_text(encoding="utf-8")

    def test_exact_5_b4_items_and_non_mutation_flags(self):
        exts = self.data["extensions"]
        self.assertEqual(len(exts), 5)
        self.assertEqual({e["name"] for e in exts}, EXPECTED_NAMES)
        flags = self.data["flags"]
        for key in ("sent", "approved", "published", "dispatched"):
            self.assertIs(flags[key], False)
        for e in exts:
            self.assertRegex(e["pinned_commit"], r"^[0-9a-f]{40}$")
            self.assertTrue(e["pinned_tag"])
            self.assertTrue(e["pgrx_version"])
            self.assertTrue(e["supported_pg_versions"])
            self.assertIn(e["name"], self.md)
            self.assertIn(e["pinned_commit"], self.md)

    def test_group_counts_and_zombodb_pg13_15_pin(self):
        self.assertEqual(self.data["group_counts"], {"A": 8, "B": 26, "C": 12, "D": 2, "total": 48})
        zombo = next(e for e in self.data["extensions"] if e["name"] == "zombodb")
        self.assertTrue(zombo["archived"])
        self.assertEqual(zombo["supported_pg_versions"], ["pg13", "pg14", "pg15"])
        self.assertTrue(zombo["owner_decision_needed"])
        self.assertIn("cargo-about", self.md)

    def test_zero_placeholders_and_no_forbidden_term(self):
        for path in (MD_PATH, JSON_PATH):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn(FORBIDDEN, text.lower())
            self.assertIsNone(re.search(r"\[(TBD|TODO|INSERT|XX%)\]", text, re.IGNORECASE))
            self.assertNotIn("TBD", text)
            self.assertNotIn("TODO", text)


if __name__ == "__main__":
    unittest.main()
