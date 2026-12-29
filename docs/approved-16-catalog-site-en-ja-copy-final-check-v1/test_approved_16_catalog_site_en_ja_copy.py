import json
import pathlib
import re
import unittest

BASE = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE / "approved-16-catalog-site-en-ja-copy.json"
MD_PATH = BASE / "APPROVED-16-CATALOG-SITE-EN-JA-COPY.md"


class TestApproved16CatalogSiteCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_counts_and_not_included_consistency(self):
        self.assertEqual(self.data["counts"]["totalApprovedItems"], 16)
        self.assertEqual(self.data["counts"]["standardPendingBuildPublish"], 13)
        self.assertEqual(self.data["counts"]["conditionalPrePublishPending"], 3)
        self.assertEqual(self.data["counts"]["notIncludedRemovals"], 8)
        self.assertEqual(len(self.data["items"]), 16)

        removals = [x["id"] for x in self.data["items"] if x["notIncludedRemoval"]]
        self.assertEqual(len(removals), 8)
        self.assertEqual(31 - len(removals), 23)
        self.assertEqual(10 - len(removals), 2)
        self.assertEqual(self.data["alignedWith"]["remainingInProgressIds"], ["pgsodium", "wrappers"])

        ids = {x["id"] for x in self.data["items"]}
        self.assertTrue(ids.isdisjoint(set(self.data["alignedWith"]["noNewCopyIds"])))
        self.assertEqual(self.data["parentProgressUnchanged"]["track6_not_included_classification"], "0/1")
        self.assertEqual(self.data["parentProgressUnchanged"]["track7_in_progress_website_publish"], "0/1")

    def test_conditional_items_and_no_premature_published_claim(self):
        by_id = {x["id"]: x for x in self.data["items"]}
        for cid in ("vectorscale", "pg_parquet", "pg_uuidv7"):
            it = by_id[cid]
            self.assertEqual(it["publicationState"], "conditional_pre_publish_pending")
            self.assertIn("Not yet published", it["summary_en"])
            self.assertIn("未公開", it["summary_ja"])

        for it in self.data["items"]:
            self.assertNotIn("公開済み", it["summary_ja"])
            self.assertNotIn("is now published", it["summary_en"].lower())
            self.assertTrue(it["summary_en"].strip())
            self.assertTrue(it["summary_ja"].strip())

        self.assertIn("MPL-2.0", by_id["pg_uuidv7"]["summary_ja"])
        self.assertIn("恒久集約 NOTICE", by_id["vectorscale"]["summary_ja"])
        self.assertIn("再配布 NOTICE", by_id["pg_parquet"]["summary_ja"])
        self.assertIn("ShutenOishi/odbc_fdw", by_id["odbc_fdw"]["summary_en"])

    def test_public_safety_zero_hits(self):
        forbidden = re.compile(
            r"(ghp_|github_pat_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|/working_dir/|HOLD-LIVE|TBD|FIXME|\[Insert)",
            re.IGNORECASE,
        )
        for p in (JSON_PATH, MD_PATH):
            self.assertIsNone(forbidden.search(p.read_text(encoding="utf-8")), f"Safety hit in {p.name}")


if __name__ == "__main__":
    unittest.main()
