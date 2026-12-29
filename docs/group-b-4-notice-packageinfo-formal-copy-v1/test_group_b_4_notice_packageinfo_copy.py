import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "GROUP-B-4-NOTICE-PACKAGEINFO-FORMAL-COPY.md"
JSON_PATH = BASE_DIR / "group-b-4-notice-packageinfo-formal-copy.json"
EXPECTED_EXTS = ("icu_ext", "hll", "pg_hashids", "sqlite_fdw")


class TestGroupB4NoticePackageInfoCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_pre_publication_draft_guards_and_extension_set(self) -> None:
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertEqual(tuple(self.data["extensions"].keys()), EXPECTED_EXTS)
        for key, val in self.data["flags"].items():
            self.assertFalse(val, f"Expected flag {key} to be False")
        self.assertIn("[DRAFT — Pre-Publication Copy Replacement Proposal", self.md)
        self.assertIn("正式収録・正式公開・署名・マージ・上流送信・ワークフロー起動は未実施です。", self.md)

    def test_proposed_public_copy_excludes_candidate_staging_and_published_claims(self) -> None:
        forbidden_patterns = [
            r"\bstaging\b",
            r"\bcandidate\b",
            r"\brehearsal\b",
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
            text_fields = [
                k for k in entry
                if k.endswith("_en") or k.endswith("_ja")
            ]
            self.assertGreaterEqual(len(text_fields), 4, f"{ext} missing EN/JA fields")
            for field in text_fields:
                joined = "\n".join(entry[field])
                for pat in forbidden_patterns:
                    self.assertIsNone(
                        re.search(pat, joined, flags=re.IGNORECASE),
                        f"Forbidden pattern {pat!r} found in {ext}.{field}",
                    )

    def test_en_ja_coverage_and_md_json_alignment(self) -> None:
        for ext, entry in self.data["extensions"].items():
            for field in ("third_party_notices_en", "third_party_notices_ja", "packageInfo_ja"):
                self.assertIn("\n".join(entry[field]), self.md, f"{ext}.{field} missing from MD")
            for line in entry["packageInfo_en"]:
                self.assertIn(line, self.md, f"{ext}.packageInfo_en line missing from MD")
            if "notice_en" in entry:
                self.assertIn("\n".join(entry["notice_en"]), self.md)
                self.assertIn("\n".join(entry["notice_ja"]), self.md)

            pkg_en = "\n".join(entry["packageInfo_en"])
            pkg_ja = "\n".join(entry["packageInfo_ja"])
            self.assertIn("shared_preload_libraries", pkg_en)
            self.assertIn("shared_preload_libraries", pkg_ja)
            self.assertIn(f"CREATE EXTENSION {ext}", pkg_en)
            self.assertIn(f"CREATE EXTENSION {ext}", pkg_ja)
            self.assertIn("THIRD-PARTY-NOTICES.md", pkg_en)
            self.assertIn("THIRD-PARTY-NOTICES.md", pkg_ja)
            self.assertTrue(entry["requiresSha256Recalculation"])

    def test_extension_specific_anchors(self) -> None:
        exts = self.data["extensions"]
        self.assertIn("ICU 77.1", "\n".join(exts["icu_ext"]["third_party_notices_en"]))
        self.assertIn("ICU-LICENSE.txt", "\n".join(exts["icu_ext"]["third_party_notices_ja"]))
        self.assertIn("MurmurHash3", "\n".join(exts["hll"]["third_party_notices_en"]))
        self.assertIn("Apache-2.0", "\n".join(exts["hll"]["third_party_notices_ja"]))
        self.assertIn("VARHDRSZ", "\n".join(exts["pg_hashids"]["third_party_notices_en"]))
        self.assertIn("hashids.c-LICENSE", "\n".join(exts["pg_hashids"]["third_party_notices_ja"]))
        self.assertIn("3.46.0", "\n".join(exts["sqlite_fdw"]["third_party_notices_en"]))
        self.assertIn("SQLite-PUBLIC-DOMAIN.txt", "\n".join(exts["sqlite_fdw"]["third_party_notices_ja"]))


if __name__ == "__main__":
    unittest.main()
