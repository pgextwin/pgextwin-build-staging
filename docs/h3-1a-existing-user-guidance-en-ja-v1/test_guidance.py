import json
import unittest
from pathlib import Path

DOC_DIR = Path(__file__).resolve().parent


class H3GuidanceTest(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((DOC_DIR / "guidance.json").read_text(encoding="utf-8"))
        self.readme = (DOC_DIR / "README.md").read_text(encoding="utf-8")

    def test_candidate_flags_and_scope(self):
        self.assertTrue(self.doc["candidateOnly"])
        self.assertFalse(self.doc["formalInclusionApplied"])
        self.assertFalse(self.doc["published"])
        self.assertFalse(self.doc["signaturesCreated"])
        self.assertFalse(self.doc["upstreamSent"])
        self.assertFalse(self.doc["newGatesOrDenominatorsAdded"])
        self.assertEqual(self.doc["ownerDecision"], "1A")
        self.assertEqual(self.doc["extension"], "h3")
        self.assertEqual(self.doc["fromVersion"], "4.2.3")
        self.assertEqual(self.doc["toVersion"], "4.5.0")
        self.assertEqual(self.doc["pgMajors"], [15, 16, 17, 18, 19])
        self.assertEqual(self.doc["slotCount"], 5)

    def test_required_facts_present_in_ja_and_en(self):
        ja = self.doc["notice"]["ja"]["body"]
        en = self.doc["notice"]["en"]["body"]
        for needle in ("4.2.3", "4.5.0", "直接更新", "新規インストール", "再作成", "15〜19", "5枠"):
            self.assertIn(needle, ja)
        for needle in ("4.2.3", "4.5.0", "direct upgrade SQL", "New installations", "recreating the extension", "15–19", "5 slots"):
            self.assertIn(needle, en)
        self.assertIn(ja, self.readme)
        self.assertIn(en, self.readme)

    def test_no_unverified_commands_and_preserves_h3_postgis_note(self):
        all_text = json.dumps(self.doc, ensure_ascii=False) + "\n" + self.readme
        for forbidden in ("DROP EXTENSION", "CASCADE", "ALTER EXTENSION", "pg_dump", "pg_restore"):
            self.assertNotIn(forbidden, all_text)
        lim = self.doc["packageLimitationsCandidate"]
        self.assertTrue(lim["ja"].startswith("h3_postgisは含まれていません（PostGIS依存のため）。"))
        self.assertTrue(lim["en"].startswith("h3_postgis is not included (PostGIS dependency)."))


if __name__ == "__main__":
    unittest.main()
