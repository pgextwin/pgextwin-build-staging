import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "group-b6-unconfirmed-resolution-direct-input.json"
MD_PATH = BASE_DIR / "GROUP-B6-UNCONFIRMED-RESOLUTION-DIRECT-INPUT.md"

EXPECTED_IDS = ["citus", "documentdb", "pg_net"]

FORBIDDEN_TOKENS = [
    "hold48",
    "private-prep",
    "/working_dir/",
    "TBD",
    "[Insert",
    "\ufffd",
]


class TestGroupB6UnconfirmedResolutionDirectInput(unittest.TestCase):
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

        progress = self.data["progress"]
        self.assertEqual(progress["directInputBefore"], "0/3")
        self.assertEqual(progress["directInputAfter"], "3/3")
        self.assertEqual(progress["groupBFormalCandidatesUnchanged"], "14/26")
        self.assertEqual(progress["formalIncludedCount"], 0)
        self.assertEqual(self.data["excludedAlreadyCompletedB6"], ["pgsodium"])

    def test_three_b6_remaining_extensions_confirmed_and_unconfirmed(self):
        exts = self.data["extensions"]
        self.assertEqual([e["id"] for e in exts], EXPECTED_IDS)

        by_id = {e["id"]: e for e in exts}
        for ext_id, ext in by_id.items():
            self.assertTrue(ext["officialUrl"].startswith("https://github.com/"))
            self.assertEqual(len(ext["pinnedCommit"]), 40)
            self.assertFalse(ext["dispatchReady"])
            self.assertFalse(ext["catalogStatus"]["inRegistryCurrent"])
            self.assertTrue(ext["catalogStatus"]["inNotIncludedMain"])
            self.assertTrue(ext["catalogStatus"]["inNotIncludedPr33"])
            self.assertEqual(ext["catalogStatus"]["notIncludedLastReviewedOn"], "2026-12-28")
            self.assertGreaterEqual(len(ext["unconfirmedItems"]), 3)
            for item in ext["unconfirmedItems"]:
                self.assertTrue(item["item"].strip())
                self.assertTrue(item["resolutionCondition"].strip())
                self.assertTrue(item["verificationSource"].strip())
            self.assertIn(ext_id, self.md_text)

        self.assertEqual(by_id["citus"]["catalogStatus"]["notIncludedPr33Category"], "ineligible-by-terms")
        self.assertEqual(by_id["documentdb"]["catalogStatus"]["notIncludedPr33Category"], "out-of-scope")
        self.assertEqual(by_id["pg_net"]["catalogStatus"]["notIncludedPr33Category"], "out-of-scope")

    def test_no_mojibake_or_forbidden_tokens(self):
        for label, content in (("markdown", self.md_text), ("json", self.json_text)):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {label}")


if __name__ == "__main__":
    unittest.main()
