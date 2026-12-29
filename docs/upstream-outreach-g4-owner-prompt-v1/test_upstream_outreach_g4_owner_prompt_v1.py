import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
MD_PATH = BASE / "UPSTREAM-OUTREACH-G4-OWNER-PROMPT-V1.md"
JSON_PATH = BASE / "upstream-outreach-g4-owner-prompt-v1.json"


class TestUpstreamOutreachG4OwnerPromptV1(unittest.TestCase):
    def setUp(self):
        self.md = MD_PATH.read_text(encoding="utf-8")
        self.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_metadata_and_counts(self):
        self.assertEqual(self.data["groupId"], "G4")
        self.assertEqual(self.data["bucket"], "hold")
        self.assertEqual(self.data["visibility"], "private_anonymized")
        self.assertEqual(self.data["targetCount"], 48)
        self.assertEqual(self.data["subGroupCount"], 4)
        self.assertEqual(len(self.data["groups"]), 4)
        self.assertEqual(sum(g["count"] for g in self.data["groups"]), 48)
        self.assertEqual(self.data["approvedAndSentCountUnchanged"], "24/79")
        self.assertEqual(self.data["promptMarkdown"], self.md)

    def test_sequential_non_overlapping_ordinals(self):
        seen = []
        for g in self.data["groups"]:
            seen.extend(range(g["ordinalStart"], g["ordinalEnd"] + 1))
            self.assertEqual(g["sourceCategory"], "hold")
            self.assertIn(g["subGroupId"], self.md)
        self.assertEqual(seen, list(range(1, 49)))

    def test_options_per_group(self):
        expected_labels = ["条件が揃うまで保留", "個別に進める", "終了扱い"]
        for g in self.data["groups"]:
            opts = g["options"]
            self.assertEqual([o["number"] for o in opts], [1, 2, 3])
            self.assertEqual([o["labelJa"] for o in opts], expected_labels)
            self.assertEqual(sum(1 for o in opts if o["recommended"]), 1)
            self.assertTrue(opts[0]["recommended"])
            for o in opts:
                self.assertTrue(o["effectJa"].strip())
                self.assertIn(o["labelJa"], self.md)

    def test_guards_all_false(self):
        for k, v in self.data["guards"].items():
            self.assertIs(v, False, f"guard {k} must be False")

    def test_anonymization_and_public_safety(self):
        content = self.md + "\n" + json.dumps(
            {k: v for k, v in self.data.items() if k != "promptMarkdown"},
            ensure_ascii=False,
        )
        self.assertNotIn("http://", content)
        self.assertNotIn("https://", content)
        self.assertNotIn("PERMISSION-", content)
        self.assertNotIn("HOLD-", content)
        self.assertNotIn("CONTRIBUTION-", content)
        self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", content))
        self.assertIsNone(re.search(r"(ghp_|github_pat_|AKIA|BEGIN PRIVATE KEY)", content))
        self.assertIn("何を判断してほしいか", self.md)
        self.assertIn("24/79", self.md)


if __name__ == "__main__":
    unittest.main()
