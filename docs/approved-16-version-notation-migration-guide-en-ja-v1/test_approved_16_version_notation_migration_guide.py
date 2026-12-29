import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "approved-16-version-notation-migration-guide-en-ja.json"
MD_PATH = BASE_DIR / "APPROVED-16-VERSION-NOTATION-MIGRATION-GUIDE-EN-JA.md"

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

EXPECTED_PLACEHOLDERS = [
    "{{UPSTREAM_VERSION}}",
    "{{CONFIRMED_PG_MAJORS}}",
    "{{CONFIRMED_PACKAGE_TAG}}",
    "{{PREVIOUS_PACKAGE_TAG}}",
    "{{RELEASE_DATE_UTC}}",
    "{{RELEASE_TAG_URL}}",
    "{{ASSET_SHA256_TABLE}}",
    "{{MIGRATION_NOTES_URL}}",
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
]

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


class TestApproved16VersionNotationMigrationGuide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_raw)

    def test_draft_guards_refs_and_exact_16(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for name, val in self.data["guards"].items():
            self.assertIs(val, False, f"Guard {name} must be False")
        self.assertEqual(self.data["referencesNoDuplication"], REQUIRED_REFS)
        self.assertEqual(list(self.data["extensions"].keys()), EXPECTED_EXTENSIONS)

    def test_version_rules_and_en_ja_coverage(self):
        policy = self.data["versioningPolicy"]
        self.assertEqual(policy["newExtensionsInitialRevision"], "windows.1")
        self.assertEqual(policy["newExtensionsCount"], 15)
        self.assertEqual(policy["updatedExtensionsInitialRevision"], "windows.2")
        self.assertEqual(policy["updatedExtensionsCount"], 1)
        self.assertEqual(policy["vectorscaleExcludedInitialRevisions"], ["windows.2", "windows.3"])

        new_count = 0
        update_count = 0
        for ext_name, entry in self.data["extensions"].items():
            if ext_name == "odbc_fdw":
                self.assertEqual(entry["inclusionType"], "update")
                self.assertEqual(entry["initialPublicWindowsRevision"], "windows.2")
                self.assertIn("windows.2", entry["versionPattern"])
                update_count += 1
            else:
                self.assertEqual(entry["inclusionType"], "new")
                self.assertEqual(entry["initialPublicWindowsRevision"], "windows.1")
                self.assertIn("windows.1", entry["versionPattern"])
                new_count += 1

            for lang in ("en", "ja"):
                for field in ("versionNotation", "migrationGuide", "upgradeRollbackRule"):
                    self.assertGreater(len(entry[lang][field].strip()), 15, f"{ext_name}.{lang}.{field}")

        self.assertEqual(new_count, 15)
        self.assertEqual(update_count, 1)

    def test_mandatory_constraints_and_placeholders(self):
        self.assertEqual(self.data["placeholders"], EXPECTED_PLACEHOLDERS)
        for ph in EXPECTED_PLACEHOLDERS:
            self.assertIn(ph, self.json_raw, ph)
            self.assertIn(ph, self.md_text, ph)

        exts = self.data["extensions"]
        # vectorscale
        vs = exts["vectorscale"]
        self.assertEqual(vs["excludedInitialRevisions"], ["windows.2", "windows.3"])
        self.assertIn("THIRD_PARTY_NOTICES.txt", vs["en"]["versionNotation"])
        self.assertIn("THIRD_PARTY_NOTICES.txt", vs["ja"]["versionNotation"])
        # pg_statsinfo
        si = exts["pg_statsinfo"]
        self.assertIn("PG18", si["supportedPgMajors"])
        self.assertIn("PG18", si["ja"]["versionNotation"])
        # pg_tokenizer
        tk = exts["pg_tokenizer"]
        self.assertIn("PG15-18", tk["supportedPgMajors"])
        self.assertIn("PG15–18", tk["ja"]["versionNotation"])
        # pg_parquet
        pq = exts["pg_parquet"]
        self.assertIn("THIRD-PARTY-NOTICES.md", pq["en"]["versionNotation"])
        self.assertIn("THIRD-PARTY-NOTICES.md", pq["ja"]["versionNotation"])
        # pg_uuidv7
        uv = exts["pg_uuidv7"]
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", uv["en"]["versionNotation"])
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", uv["ja"]["versionNotation"])
        # odbc_fdw
        od = exts["odbc_fdw"]
        self.assertIn("ShutenOishi/odbc_fdw", od["en"]["versionNotation"])
        self.assertIn("CartoDB/odbc_fdw", od["ja"]["versionNotation"])

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(re.search(pattern, combined, re.IGNORECASE), pattern)


if __name__ == "__main__":
    unittest.main()
