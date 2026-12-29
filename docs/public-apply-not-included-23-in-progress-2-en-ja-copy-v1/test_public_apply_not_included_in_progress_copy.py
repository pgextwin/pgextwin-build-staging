import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "PUBLIC-APPLY-NOT-INCLUDED-IN-PROGRESS-EN-JA-COPY.md"
JSON_PATH = BASE_DIR / "public-apply-not-included-in-progress-en-ja-copy.json"
DEFERRED_7 = (
    "zombodb",
    "parquet_fdw",
    "parquet_s3_fdw",
    "pg_mooncake",
    "citus",
    "documentdb",
    "pg_net",
)


class TestPublicApplyNotIncludedInProgressCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_draft_guards_and_unconfirmed_baseline_placeholders(self) -> None:
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(self.data["unpublished"])
        self.assertFalse(self.data["expectedBaselineAfterFormalInclusion"]["confirmed"])
        for key in (
            "formalInclusion",
            "formalPublication",
            "signed",
            "mergeExecuted",
            "dispatchExecuted",
            "upstreamContactExecuted",
        ):
            self.assertFalse(self.data["flags"][key])

        for lang in ("en", "ja"):
            ni = self.data["notIncludedPageCopy"][lang]
            self.assertIn("{{CONFIRMED_NOT_INCLUDED_TOTAL}}", ni["heading"])
            for ph in (
                "{{CONFIRMED_IN_PROGRESS_COUNT}}",
                "{{CONFIRMED_PLANNED_COUNT}}",
                "{{CONFIRMED_INELIGIBLE_COUNT}}",
                "{{CONFIRMED_OUT_OF_SCOPE_COUNT}}",
                "{{LAST_CONFIRMED_DATE_UTC}}",
                "{{CONFIRMED_NOT_INCLUDED_ITEMS_REF}}",
            ):
                self.assertIn(ph, ni["intro"])
            self.assertEqual(len(ni["categories"]), 4)

            ip = self.data["inProgressPageCopy"][lang]
            for ph in ("{{CONFIRMED_IN_PROGRESS_COUNT}}", "{{CONFIRMED_IN_PROGRESS_IDS}}", "{{LAST_CONFIRMED_DATE_UTC}}"):
                self.assertIn(ph, ip["intro"])

    def test_in_progress_2_and_deferred_7_reason_only_no_promise(self) -> None:
        ip_items = self.data["inProgressPageCopy"]["expectedInProgressItems"]
        self.assertEqual(tuple(ip_items.keys()), ("wrappers", "pgsodium"))
        for ext, entry in ip_items.items():
            self.assertEqual(entry["category"], "in-progress")
            self.assertIn(entry["reason_en"], self.md)
            self.assertIn(entry["reason_ja"], self.md)

        d7 = self.data["deferred7NonIncludedReasons"]["items"]
        self.assertEqual(tuple(d7.keys()), DEFERRED_7)
        promise_patterns = [
            r"will be included",
            r"scheduled for inclusion",
            r"guaranteed",
            r"will include",
            r"収録予定",
            r"収録を約束",
            r"必ず収録",
            r"次回収録",
        ]
        for ext, entry in d7.items():
            for field in ("reason_en", "reason_ja"):
                text = entry[field]
                self.assertIn(text, self.md, f"{ext}.{field} missing from MD")
                for pat in promise_patterns:
                    self.assertIsNone(
                        re.search(pat, text, flags=re.IGNORECASE),
                        f"Promise pattern {pat!r} found in {ext}.{field}",
                    )

    def test_public_copy_safety(self) -> None:
        forbidden_patterns = [
            r"\bstaging\b",
            r"\bcandidate\b",
            r"\brehearsal\b",
            r"\bprobe\b",
            r"pgextwin-build-staging",
            r"Run \d{8,}",
            r"Owner 2A",
            r"正式公開済み",
            r"正式収録済み",
            r"公開しました",
            r"収録しました",
        ]
        public_texts = []
        for lang in ("en", "ja"):
            ni = self.data["notIncludedPageCopy"][lang]
            public_texts.extend([ni["title"], ni["heading"], ni["intro"]])
            for cat in ni["categories"]:
                public_texts.extend([cat["label"], cat["description"]])
            ip = self.data["inProgressPageCopy"][lang]
            public_texts.extend([ip["title"], ip["heading"], ip["intro"]])
        for entry in self.data["inProgressPageCopy"]["expectedInProgressItems"].values():
            public_texts.extend([entry["reason_en"], entry["reason_ja"]])
        for entry in self.data["deferred7NonIncludedReasons"]["items"].values():
            public_texts.extend([entry["reason_en"], entry["reason_ja"]])

        for text in public_texts:
            for pat in forbidden_patterns:
                self.assertIsNone(
                    re.search(pat, text, flags=re.IGNORECASE),
                    f"Forbidden pattern {pat!r} found in public copy: {text!r}",
                )


if __name__ == "__main__":
    unittest.main()
