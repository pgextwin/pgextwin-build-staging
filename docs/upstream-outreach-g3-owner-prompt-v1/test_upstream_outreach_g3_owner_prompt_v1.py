import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
MD_PATH = BASE / "UPSTREAM-OUTREACH-G3-OWNER-PROMPT-V1.md"
JSON_PATH = BASE / "upstream-outreach-g3-owner-prompt-v1.json"


class TestUpstreamOutreachG3OwnerPromptV1(unittest.TestCase):
    def setUp(self):
        self.md = MD_PATH.read_text(encoding="utf-8")
        self.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_metadata_and_sync(self):
        self.assertEqual(self.data["groupId"], "G3")
        self.assertEqual(self.data["bucket"], "watch")
        self.assertEqual(self.data["visibility"], "private_anonymized")
        self.assertEqual(self.data["targetCount"], 2)
        self.assertEqual(len(self.data["items"]), 2)
        self.assertEqual(self.data["approvedAndSentCountUnchanged"], "24/79")
        self.assertEqual(self.data["promptMarkdown"], self.md)

    def test_options_and_recommendation(self):
        opts = self.data["options"]
        self.assertEqual([o["number"] for o in opts], [1, 2, 3])
        self.assertEqual([o["labelJa"] for o in opts], [
            "追加送信せず監視継続",
            "催促を送る",
            "終了扱い",
        ])
        self.assertEqual(sum(1 for o in opts if o["recommended"]), 1)
        self.assertTrue(opts[0]["recommended"])
        for o in opts:
            self.assertTrue(o["effectJa"].strip())
            self.assertIn(o["labelJa"], self.md)

    def test_guards_all_false(self):
        for k, v in self.data["guards"].items():
            self.assertIs(v, False, f"guard {k} must be False")

    def test_anonymization_and_public_safety(self):
        combined = self.md + "\n" + JSON_PATH.read_text(encoding="utf-8")
        self.assertNotIn("http://", combined)
        self.assertNotIn("https://", combined)
        self.assertNotIn("PERMISSION-", combined)
        self.assertNotIn("HOLD-", combined)
        self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", combined))
        self.assertIsNone(re.search(r"(ghp_|github_pat_|AKIA|BEGIN PRIVATE KEY)", combined))
        self.assertIn("何を判断してほしいか", self.md)
        self.assertIn("24/79", self.md)


if __name__ == "__main__":
    unittest.main()
