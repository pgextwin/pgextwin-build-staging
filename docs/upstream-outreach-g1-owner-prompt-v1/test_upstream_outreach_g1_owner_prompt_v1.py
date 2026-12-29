import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "upstream-outreach-g1-owner-prompt-v1.json")
MD_PATH = os.path.join(BASE_DIR, "UPSTREAM-OUTREACH-G1-OWNER-PROMPT-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestUpstreamOutreachG1OwnerPromptV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            cls.data = json.load(f)
        with open(MD_PATH, "r", encoding="utf-8") as f:
            cls.md = f.read()

    def test_scope_and_guards(self):
        self.assertEqual(self.data["groupId"], "G1")
        self.assertEqual(self.data["bucket"], "defer")
        self.assertEqual(self.data["targetCount"], 1)
        self.assertEqual(self.data["rowIds"], ["CONTRIBUTION-04"])
        for k, v in self.data["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")

    def test_prompt_structure_and_length(self):
        self.assertIn("何を判断してほしいか", self.md)
        self.assertIn("推奨", self.md)
        self.assertIn("1.", self.md)
        self.assertIn("2.", self.md)
        self.assertIn("3.", self.md)
        self.assertLessEqual(len(self.md.splitlines()), 35)

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
