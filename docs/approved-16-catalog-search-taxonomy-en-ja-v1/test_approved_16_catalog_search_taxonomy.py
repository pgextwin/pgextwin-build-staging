import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "APPROVED-16-CATALOG-SEARCH-TAXONOMY-EN-JA.md"
JSON_PATH = BASE_DIR / "approved-16-catalog-search-taxonomy-en-ja.json"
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


class TestApproved16CatalogSearchTaxonomy(unittest.TestCase):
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

    def test_cardinality_taxonomy_and_placeholders_for_all_16(self) -> None:
        taxonomy = self.data["categoryTaxonomy"]
        for ext, entry in self.data["extensions"].items():
            self.assertIn(ext, self.md)
            self.assertTrue(8 <= len(entry["keywords_en"]) <= 12, f"{ext} keywords_en count out of 8..12")
            self.assertTrue(8 <= len(entry["keywords_ja"]) <= 12, f"{ext} keywords_ja count out of 8..12")
            self.assertTrue(4 <= len(entry["tags_en"]) <= 6, f"{ext} tags_en count out of 4..6")
            self.assertTrue(4 <= len(entry["tags_ja"]) <= 6, f"{ext} tags_ja count out of 4..6")
            self.assertTrue(2 <= len(entry["relatedExtensions"]) <= 3, f"{ext} relatedExtensions count out of 2..3")
            cid = entry["categoryId"]
            self.assertIn(cid, taxonomy)
            self.assertEqual(entry["categoryDisplayName_en"], taxonomy[cid]["en"])
            self.assertEqual(entry["categoryDisplayName_ja"], taxonomy[cid]["ja"])
            self.assertEqual(entry["pgMajorsPlaceholder"], "{{CONFIRMED_PG_MAJORS}}")
            self.assertEqual(entry["packageVersionPlaceholder"], "{{CONFIRMED_PACKAGE_VERSION}}")
            self.assertEqual(entry["detailUrlPlaceholder_en"], "{{CATALOG_DETAIL_URL_EN}}")
            self.assertEqual(entry["detailUrlPlaceholder_ja"], "{{CATALOG_DETAIL_URL_JA}}")

    def test_mandatory_constraint_tags_and_notes(self) -> None:
        exts = self.data["extensions"]
        self.assertIn("pg18-single-slot", exts["pg_statsinfo"]["tags_en"])
        self.assertIn("PG18単枠先行", exts["pg_statsinfo"]["tags_ja"])
        self.assertIn("pg15-18-only", exts["pg_tokenizer"]["tags_en"])
        self.assertIn("PG15-18限定", exts["pg_tokenizer"]["tags_ja"])
        self.assertIn("redistribution-notice-gate", exts["pg_parquet"]["tags_en"])
        self.assertIn("再配布NOTICE条件", exts["pg_parquet"]["tags_ja"])
        self.assertIn("aggregate-notice-gate", exts["vectorscale"]["tags_en"])
        self.assertIn("恒久集約NOTICE条件", exts["vectorscale"]["tags_ja"])
        self.assertIn("mpl-2.0-source-zip-required", exts["pg_uuidv7"]["tags_en"])
        self.assertIn("MPL-2.0対応ソースZIP必須", exts["pg_uuidv7"]["tags_ja"])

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
        texts = []
        for cat in self.data["categoryTaxonomy"].values():
            texts.extend([cat["en"], cat["ja"]])
        for entry in self.data["extensions"].values():
            texts.extend(entry["keywords_en"])
            texts.extend(entry["keywords_ja"])
            texts.extend(entry["tags_en"])
            texts.extend(entry["tags_ja"])
            texts.extend([entry["constraintTagNote_en"], entry["constraintTagNote_ja"]])
        for text in texts:
            for pat in forbidden:
                self.assertIsNone(re.search(pat, text, flags=re.IGNORECASE), f"Forbidden {pat!r} in {text!r}")


if __name__ == "__main__":
    unittest.main()
