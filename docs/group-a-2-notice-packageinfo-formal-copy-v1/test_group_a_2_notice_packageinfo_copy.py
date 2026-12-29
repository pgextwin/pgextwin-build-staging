import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "GROUP-A-2-NOTICE-PACKAGEINFO-FORMAL-COPY.md"
JSON_PATH = BASE_DIR / "group-a-2-notice-packageinfo-formal-copy.json"
EXPECTED_EXTS = ("pg_stat_kcache", "pg_uuidv7")


class TestGroupA2NoticePackageInfoCopy(unittest.TestCase):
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

    def test_proposed_public_copy_excludes_candidate_staging_and_published_claims(self) -> None:
        forbidden_patterns = [
            r"\bstaging\b",
            r"\bcandidate\b",
            r"\brehearsal\b",
            r"not yet a formal",
            r"pgextwin-build-staging",
            r"has been published",
            r"is now published",
            r"\$ExpectedTree",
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

    def test_pg_uuidv7_mpl2_corresponding_source_requirement_and_kcache_anchors(self) -> None:
        uuid = self.data["extensions"]["pg_uuidv7"]
        self.assertTrue(uuid["mpl2CorrespondingSourceZipRequired"])
        zip_path = "SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip"
        for field in ("notice_en", "notice_ja", "packageInfo_en", "packageInfo_ja"):
            text = "\n".join(uuid[field])
            self.assertIn("MPL-2.0", text)
            self.assertIn(zip_path, text)
        self.assertIn("must be placed", "\n".join(uuid["notice_en"]))
        self.assertIn("配置・同梱が必須", "\n".join(uuid["notice_ja"]))
        self.assertIn("must be placed", "\n".join(uuid["packageInfo_en"]))
        self.assertIn("配置が必須", "\n".join(uuid["packageInfo_ja"]))

        kcache = self.data["extensions"]["pg_stat_kcache"]
        self.assertIn("GetProcessIoCounters", "\n".join(kcache["notice_en"]))
        self.assertIn("GetProcessIoCounters", "\n".join(kcache["notice_ja"]))
        self.assertIn("io_method=worker", "\n".join(kcache["notice_en"]))
        self.assertIn("io_method=worker", "\n".join(kcache["notice_ja"]))
        self.assertIn("pg_stat_kcache version: {version}", kcache["packageInfo_en"])


if __name__ == "__main__":
    unittest.main()
