import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "group-b4-unconfirmed-resolution-direct-input.json"
MD_PATH = BASE_DIR / "GROUP-B4-UNCONFIRMED-RESOLUTION-DIRECT-INPUT.md"

EXPECTED_IDS = [
    "pg_graphql",
    "pg_jsonschema",
    "vectorscale",
    "wrappers",
    "zombodb",
]

FORBIDDEN_TOKENS = [
    "hold48",
    "private-prep",
    "/working_dir/",
    "TBD",
    "[Insert",
    "\ufffd",
]


class TestGroupB4UnconfirmedResolutionDirectInput(unittest.TestCase):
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
        self.assertEqual(progress["directInputBefore"], "0/5")
        self.assertEqual(progress["directInputAfter"], "5/5")
        self.assertEqual(progress["groupBFormalCandidatesUnchanged"], "14/26")
        self.assertEqual(progress["formalIncludedCount"], 0)

    def test_five_b4_extensions_confirmed_and_unconfirmed(self):
        exts = self.data["extensions"]
        self.assertEqual([e["id"] for e in exts], EXPECTED_IDS)

        by_id = {e["id"]: e for e in exts}
        for ext_id, ext in by_id.items():
            self.assertTrue(ext["officialUrl"].startswith("https://github.com/"))
            self.assertEqual(len(ext["pinnedCommit"]), 40)
            self.assertFalse(ext["catalogStatus"]["inRegistryCurrent"])
            self.assertGreaterEqual(len(ext["unconfirmedItems"]), 2)
            for item in ext["unconfirmedItems"]:
                self.assertTrue(item["item"].strip())
                self.assertTrue(item["resolutionCondition"].strip())
                self.assertTrue(item["verificationSource"].strip())
            self.assertIn(ext_id, self.md_text)

        self.assertTrue(by_id["pg_jsonschema"]["catalogStatus"]["inNotIncludedMain"])
        self.assertEqual(
            by_id["pg_jsonschema"]["catalogStatus"]["notIncludedPr33Category"],
            "in-progress",
        )
        self.assertTrue(by_id["zombodb"]["upstreamArchived"])
        self.assertEqual(
            by_id["zombodb"]["catalogStatus"]["notIncludedPr33Category"],
            "out-of-scope",
        )
        for unlisted_id in ("pg_graphql", "vectorscale", "wrappers"):
            self.assertFalse(by_id[unlisted_id]["catalogStatus"]["inNotIncludedMain"])
            self.assertFalse(by_id[unlisted_id]["catalogStatus"]["inNotIncludedPr33"])

    def test_no_mojibake_or_forbidden_tokens(self):
        for label, content in (("markdown", self.md_text), ("json", self.json_text)):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {label}")


if __name__ == "__main__":
    unittest.main()
