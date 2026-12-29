import json
import pathlib
import re
import unittest

BASE = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE / "odbc-fdw-v0-5-2-3-windows-2-release-notes.json"
MD_PATH = BASE / "ODBC-FDW-V0-5-2-3-WINDOWS-2-RELEASE-NOTES.md"


class TestOdbcFdwReleaseNotes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_metadata_and_facts_exact(self):
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["formallyPublished"])
        self.assertEqual(self.data["extension"], "odbc_fdw")
        self.assertEqual(self.data["releaseTag"], "odbc_fdw/v0.5.2.3-windows.2")
        self.assertEqual(self.data["version"], "0.5.2.3")
        self.assertEqual(self.data["sqlDefaultVersion"], "0.5.2")
        self.assertEqual(self.data["pgMajors"], [15, 16, 17, 18, 19])
        self.assertEqual(self.data["parentProgressUnchanged"]["odbc_fdw_formal_update"], "0/1")

        sw = self.data["sourceSwitch"]
        self.assertEqual(sw["fromRepo"], "CartoDB/odbc_fdw")
        self.assertEqual(sw["toRepo"], "ShutenOishi/odbc_fdw")
        self.assertEqual(sw["toCommit"], "626e73e9fa01b502ab18effa345309e89fd1217f")
        self.assertEqual(sw["licenseSha256Unchanged"], "faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4")

    def test_pre_publication_draft_markers_and_no_premature_publish(self):
        en = self.data["releaseNotes"]["en"]
        ja = self.data["releaseNotes"]["ja"]
        self.assertIn("[Draft]", en["title"])
        self.assertIn("[DRAFT", en["body"])
        self.assertIn("【ドラフト】", ja["title"])
        self.assertIn("【ドラフト", ja["body"])

        premature = re.compile(r"(正式公開済み|公開済み|is now published|now available for download|already published)", re.IGNORECASE)
        no_staging_leak = re.compile(r"(staging|#18\d\d|#19\d\d|52308418807)", re.IGNORECASE)
        for txt in (en["title"], en["body"], ja["title"], ja["body"]):
            self.assertIsNone(premature.search(txt), f"Premature publish claim in: {txt[:80]}")
            self.assertIsNone(no_staging_leak.search(txt), f"Internal staging ref leaked in: {txt[:80]}")

        for ph in self.data["prePublishPlaceholders"]:
            self.assertIn(ph, en["body"])
            self.assertIn(ph, ja["body"])

    def test_public_safety_zero_hits(self):
        forbidden = re.compile(
            r"(ghp_|github_pat_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|/working_dir/|HOLD-LIVE|TBD|FIXME|\[Insert)",
            re.IGNORECASE,
        )
        for p in (JSON_PATH, MD_PATH):
            self.assertIsNone(forbidden.search(p.read_text(encoding="utf-8")), f"Safety hit in {p.name}")


if __name__ == "__main__":
    unittest.main()
