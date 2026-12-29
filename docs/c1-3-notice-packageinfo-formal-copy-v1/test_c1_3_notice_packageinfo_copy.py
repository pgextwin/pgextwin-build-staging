import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "C1-3-NOTICE-PACKAGEINFO-FORMAL-COPY.md"
JSON_PATH = BASE_DIR / "c1-3-notice-packageinfo-formal-copy.json"
EXPECTED_EXTS = ("pg_jieba", "pg_tokenizer", "zhparser")


class TestC13NoticePackageInfoCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_unpublished_draft_guards_and_extension_set(self) -> None:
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
        for ext, entry in self.data["extensions"].items():
            for field in ("notice_en", "notice_ja", "packageInfo_en", "packageInfo_ja"):
                joined = "\n".join(entry[field])
                for pat in forbidden_patterns:
                    self.assertIsNone(
                        re.search(pat, joined, flags=re.IGNORECASE),
                        f"Forbidden pattern {pat!r} found in {ext}.{field}",
                    )

    def test_en_ja_coverage_and_md_json_alignment(self) -> None:
        for ext, entry in self.data["extensions"].items():
            for field in ("notice_en", "notice_ja", "packageInfo_ja"):
                self.assertIn("\n".join(entry[field]), self.md, f"{ext}.{field} missing from MD")
            for line in entry["packageInfo_en"]:
                self.assertIn(line, self.md, f"{ext}.packageInfo_en line missing from MD")

    def test_c1_extension_constraints_and_license_anchors(self) -> None:
        jieba = self.data["extensions"]["pg_jieba"]
        self.assertIn("jieba_lextype", "\n".join(jieba["notice_en"]))
        self.assertIn("share/tsearch_data/", "\n".join(jieba["packageInfo_ja"]))

        tok = self.data["extensions"]["pg_tokenizer"]
        self.assertTrue(tok["requiresSharedPreloadLibraries"])
        for field in ("notice_en", "notice_ja", "packageInfo_en", "packageInfo_ja"):
            text = "\n".join(tok[field])
            self.assertIn("shared_preload_libraries = 'pg_tokenizer'", text)
            self.assertIn("gemma2b", text)
            self.assertIn("wiki_tocken", text)
            self.assertIn("bert_base_uncased", text)
            self.assertIn("llmlingua2", text)
            self.assertIn("PostgreSQL 19", text)

        zh = self.data["extensions"]["zhparser"]
        self.assertIn("PHP software", "\n".join(zh["notice_en"]))
        self.assertIn("PHP software", "\n".join(zh["notice_ja"]))
        self.assertIn("dict.utf8.xdb", "\n".join(zh["packageInfo_en"]))
        self.assertIn("rules.utf8.ini", "\n".join(zh["packageInfo_ja"]))


if __name__ == "__main__":
    unittest.main()
