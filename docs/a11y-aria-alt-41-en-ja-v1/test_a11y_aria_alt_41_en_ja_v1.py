import json
import re
import unittest
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "a11y-aria-alt-41-en-ja-v1.json"
MD_PATH = BASE_DIR / "A11Y-ARIA-ALT-41-EN-JA-V1.md"

SECRET_PATTERNS = [
    r"ghp_[A-Za-z0-9]+",
    r"gho_[A-Za-z0-9]+",
    r"github_pat_[A-Za-z0-9_]+",
    r"AKIA[0-9A-Z]{16}",
    r"BEGIN (?:RSA|OPENSSH|EC|PGP) PRIVATE KEY",
    r"/working_dir/",
    r"/home/",
    r"private-prep",
    r"私的マスタ",
    r"HOLD-LIVE",
]

BASE_REQUIRED = (
    "cardToggleAriaLabel",
    "statusBadgeAriaLabel",
    "detailAnchorAriaLabel",
    "officialLinkAriaLabel",
    "iconAltText",
    "socialImageAltInheritedFrom",
)


class TestA11yAriaAlt41EnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.md = MD_PATH.read_text(encoding="utf-8")

    def test_guards_counts_and_zero_placeholders(self):
        d = self.data
        self.assertEqual(d["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(d["unpublished"])
        self.assertFalse(d["published"])
        for k, v in d["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")
        entries = d["entries"]
        self.assertEqual(len(entries), 41)
        groups = Counter(e["group"] for e in entries)
        self.assertEqual(groups["approved_16"], 16)
        self.assertEqual(groups["not_included_23"], 23)
        self.assertEqual(groups["in_progress_2"], 2)
        c = d["counts"]
        self.assertEqual(c["readyUnitsTotal"], 82)
        self.assertEqual(c["readyUnitsEn"], 41)
        self.assertEqual(c["readyUnitsJa"], 41)
        self.assertEqual(c["remainingPlaceholderTypes"], 0)
        self.assertEqual(c["remainingPlaceholderUnits"], 0)

    def test_all_82_units_labels_complete(self):
        for e in self.data["entries"]:
            for lang in ("en", "ja"):
                blk = e[lang]
                for k in BASE_REQUIRED:
                    self.assertIn(k, blk)
                    self.assertGreater(len(blk[k].strip()), 5)
                if e["group"] == "approved_16":
                    self.assertIn("downloadSectionAriaLabel", blk)
                    self.assertIn("cliCopyButtonAriaLabel", blk)
                self.assertEqual(re.findall(r"\{\{[A-Z0-9_]+\}\}", json.dumps(blk, ensure_ascii=False)), [])

    def test_public_copy_safety(self):
        for label, content in [("json", JSON_PATH.read_text(encoding="utf-8")), ("md", self.md)]:
            for pat in SECRET_PATTERNS:
                self.assertIsNone(re.search(pat, content), f"{label} matched {pat}")


if __name__ == "__main__":
    unittest.main()
