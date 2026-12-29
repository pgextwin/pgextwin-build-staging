import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "LANDING-BATCH-LAST-4-CATALOG-LIMITATIONS-RELEASE-NOTES.md"
JSON_PATH = BASE_DIR / "landing-batch-last-4-catalog-limitations-release-notes.json"
EXPECTED_EXTS = (
    "pg_statsinfo",
    "pg_tokenizer",
    "pg_parquet",
    "odbc_fdw",
)


class TestLandingBatchLast4Copy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_unpublished_draft_guards_and_16_of_16_coverage(self) -> None:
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
        cov = self.data["approved16Coverage"]
        all_16 = (
            cov["landingBatch6Pr1935"]
            + cov["landingBatchNext6Pr1937"]
            + cov["landingBatchLast4ThisPr"]
        )
        self.assertEqual(len(all_16), 16)
        self.assertEqual(len(set(all_16)), 16)
        self.assertEqual(cov["totalExtensionsCovered"], 16)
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

    def test_mandatory_extension_conditions_and_constraints(self) -> None:
        si = self.data["extensions"]["pg_statsinfo"]
        self.assertIn("single-slot lead", si["limitationNotes_en"])
        self.assertIn("単枠先行", si["limitationNotes_ja"])
        self.assertIn("loadavg", si["limitationNotes_en"])
        self.assertIn("cmd.exe", si["limitationNotes_ja"])

        tok = self.data["extensions"]["pg_tokenizer"]
        self.assertEqual(tok["pgScope"], "PG15-18")
        self.assertIn("PostgreSQL 15–18", tok["limitationNotes_en"])
        self.assertIn("PostgreSQL 15–18", tok["limitationNotes_ja"])
        self.assertIn("gemma2b", tok["limitationNotes_en"])

        pq = self.data["extensions"]["pg_parquet"]
        self.assertTrue(pq["prePublishConditionRequired"])
        self.assertFalse(pq["prePublishConditionMet"])
        for field in ("limitationNotes_en", "limitationNotes_ja", "releaseNoteShort_en", "releaseNoteShort_ja"):
            self.assertIn("THIRD-PARTY-NOTICES.md", pq[field])
        self.assertIn("redistribution", pq["limitationNotes_en"])
        self.assertIn("再配布 NOTICE", pq["limitationNotes_ja"])

        odbc = self.data["extensions"]["odbc_fdw"]
        self.assertIn("ShutenOishi/odbc_fdw", odbc["limitationNotes_en"])
        self.assertIn("ShutenOishi/odbc_fdw", odbc["limitationNotes_ja"])
        self.assertIn("CartoDB/odbc_fdw", odbc["limitationNotes_en"])
        self.assertIn("v0.5.2.3-windows.2", odbc["releaseNoteShort_en"])
        self.assertIn("v0.5.2.3-windows.2", odbc["releaseNoteShort_ja"])


if __name__ == "__main__":
    unittest.main()
