import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "LANDING-BATCH-NEXT-6-CATALOG-LIMITATIONS-RELEASE-NOTES.md"
JSON_PATH = BASE_DIR / "landing-batch-next-6-catalog-limitations-release-notes.json"
EXPECTED_EXTS = (
    "icu_ext",
    "hll",
    "pg_hashids",
    "sqlite_fdw",
    "pg_graphql",
    "pg_jsonschema",
)


class TestLandingBatchNext6Copy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_unpublished_draft_guards_and_exact_6_extensions(self) -> None:
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(self.data["unpublished"])
        self.assertTrue(self.data["flags"]["unpublished"])
        for key in (
            "formalInclusion",
            "formalPublication",
            "signed",
            "mergeExecuted",
            "dispatchExecuted",
            "upstreamContactExecuted",
        ):
            self.assertFalse(self.data["flags"][key], f"Expected flag {key} to be False")
        self.assertEqual(tuple(self.data["extensions"].keys()), EXPECTED_EXTS)
        self.assertIn("[DRAFT — Pre-Publication Direct Input", self.md)
        self.assertIn("`unpublished: true`", self.md)

    def test_public_copy_excludes_staging_candidate_probe_and_published_claims(self) -> None:
        forbidden_patterns = [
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
        fields = (
            "catalogIntro_en",
            "catalogIntro_ja",
            "limitationNotes_en",
            "limitationNotes_ja",
            "releaseNoteShort_en",
            "releaseNoteShort_ja",
        )
        for ext, entry in self.data["extensions"].items():
            for field in fields:
                text = entry[field]
                self.assertIn(text, self.md, f"{ext}.{field} missing from MD")
                for pat in forbidden_patterns:
                    self.assertIsNone(
                        re.search(pat, text, flags=re.IGNORECASE),
                        f"Forbidden pattern {pat!r} found in {ext}.{field}",
                    )

    def test_placeholders_present_in_release_notes(self) -> None:
        for ext, entry in self.data["extensions"].items():
            for ph in (
                "{{RELEASE_DATE_UTC}}",
                "{{CONFIRMED_PACKAGE_VERSION}}",
                "{{CONFIRMED_PG_MAJORS}}",
                "{{ASSET_SHA256_TABLE}}",
                "{{RELEASE_TAG_URL}}",
            ):
                self.assertIn(ph, entry["releaseNoteShort_en"], f"{ext} EN missing {ph}")
                self.assertIn(ph, entry["releaseNoteShort_ja"], f"{ext} JA missing {ph}")
            self.assertIn("{{CATALOG_PAGE_URL_EN}}", entry["releaseNoteShort_en"])
            self.assertIn("{{CATALOG_PAGE_URL_JA}}", entry["releaseNoteShort_ja"])

    def test_extension_specific_technical_constraints(self) -> None:
        icu = self.data["extensions"]["icu_ext"]
        self.assertIn("icuuc77.dll", icu["limitationNotes_en"])
        self.assertIn("icuuc77.dll", icu["limitationNotes_ja"])

        hashids = self.data["extensions"]["pg_hashids"]
        self.assertIn("VARHDRSZ", hashids["limitationNotes_en"])
        self.assertIn("VARHDRSZ", hashids["limitationNotes_ja"])

        sqlite = self.data["extensions"]["sqlite_fdw"]
        self.assertIn("patches/pg18-api.patch", sqlite["limitationNotes_en"])
        self.assertIn("3.46.0", sqlite["limitationNotes_ja"])

        gql = self.data["extensions"]["pg_graphql"]
        self.assertEqual(gql["pgScope"], "PG15-18")
        self.assertIn("pgrx 0.19.2", gql["limitationNotes_en"])
        self.assertIn("THIRD_PARTY_NOTICES.txt", gql["limitationNotes_ja"])

        js = self.data["extensions"]["pg_jsonschema"]
        self.assertEqual(js["pgScope"], "PG15-18")
        self.assertIn("pgrx =0.16.1", js["limitationNotes_en"])
        self.assertIn("PostgreSQL 15–18", js["limitationNotes_ja"])


if __name__ == "__main__":
    unittest.main()
