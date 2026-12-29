import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "LANDING-BATCH-NEXT-6-CATALOG-DETAIL-PAGES-EN-JA.md"
JSON_PATH = BASE_DIR / "landing-batch-next-6-catalog-detail-pages-en-ja.json"
EXPECTED_6 = (
    "icu_ext",
    "hll",
    "pg_hashids",
    "sqlite_fdw",
    "pg_graphql",
    "pg_jsonschema",
)


class TestLandingBatchNext6CatalogDetailPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_draft_guards_and_exact_6_extensions(self) -> None:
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
        self.assertEqual(tuple(self.data["extensions"].keys()), EXPECTED_6)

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
            self.assertTrue(entry["hasCreateExtensionExample"])
            self.assertIn(entry["createExtensionSql"], entry["createExtensionNote_en"])
            self.assertIn(entry["createExtensionSql"], entry["createExtensionNote_ja"])

    def test_extension_specific_constraints(self) -> None:
        exts = self.data["extensions"]
        self.assertIn("icuuc77.dll", exts["icu_ext"]["detailConstraintsAndNotes_en"])
        self.assertIn("icuuc77.dll", exts["icu_ext"]["detailConstraintsAndNotes_ja"])
        self.assertIn("MurmurHash3", exts["hll"]["detailConstraintsAndNotes_en"])
        self.assertIn("VARHDRSZ", exts["pg_hashids"]["detailConstraintsAndNotes_en"])
        self.assertIn("patches/pg18-api.patch", exts["sqlite_fdw"]["detailConstraintsAndNotes_en"])
        self.assertIn("3.46.0", exts["sqlite_fdw"]["detailConstraintsAndNotes_ja"])
        self.assertIn("pgrx 0.19.2", exts["pg_graphql"]["detailConstraintsAndNotes_en"])
        self.assertIn("THIRD_PARTY_NOTICES.txt", exts["pg_graphql"]["detailConstraintsAndNotes_ja"])
        self.assertIn("PostgreSQL 15–18", exts["pg_jsonschema"]["detailConstraintsAndNotes_en"])
        self.assertIn("pgrx =0.16.1", exts["pg_jsonschema"]["detailConstraintsAndNotes_ja"])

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
