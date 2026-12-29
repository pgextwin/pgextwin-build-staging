import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "APPROVED-16-RELEASE-ANNOUNCEMENT-EN-JA-DRAFT.md"
JSON_PATH = BASE_DIR / "approved-16-release-announcement-en-ja-draft.json"
EXPECTED_16 = (
    "pg_statsinfo",
    "pg_jieba",
    "pg_tokenizer",
    "zhparser",
    "pg_graphql",
    "pg_jsonschema",
    "vectorscale",
    "icu_ext",
    "hll",
    "pg_hashids",
    "sqlite_fdw",
    "pg_parquet",
    "pg_stat_kcache",
    "pg_uuidv7",
    "pg_similarity",
    "odbc_fdw",
)


class TestApproved16ReleaseAnnouncementCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_draft_guards_and_no_posting_flags(self) -> None:
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(self.data["unpublished"])
        for key in (
            "formalInclusion",
            "formalPublication",
            "signed",
            "mergeExecuted",
            "dispatchExecuted",
            "upstreamContactExecuted",
            "discussionPosted",
            "xPosted",
        ):
            self.assertFalse(self.data["flags"][key], f"Expected {key}=False")
        self.assertEqual(tuple(self.data["target16Extensions"]), EXPECTED_16)

    def test_discussion_en_ja_sections_all_16_and_mandatory_constraints(self) -> None:
        for lang in ("en", "ja"):
            d = self.data["discussionDraft"][lang]
            for sec in ("title", "openingSummary", "gettingStarted", "feedbackRequest", "closing"):
                self.assertIn(d[sec], self.md, f"discussionDraft.{lang}.{sec} missing from MD")
            all_items_text = "\n".join(item for grp in d["categorizedSummary"] for item in grp["items"])
            for ext in EXPECTED_16:
                self.assertIn(ext, all_items_text, f"{ext} missing from discussionDraft.{lang}")
            lim_text = "\n".join(d["knownLimitations"])
            for token in (
                "pg_statsinfo",
                "pg_tokenizer",
                "15–18",
                "pg_parquet",
                "THIRD-PARTY-NOTICES.md",
                "vectorscale",
                "THIRD_PARTY_NOTICES.txt",
                "pg_uuidv7",
                "MPL-2.0",
                "SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip",
            ):
                self.assertIn(token, lim_text, f"{token} missing from {lang} knownLimitations")
            self.assertIn("wrappers", d["closing"])
            self.assertIn("pgsodium", d["closing"])
            self.assertIn("{{IN_PROGRESS_COUNT}}", d["closing"])
            self.assertIn("{{NOT_INCLUDED_COUNT}}", d["closing"])

    def test_x_drafts_two_options_per_language_and_placeholders(self) -> None:
        for lang in ("en", "ja"):
            opts = self.data["xDrafts"][lang]
            self.assertEqual(len(opts), 2)
            for opt in opts:
                self.assertIn(opt["text"], self.md)
                self.assertIn("{{RELEASE_DATE_UTC}}", opt["text"])
                self.assertIn("{{NEWLY_INCLUDED_COUNT}}", opt["text"])

    def test_public_copy_safety(self) -> None:
        forbidden = [
            r"\bstaging\b",
            r"\bcandidate\b",
            r"\brehearsal\b",
            r"\bprobe\b",
            r"pgextwin-build-staging",
            r"has been published",
            r"is now published",
            r"is now live",
            r"正式公開済み",
            r"正式収録済み",
            r"公開しました",
            r"収録しました",
        ]
        texts = []
        for lang in ("en", "ja"):
            d = self.data["discussionDraft"][lang]
            texts.extend([d["title"], d["openingSummary"], d["gettingStarted"], d["feedbackRequest"], d["closing"]])
            for grp in d["categorizedSummary"]:
                texts.append(grp["category"])
                texts.extend(grp["items"])
            texts.extend(d["knownLimitations"])
            for opt in self.data["xDrafts"][lang]:
                texts.append(opt["text"])

        for text in texts:
            for pat in forbidden:
                self.assertIsNone(re.search(pat, text, flags=re.IGNORECASE), f"Forbidden {pat!r} in {text!r}")


if __name__ == "__main__":
    unittest.main()
