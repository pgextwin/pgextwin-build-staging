import json
import pathlib
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "group-c1-formal-inclusion-dispatch-input.json"
MD_PATH = BASE_DIR / "GROUP-C1-FORMAL-INCLUSION-DISPATCH-INPUT.md"

EXPECTED_IDS = ["pg_jieba", "pg_tokenizer", "zhparser"]

FORBIDDEN_TOKENS = [
    "hold48",
    "private-prep",
    "/working_dir/",
    "TBD",
    "[Insert",
    "\ufffd",
]


class TestGroupC1FormalInclusionDispatchInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")

    def test_safety_guards_and_progress(self):
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertTrue(guards["publicSafeOnly"])
        for key in (
            "dispatched",
            "merged",
            "published",
            "formallyIncluded",
            "signed",
            "upstreamSent",
            "billed",
            "repoMutated",
        ):
            self.assertFalse(guards[key], f"safetyGuards.{key} must be False")

        progress = self.data["progress"]
        self.assertEqual(progress["dispatchInputBefore"], "0/3")
        self.assertEqual(progress["dispatchInputAfter"], "3/3")
        self.assertEqual(progress["groupCFormalCandidatesUnchanged"], "0/3")
        self.assertEqual(progress["formalIncludedUnchanged"], "0/3")

        refs = self.data["nonDuplicationReferences"]
        self.assertEqual(refs["releaseCopyPr"]["number"], 1828)
        self.assertEqual(refs["unconfirmedResolutionCopyPr"]["number"], 1860)

    def test_three_c1_dispatch_tickets(self):
        tickets = self.data["tickets"]
        self.assertEqual([t["id"] for t in tickets], EXPECTED_IDS)

        for t in tickets:
            self.assertTrue(t["officialUrl"].startswith("https://github.com/"))
            self.assertEqual(len(t["pinnedCommit"]), 40)
            di = t["dispatchInputs"]
            self.assertEqual(len(di["baseProbeHeadSha"]), 40)
            self.assertTrue(di["workflowFile"].startswith(".github/workflows/"))
            self.assertGreaterEqual(len(di["verifiedSuccessRuns"]), 1)
            self.assertFalse(di["notIncludedRemovalRequired"])
            self.assertEqual(len(t["resolutionSteps"]), 3)
            self.assertTrue(t["handoffSummaryCopy"]["en"].strip())
            self.assertTrue(t["handoffSummaryCopy"]["ja"].strip())
            self.assertGreaterEqual(len(t["unconfirmedItems"]), 3)
            for item in t["unconfirmedItems"]:
                self.assertTrue(item["item"].strip())
                self.assertTrue(item["resolutionCondition"].strip())
                self.assertTrue(item["verificationSource"].strip())
            self.assertIn(t["id"], self.md_text)

    def test_no_mojibake_or_forbidden_tokens(self):
        for label, content in (("markdown", self.md_text), ("json", self.json_text)):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {label}")


if __name__ == "__main__":
    unittest.main()
