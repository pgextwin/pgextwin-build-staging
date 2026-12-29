import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "PG-SIMILARITY-NOTICE-PACKAGEINFO-FORMAL-COPY.md"
JSON_PATH = BASE_DIR / "pg-similarity-notice-packageinfo-formal-copy.json"


class TestPgSimilarityNoticePackageInfoCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_pre_publication_draft_guards(self) -> None:
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertEqual(self.data["extension"], "pg_similarity")
        for key, val in self.data["flags"].items():
            self.assertFalse(val, f"Expected flag {key} to be False")
        self.assertIn("[DRAFT — Pre-Publication Copy Replacement Proposal", self.md)
        self.assertIn("公開前ドラフト", self.md)
        self.assertIn("正式収録・正式公開・署名・マージ・上流送信・ワークフロー起動は未実施です。", self.md)

    def test_proposed_public_copy_excludes_candidate_staging_and_published_claims(self) -> None:
        proposed_blocks = [
            "\n".join(self.data["notice"]["proposed_en_template"]),
            "\n".join(self.data["notice"]["proposed_ja_companion"]),
            "\n".join(self.data["packageInfo"]["proposed_en"]),
            "\n".join(self.data["packageInfo"]["proposed_ja_companion"]),
        ]
        forbidden_patterns = [
            r"\bstaging\b",
            r"\bcandidate\b",
            r"\brehearsal\b",
            r"pgextwin-build-staging",
            r"has been published",
            r"is now published",
            r"\bshipped\b",
            r"正式公開済み",
            r"正式収録済み",
            r"公開しました",
            r"収録しました",
        ]
        for idx, text in enumerate(proposed_blocks):
            for pat in forbidden_patterns:
                self.assertIsNone(
                    re.search(pat, text, flags=re.IGNORECASE),
                    f"Forbidden pattern {pat!r} found in proposed block {idx}",
                )

    def test_en_ja_coverage_and_md_json_alignment(self) -> None:
        notice_en = "\n".join(self.data["notice"]["proposed_en_template"])
        notice_ja = "\n".join(self.data["notice"]["proposed_ja_companion"])
        pkg_en = "\n".join(self.data["packageInfo"]["proposed_en"])
        pkg_ja = "\n".join(self.data["packageInfo"]["proposed_ja_companion"])

        for block in (notice_en, notice_ja, pkg_ja):
            self.assertIn(block, self.md)
        for line in self.data["packageInfo"]["proposed_en"]:
            self.assertIn(line, self.md)

        # Required factual anchors in both EN and JA
        for text in (notice_en, notice_ja):
            self.assertIn("eulerto/pg_similarity", text)
            self.assertIn("BSD-3-Clause", text)
            self.assertIn("REINDEX", text)
            self.assertIn("PGS_IGNORE_CASE", text)
            self.assertIn("UTF-8", text)
            self.assertIn("0.4", text)

        for text in (pkg_en, pkg_ja):
            self.assertIn("BSD-3-Clause", text)
            self.assertIn("NOTICE.md", text)
            self.assertIn("shared_preload_libraries", text)
            self.assertIn("CREATE EXTENSION pg_similarity", text)
            self.assertIn("REINDEX", text)

        self.assertTrue(self.data["notice"]["requiresSha256RecalculationInExtensionJson"])
        self.assertEqual(self.data["upstream"]["postgresqlMajors"], [15, 16, 17, 18, 19])


if __name__ == "__main__":
    unittest.main()
