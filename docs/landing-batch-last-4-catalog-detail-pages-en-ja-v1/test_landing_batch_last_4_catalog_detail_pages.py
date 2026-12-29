import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "LANDING-BATCH-LAST-4-CATALOG-DETAIL-PAGES-EN-JA.md"
JSON_PATH = BASE_DIR / "landing-batch-last-4-catalog-detail-pages-en-ja.json"
EXPECTED_4 = (
    "pg_statsinfo",
    "pg_tokenizer",
    "pg_parquet",
    "odbc_fdw",
)


class TestLandingBatchLast4CatalogDetailPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_draft_guards_and_16_of_16_detail_page_coverage(self) -> None:
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(self.data["unpublished"])
        for key in (
            "formalInclusion",
            "formalPublication",
            "signed",
            "mergeExecuted",
            "dispatchExecuted",
            "upstreamContactExecuted",
        ):
            self.assertFalse(self.data["flags"][key])
        self.assertEqual(tuple(self.data["extensions"].keys()), EXPECTED_4)
        cov = self.data["approved16DetailPagesCoverage"]
        all_16 = cov["first6Pr1942"] + cov["next6Pr1943"] + cov["last4ThisPr"]
        self.assertEqual(len(all_16), 16)
        self.assertEqual(len(set(all_16)), 16)
        self.assertEqual(cov["totalDetailPagesCovered"], 16)

    def test_en_ja_coverage_placeholders_and_create_extension_notes(self) -> None:
        for ext, entry in self.data["extensions"].items():
            for field in (
                "detailedDescription_en",
                "detailedDescription_ja",
                "detailConstraintsAndNotes_en",
                "detailConstraintsAndNotes_ja",
                "createExtensionNote_en",
                "createExtensionNote_ja",
            ):
                self.assertIn(entry[field], self.md, f"{ext}.{field} missing from MD")
            for ph in ("{{CONFIRMED_PACKAGE_VERSION}}", "{{CONFIRMED_PG_MAJORS}}", "{{RELEASE_DATE_UTC}}", "{{RELEASE_TAG_URL}}", "{{ASSET_SHA256_TABLE}}"):
                self.assertIn(ph, entry["detailedDescription_en"], f"{ext} EN missing {ph}")
                self.assertIn(ph, entry["detailedDescription_ja"], f"{ext} JA missing {ph}")
            self.assertEqual(len(entry["primaryUseCases_en"]), 3)
            self.assertEqual(len(entry["primaryUseCases_ja"]), 3)
            if ext == "pg_statsinfo":
                self.assertFalse(entry["hasCreateExtensionExample"])
                self.assertIsNone(entry["createExtensionSql"])
                self.assertIn("share/contrib/", entry["createExtensionNote_en"])
                self.assertIn("share/contrib/", entry["createExtensionNote_ja"])
            else:
                self.assertTrue(entry["hasCreateExtensionExample"])
                self.assertIn(entry["createExtensionSql"], entry["createExtensionNote_en"])
                self.assertIn(entry["createExtensionSql"], entry["createExtensionNote_ja"])

    def test_extension_specific_constraints(self) -> None:
        exts = self.data["extensions"]
        self.assertIn("single-slot lead", exts["pg_statsinfo"]["detailConstraintsAndNotes_en"])
        self.assertIn("cmd.exe", exts["pg_statsinfo"]["detailConstraintsAndNotes_ja"])
        self.assertIn("PostgreSQL 15–18", exts["pg_tokenizer"]["detailConstraintsAndNotes_en"])
        self.assertIn("gemma2b", exts["pg_tokenizer"]["detailConstraintsAndNotes_ja"])
        self.assertIn("THIRD-PARTY-NOTICES.md", exts["pg_parquet"]["detailConstraintsAndNotes_en"])
        self.assertIn("再配布 NOTICE", exts["pg_parquet"]["detailConstraintsAndNotes_ja"])
        self.assertIn("Windows ODBC Driver Manager", exts["odbc_fdw"]["detailConstraintsAndNotes_en"])
        self.assertIn("pg18-compat.patch", exts["odbc_fdw"]["detailConstraintsAndNotes_ja"])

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
        for entry in self.data["extensions"].values():
            texts.extend([
                entry["detailedDescription_en"],
                entry["detailedDescription_ja"],
                entry["detailConstraintsAndNotes_en"],
                entry["detailConstraintsAndNotes_ja"],
                entry["createExtensionNote_en"],
                entry["createExtensionNote_ja"],
            ])
            texts.extend(entry["primaryUseCases_en"])
            texts.extend(entry["primaryUseCases_ja"])
        for text in texts:
            for pat in forbidden:
                self.assertIsNone(re.search(pat, text, flags=re.IGNORECASE), f"Forbidden {pat!r} in {text!r}")


if __name__ == "__main__":
    unittest.main()
