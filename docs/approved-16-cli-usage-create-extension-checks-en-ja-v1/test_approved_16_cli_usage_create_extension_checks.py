import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "approved-16-cli-usage-create-extension-checks-en-ja.json"
MD_PATH = BASE_DIR / "APPROVED-16-CLI-USAGE-CREATE-EXTENSION-CHECKS-EN-JA.md"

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
    "{{CLI_VERSION}}",
    "{{PG_MAJOR}}",
    "{{STAGING_DIR}}",
    "{{CONFIRMED_PG_MAJORS}}",
    "{{CONFIRMED_PACKAGE_VERSION}}",
    "{{RELEASE_DATE_UTC}}",
    "{{RELEASE_TAG_URL}}",
    "{{ASSET_SHA256_TABLE}}",
    "{{CLI_GUIDE_URL}}",
]

REQUIRED_LANG_FIELDS = [
    "cliUsageNote",
    "preCreateCheck",
    "enableStep",
    "postCreateCheck",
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


class TestApproved16CliUsageCreateExtensionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_raw = JSON_PATH.read_text(encoding="utf-8")

    def test_draft_guards_and_exact_16_extensions(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertIs(self.data["unpublished"], True)
        self.assertIs(self.data["published"], False)
        for guard_name, value in self.data["guards"].items():
            self.assertIs(value, False, f"Guard {guard_name} must be False")
        self.assertIn("#1947", self.data["referencesNoDuplication"])
        self.assertEqual(list(self.data["extensions"].keys()), EXPECTED_EXTENSIONS)

    def test_shared_flow_and_16_en_ja_coverage_and_placeholders(self):
        for lang in ("en", "ja"):
            flow = self.data["sharedCliFlow"][lang]
            self.assertTrue(flow["summary"].strip())
            self.assertEqual(len(flow["steps"]), 4)
            joined = " ".join(flow["steps"])
            for subcmd in ("pgextwin list", "pgextwin download", "pgextwin verify", "pgextwin install", "--apply"):
                self.assertIn(subcmd, joined)

        self.assertEqual(self.data["placeholders"], EXPECTED_PLACEHOLDERS)
        for ph in EXPECTED_PLACEHOLDERS:
            self.assertIn(ph, self.json_raw, f"Placeholder {ph} must be used in JSON")
            self.assertIn(ph, self.md_text, f"Placeholder {ph} must be documented in MD")

        for ext_name, entry in self.data["extensions"].items():
            self.assertIn("pgextwin download", entry["cliCommand"], ext_name)
            for lang in ("en", "ja"):
                for field in REQUIRED_LANG_FIELDS:
                    val = entry[lang][field]
                    self.assertIsInstance(val, str)
                    self.assertGreater(len(val.strip()), 15, f"{ext_name}.{lang}.{field} too short")

    def test_mandatory_constraints_reflected(self):
        exts = self.data["extensions"]

        statsinfo = exts["pg_statsinfo"]
        self.assertIs(statsinfo["usesCreateExtension"], False)
        self.assertIs(statsinfo["requiresSharedPreloadLibraries"], True)
        self.assertIn("PG18", statsinfo["supportedPgMajors"])
        self.assertIn("shared_preload_libraries", statsinfo["en"]["enableStep"])
        self.assertIn("share/contrib/", statsinfo["en"]["enableStep"])
        self.assertIn("CREATE EXTENSION 非使用", statsinfo["ja"]["enableStep"])

        tokenizer = exts["pg_tokenizer"]
        self.assertIs(tokenizer["usesCreateExtension"], True)
        self.assertIs(tokenizer["requiresSharedPreloadLibraries"], True)
        self.assertIn("PG15-18", tokenizer["supportedPgMajors"])
        self.assertIn("PG15–18", tokenizer["ja"]["cliUsageNote"])

        vectorscale = exts["vectorscale"]
        self.assertIn("THIRD_PARTY_NOTICES.txt", vectorscale["en"]["cliUsageNote"])
        self.assertIn("THIRD_PARTY_NOTICES.txt", vectorscale["ja"]["cliUsageNote"])
        self.assertIn("pgvector", vectorscale["en"]["preCreateCheck"])

        parquet = exts["pg_parquet"]
        self.assertIn("THIRD-PARTY-NOTICES.md", parquet["en"]["cliUsageNote"])
        self.assertIn("THIRD-PARTY-NOTICES.md", parquet["ja"]["cliUsageNote"])

        uuidv7 = exts["pg_uuidv7"]
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", uuidv7["en"]["cliUsageNote"])
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", uuidv7["ja"]["cliUsageNote"])

        odbc = exts["odbc_fdw"]
        self.assertIn("ShutenOishi/odbc_fdw", odbc["en"]["cliUsageNote"])
        self.assertIn("64-bit", odbc["ja"]["preCreateCheck"])

    def test_public_copy_safety(self):
        combined = self.json_raw + "\n" + self.md_text
        for pattern in FORBIDDEN_PUBLIC_PATTERNS:
            self.assertIsNone(
                re.search(pattern, combined, re.IGNORECASE),
                f"Forbidden public-safety pattern matched: {pattern}",
            )


if __name__ == "__main__":
    unittest.main()
