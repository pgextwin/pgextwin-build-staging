import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "PG-STATSINFO-NOTICE-PACKAGEINFO-FORMAL-COPY.md"
JSON_PATH = BASE_DIR / "pg-statsinfo-notice-packageinfo-formal-copy.json"


class TestPgStatsinfoNoticePackageInfoCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_unpublished_draft_guards(self) -> None:
        self.assertEqual(self.data["extension"], "pg_statsinfo")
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
        self.assertIn("[DRAFT — Pre-Publication Copy Replacement Proposal", self.md)
        self.assertIn("`unpublished: true`", self.md)

    def test_proposed_public_copy_excludes_candidate_staging_probe_and_published_claims(self) -> None:
        forbidden_patterns = [
            r"\bstaging\b",
            r"\bcandidate\b",
            r"\brehearsal\b",
            r"\bprobe\b",
            r"not yet a formal",
            r"pgextwin-build-staging",
            r"has been published",
            r"is now published",
            r"正式公開済み",
            r"正式収録済み",
            r"公開しました",
            r"収録しました",
        ]
        for field in ("notice_en", "notice_ja", "packageInfo_en", "packageInfo_ja"):
            joined = "\n".join(self.data[field])
            for pat in forbidden_patterns:
                self.assertIsNone(
                    re.search(pat, joined, flags=re.IGNORECASE),
                    f"Forbidden pattern {pat!r} found in {field}",
                )

    def test_en_ja_coverage_and_md_json_alignment(self) -> None:
        for field in ("notice_en", "notice_ja", "packageInfo_ja"):
            self.assertIn("\n".join(self.data[field]), self.md, f"{field} missing from MD")
        for line in self.data["packageInfo_en"]:
            self.assertIn(line, self.md, "packageInfo_en line missing from MD")

    def test_license_monitoring_set_and_windows_limitation_anchors(self) -> None:
        for field in ("notice_en", "notice_ja", "packageInfo_en", "packageInfo_ja"):
            text = "\n".join(self.data[field])
            self.assertIn("NTT, Inc.", text)
            self.assertIn("LICENSES/POSTGRESQL-COPYRIGHT", text)
            self.assertIn("shared_preload_libraries = 'pg_statsinfo'", text)
            self.assertIn("pg_statsinfo.dll", text)
            self.assertIn("pg_statsinfod.exe", text)
            self.assertIn("pg_statsinfo.exe", text)
            self.assertIn("loadavg", text)
            self.assertIn("diskstats", text)
            self.assertIn("PostgreSQL 19", text)
        self.assertEqual(self.data["upstream"]["postgresqlMajors"], [18])
        self.assertEqual(self.data["upstream"]["excludedMajors"], [19])


if __name__ == "__main__":
    unittest.main()
