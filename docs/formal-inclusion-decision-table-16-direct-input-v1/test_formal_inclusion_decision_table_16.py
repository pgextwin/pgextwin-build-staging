import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "formal-inclusion-decision-table-16.json"
MD_PATH = BASE_DIR / "FORMAL-INCLUSION-DECISION-TABLE-16.md"

EXPECTED_IDS = [
    "parquet_fdw",
    "parquet_s3_fdw",
    "pg_parquet",
    "pg_mooncake",
    "pg_graphql",
    "pg_jsonschema",
    "vectorscale",
    "wrappers",
    "zombodb",
    "citus",
    "documentdb",
    "pg_net",
    "pg_jieba",
    "pg_tokenizer",
    "zhparser",
    "pg_statsinfo",
]

EXCLUDED_IDS = ["pg_stat_kcache", "pg_uuidv7", "pg_similarity", "odbc_fdw"]

FORBIDDEN_TOKENS = [
    "hold48",
    "private-prep",
    "/working_dir/",
    "TBD",
    "[Insert",
    "\ufffd",
]


class TestFormalInclusionDecisionTable16(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")

    def test_safety_guards_and_progress(self):
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertTrue(guards["publicSafeOnly"])
        for key in ("merged", "published", "formallyIncluded", "signed", "upstreamSent", "billed"):
            self.assertFalse(guards[key], f"safetyGuards.{key} must be False")

        p = self.data["progress"]
        self.assertEqual(p["decisionTableDirectInputBefore"], "0/16")
        self.assertEqual(p["decisionTableDirectInputAfter"], "16/16")
        self.assertEqual(p["groupBFormalCandidatesUnchanged"], "14/26")
        self.assertEqual(p["groupC1FormalCandidatesUnchanged"], "0/3")
        self.assertEqual(p["pgStatsinfoFormalPortUnchanged"], "0/1")

    def test_sixteen_items_exact_counts_and_source_prs(self):
        items = self.data["items"]
        self.assertEqual([i["id"] for i in items], EXPECTED_IDS)
        for ex in EXCLUDED_IDS:
            self.assertNotIn(ex, [i["id"] for i in items])

        source_prs = {s["pr"]: s for s in self.data["sourceDraftPrs"]}
        self.assertEqual(sorted(source_prs.keys()), [1861, 1862, 1863, 1864, 1865])
        self.assertEqual(sum(s["count"] for s in source_prs.values()), 16)
        for s in source_prs.values():
            self.assertEqual(len(s["headSha"]), 40)

        sc = self.data["summaryCounts"]
        self.assertEqual(sc["totalItems"], 16)
        self.assertEqual(
            sc["probedAwaitingOwnerDecision"],
            sum(1 for i in items if i["readinessBucket"] == "probed-awaiting-owner-decision"),
        )
        self.assertEqual(
            sc["unprobedDispatchReady"],
            sum(1 for i in items if i["readinessBucket"] == "unprobed-dispatch-ready"),
        )
        self.assertEqual(
            sc["keptNonIncluded"],
            sum(1 for i in items if i["readinessBucket"] == "kept-non-included"),
        )
        self.assertEqual(sc["totalUnverifiedItems"], sum(i["unverifiedCount"] for i in items))

        for item in items:
            self.assertIn(item["id"], self.md_text)
            self.assertGreaterEqual(item["unverifiedCount"], 2)

    def test_no_mojibake_or_forbidden_tokens(self):
        for label, content in (("markdown", self.md_text), ("json", self.json_text)):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {label}")


if __name__ == "__main__":
    unittest.main()
