import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "APPROVED-16-CATALOG-FAQ-TROUBLESHOOTING-EN-JA.md"
JSON_PATH = BASE_DIR / "approved-16-catalog-faq-troubleshooting-en-ja.json"
EXPECTED_16 = (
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
)


class TestApproved16CatalogFaqTroubleshooting(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_draft_guards_and_exact_16_extensions(self) -> None:
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(self.data["unpublished"])
        self.assertFalse(self.data["published"])
        for key in (
            "published",
            "formalInclusion",
            "formalPublication",
            "signed",
            "mergeExecuted",
            "dispatchExecuted",
            "upstreamContactExecuted",
        ):
            self.assertFalse(self.data["flags"][key], f"Expected {key}=False")
        self.assertEqual(tuple(self.data["extensions"].keys()), EXPECTED_16)

    def test_all_16_have_4_en_ja_sections_and_placeholders(self) -> None:
        fields = (
            "preInstallChecks_en",
            "preInstallChecks_ja",
            "createExtensionChecks_en",
            "createExtensionChecks_ja",
            "dependenciesAndConstraints_en",
            "dependenciesAndConstraints_ja",
            "troubleshootingAndRollback_en",
            "troubleshootingAndRollback_ja",
        )
        for ext, entry in self.data["extensions"].items():
            self.assertIn(ext, self.md)
            for field in fields:
                self.assertTrue(entry[field].strip(), f"Empty {ext}.{field}")
            self.assertIn("{{CONFIRMED_PG_MAJORS}}", entry["preInstallChecks_en"])
            self.assertIn("{{CONFIRMED_PACKAGE_VERSION}}", entry["preInstallChecks_ja"])
            self.assertIn("roll back", entry["troubleshootingAndRollback_en"].lower())
            self.assertIn("切り戻し", entry["troubleshootingAndRollback_ja"])

    def test_mandatory_constraints_reflected(self) -> None:
        exts = self.data["extensions"]
        self.assertIn("PG18 single-slot lead", exts["pg_statsinfo"]["dependenciesAndConstraints_en"])
        self.assertIn("PG18 単枠先行", exts["pg_statsinfo"]["dependenciesAndConstraints_ja"])
        self.assertIn("CREATE EXTENSION` is **not** used", exts["pg_statsinfo"]["createExtensionChecks_en"])
        self.assertIn("PG15–18", exts["pg_tokenizer"]["dependenciesAndConstraints_en"])
        self.assertIn("PG15–18", exts["pg_tokenizer"]["dependenciesAndConstraints_ja"])
        self.assertIn("THIRD_PARTY_NOTICES.txt", exts["vectorscale"]["dependenciesAndConstraints_en"])
        self.assertIn("恒久集約 NOTICE", exts["vectorscale"]["dependenciesAndConstraints_ja"])
        self.assertIn("THIRD-PARTY-NOTICES.md", exts["pg_parquet"]["dependenciesAndConstraints_en"])
        self.assertIn("再配布 NOTICE", exts["pg_parquet"]["dependenciesAndConstraints_ja"])
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", exts["pg_uuidv7"]["dependenciesAndConstraints_en"])
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", exts["pg_uuidv7"]["dependenciesAndConstraints_ja"])

    def test_public_copy_safety(self) -> None:
        forbidden = [
            r"\bstaging\b",
            r"\bcandidate\b",
            r"\brehearsal\b",
            r"\bprobe\b",
            r"pgextwin-build-staging",
            r"has been published",
            r"is now published",
            r"正式公開済み",
            r"正式収録済み",
            r"公開しました",
            r"収録しました",
        ]
        texts = [self.data["sharedPreInstallBaseline"]["en"], self.data["sharedPreInstallBaseline"]["ja"]]
        for entry in self.data["extensions"].values():
            for k in (
                "preInstallChecks_en",
                "preInstallChecks_ja",
                "createExtensionChecks_en",
                "createExtensionChecks_ja",
                "dependenciesAndConstraints_en",
                "dependenciesAndConstraints_ja",
                "troubleshootingAndRollback_en",
                "troubleshootingAndRollback_ja",
            ):
                texts.append(entry[k])
        for text in texts:
            for pat in forbidden:
                self.assertIsNone(re.search(pat, text, flags=re.IGNORECASE), f"Forbidden {pat!r} in {text!r}")


if __name__ == "__main__":
    unittest.main()
