import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "approved-16-release-notes-draft-en-ja.json"
MD_PATH = BASE_DIR / "APPROVED-16-RELEASE-NOTES-DRAFT-EN-JA.md"

EXPECTED_EXTENSIONS = [
    "pg_stat_kcache",
    "pg_uuidv7",
    "pg_similarity",
    "pg_jieba",
    "zhparser",
    "vectorscale",
    "icu_ext",
    "hll",
    "pg_hashids",
    "sqlite_fdw",
    "pg_graphql",
    "pg_jsonschema",
    "pg_statsinfo",
    "pg_tokenizer",
    "pg_parquet",
    "odbc_fdw",
]

REQUIRED_REFS = [
    "#1935",
    "#1937",
    "#1938",
    "#1942",
    "#1943",
    "#1944",
    "#1946",
    "#1947",
    "#1948",
    "#1949",
]

EXPECTED_PLACEHOLDERS = [
    "{{UPSTREAM_VERSION}}",
    "{{CONFIRMED_PG_MAJORS}}",
    "{{CONFIRMED_PACKAGE_TAG}}",
    "{{PREVIOUS_PACKAGE_TAG}}",
    "{{RELEASE_DATE_UTC}}",
    "{{RELEASE_TAG_URL}}",
    "{{ASSET_SHA256_TABLE}}",
    "{{CATALOG_DETAIL_URL_EN}}",
    "{{CATALOG_DETAIL_URL_JA}}",
    "{{CLI_GUIDE_URL}}",
    "{{UPSTREAM_REPO_URL}}",
]

REQUIRED_TEXT_FIELDS = [
    "heading",
    "overview",
    "targetPostgreSql",
    "installMethodRef",
    "constraintsAndNotices",
    "knownLimitations",
]

REQUIRED_LINK_KEYS = ["releaseTag", "sha256Table", "catalogDetail", "upstream"]

FORBIDDEN_PUBLIC_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (RSA|EC|OPENSSH|PRIVATE) KEY",
    r"/working_dir/",
    r"/tmp/wt_",
    r"Hidenori",
    r"大石秀典",
    r"\bMuse\b",
    r"Geminiアプリ",
    r"HOLD-LIVE",
]


class TestApproved16ReleaseNotesDraft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_guards_counts_and_refs(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")
        self.assertEqual(self.data["counts"]["extensions"], 16)
        self.assertEqual(self.data["counts"]["languages"], 2)
        self.assertEqual(self.data["counts"]["releaseNoteDrafts"], 32)
        self.assertEqual(self.data["counts"]["newExtensions"], 15)
        self.assertEqual(self.data["counts"]["updatedExtensions"], 1)
        self.assertEqual(self.data["referencesNoDuplication"], REQUIRED_REFS)
        self.assertEqual(list(self.data["extensions"].keys()), EXPECTED_EXTENSIONS)

    def test_32_en_ja_drafts_and_version_rules(self):
        draft_count = 0
        for ext_name, entry in self.data["extensions"].items():
            if ext_name == "odbc_fdw":
                self.assertEqual(entry["inclusionType"], "update")
                self.assertEqual(entry["initialPublicWindowsRevision"], "windows.2")
                self.assertIn("windows.2", entry["versionTagPattern"])
            else:
                self.assertEqual(entry["inclusionType"], "new")
                self.assertEqual(entry["initialPublicWindowsRevision"], "windows.1")
                self.assertIn("windows.1", entry["versionTagPattern"])

            for lang in ("en", "ja"):
                draft = entry[lang]
                for field in REQUIRED_TEXT_FIELDS:
                    self.assertGreater(len(draft[field].strip()), 10, f"{ext_name}.{lang}.{field}")
                for lk in REQUIRED_LINK_KEYS:
                    self.assertTrue(draft["relatedLinks"][lk].startswith("{{"), f"{ext_name}.{lang}.relatedLinks.{lk}")
                draft_count += 1

        self.assertEqual(draft_count, 32)

    def test_mandatory_constraints_and_placeholders(self):
        self.assertEqual(self.data["placeholders"], EXPECTED_PLACEHOLDERS)
        for ph in EXPECTED_PLACEHOLDERS:
            self.assertIn(ph, self.json_raw, ph)
            self.assertIn(ph, self.md_text, ph)

        exts = self.data["extensions"]
        # vectorscale
        vs = exts["vectorscale"]
        self.assertEqual(vs["excludedInitialRevisions"], ["windows.2", "windows.3"])
        self.assertIn("THIRD_PARTY_NOTICES.txt", vs["en"]["constraintsAndNotices"])
        self.assertIn("THIRD_PARTY_NOTICES.txt", vs["ja"]["constraintsAndNotices"])
        # pg_statsinfo
        si = exts["pg_statsinfo"]
        self.assertIn("PG18", si["en"]["targetPostgreSql"])
        self.assertIn("do NOT use CREATE EXTENSION", si["en"]["installMethodRef"])
        self.assertIn("share/contrib/", si["ja"]["installMethodRef"])
        self.assertIn("CREATE EXTENSION は非使用", si["ja"]["installMethodRef"])
        # pg_tokenizer
        tk = exts["pg_tokenizer"]
        self.assertIn("PG15-18", tk["en"]["targetPostgreSql"])
        self.assertIn("PG15–18", tk["ja"]["targetPostgreSql"])
        # pg_parquet
        pq = exts["pg_parquet"]
        self.assertIn("THIRD-PARTY-NOTICES.md", pq["en"]["constraintsAndNotices"])
        self.assertIn("THIRD-PARTY-NOTICES.md", pq["ja"]["constraintsAndNotices"])
        # pg_uuidv7
        uv = exts["pg_uuidv7"]
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", uv["en"]["constraintsAndNotices"])
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", uv["ja"]["constraintsAndNotices"])
        # odbc_fdw
        od = exts["odbc_fdw"]
        self.assertIn("ShutenOishi/odbc_fdw", od["en"]["overview"])
        self.assertIn("CartoDB/odbc_fdw", od["ja"]["overview"])

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
