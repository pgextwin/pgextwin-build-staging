import json
import pathlib
import re
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "WEBSITE-TOP-CATALOG-LIST-UPDATE-EN-JA-COPY.md"
JSON_PATH = BASE_DIR / "website-top-catalog-list-update-en-ja-copy.json"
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


class TestWebsiteTopCatalogListUpdateCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md = MD_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_draft_guards_and_counter_placeholders(self) -> None:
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

        for lang in ("en", "ja"):
            top = self.data["topSummaryStats"][lang]
            for ph in ("{{INCLUDED_COUNT}}", "{{IN_PROGRESS_COUNT}}", "{{NOT_INCLUDED_COUNT}}", "{{LAST_UPDATED_DATE_UTC}}"):
                self.assertIn(ph, top["summaryBanner"])
            nav = self.data["navigationCallsToAction"][lang]
            self.assertIn("{{IN_PROGRESS_COUNT}}", nav["inProgressLinkText"])
            self.assertIn("wrappers", nav["inProgressLinkText"])
            self.assertIn("pgsodium", nav["inProgressLinkText"])
            self.assertIn("{{NOT_INCLUDED_COUNT}}", nav["notIncludedLinkText"])

    def test_all_16_items_concise_and_mandatory_constraints(self) -> None:
        items = self.data["newlyIncludedSection"]["items"]
        self.assertEqual(tuple(x["id"] for x in items), EXPECTED_16)
        by_id = {x["id"]: x for x in items}
        for ext, entry in by_id.items():
            for field in ("oneLine_en", "oneLine_ja"):
                text = entry[field]
                self.assertNotIn("\n", text)
                self.assertLessEqual(len(text), 140, f"{ext}.{field} should remain a concise 1-line summary")
                self.assertIn(text, self.md)

        self.assertIn("PG18", by_id["pg_statsinfo"]["constraintNote_en"])
        self.assertIn("PG18 単枠先行", by_id["pg_statsinfo"]["constraintNote_ja"])
        self.assertIn("15–18", by_id["pg_tokenizer"]["constraintNote_en"])
        self.assertIn("PG15–18", by_id["pg_tokenizer"]["constraintNote_ja"])
        self.assertIn("NOTICE", by_id["vectorscale"]["constraintNote_en"])
        self.assertIn("恒久集約 NOTICE", by_id["vectorscale"]["constraintNote_ja"])
        self.assertIn("NOTICE", by_id["pg_parquet"]["constraintNote_en"])
        self.assertIn("再配布 NOTICE", by_id["pg_parquet"]["constraintNote_ja"])
        self.assertIn("MPL-2.0", by_id["pg_uuidv7"]["constraintNote_en"])
        self.assertIn("SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip", by_id["pg_uuidv7"]["constraintNote_ja"])
        self.assertEqual(by_id["odbc_fdw"]["kind"], "updated")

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
        for lang in ("en", "ja"):
            texts.extend(self.data["topSummaryStats"][lang].values())
            sec = self.data["newlyIncludedSection"][lang]
            texts.extend([sec["heading"], sec["subheading"]])
            nav = self.data["navigationCallsToAction"][lang]
            texts.extend([nav["inProgressLinkText"], nav["inProgressDescription"], nav["notIncludedLinkText"], nav["notIncludedDescription"]])
        for item in self.data["newlyIncludedSection"]["items"]:
            texts.extend([item["oneLine_en"], item["oneLine_ja"]])
            if item["constraintNote_en"]:
                texts.append(item["constraintNote_en"])
            if item["constraintNote_ja"]:
                texts.append(item["constraintNote_ja"])

        for text in texts:
            for pat in forbidden:
                self.assertIsNone(re.search(pat, text, flags=re.IGNORECASE), f"Forbidden {pat!r} in {text!r}")


if __name__ == "__main__":
    unittest.main()
