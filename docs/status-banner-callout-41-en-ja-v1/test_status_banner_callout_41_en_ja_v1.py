import json
import os
import re
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "status-banner-callout-41-en-ja-v1.json")
MD_PATH = os.path.join(BASE_DIR, "STATUS-BANNER-CALLOUT-41-EN-JA-V1.md")

FORBIDDEN_PATTERNS = [
    r"HOLD-LIVE-01",
    r"095ebfc6",
    r"私的マスタ",
    r"internal\s+memo",
    r"BEGIN\s+PRIVATE\s+KEY",
    r"ghp_[A-Za-z0-9]{20,}",
]


class TestStatusBannerCallout41EnJaV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            cls.data = json.load(f)
        with open(MD_PATH, "r", encoding="utf-8") as f:
            cls.md = f.read()

    def test_guards_counts_and_placeholders(self):
        self.assertEqual(self.data["status"], "PRE_PUBLICATION_DRAFT")
        self.assertTrue(self.data["unpublished"])
        self.assertFalse(self.data["published"])
        for k, v in self.data["guards"].items():
            self.assertFalse(v, f"guard {k} must be False")

        c = self.data["counts"]
        self.assertEqual(c["totalEntities"], 41)
        self.assertEqual(c["readyUnitsTotal"], 82)
        self.assertEqual(c["readyUnitsEn"], 41)
        self.assertEqual(c["readyUnitsJa"], 41)
        self.assertEqual(c["byGroupEntities"], {"approved_16": 16, "not_included_23": 23, "in_progress_2": 2})
        self.assertEqual(c["byGroupUnits"], {"approved_16": 32, "not_included_23": 46, "in_progress_2": 4})
        self.assertEqual(c["remainingPlaceholderTypes"], 1)
        self.assertEqual(c["remainingPlaceholderUnits"], 18)

    def test_all_82_units_complete(self):
        entries = self.data["entries"]
        self.assertEqual(len(entries), 41)
        self.assertEqual(len({e["unitId"] for e in entries}), 41)
        ph_units = 0
        for e in entries:
            self.assertIn(e["tone"], ("info", "warning", "neutral", "restricted"))
            for lang in ("en", "ja"):
                b = e[lang]
                for field in ("displayName", "bannerHeadline", "calloutBody", "cautionNote", "primaryCtaLabel", "secondaryLinkLabel"):
                    self.assertTrue(b[field].strip(), f"{e['unitId']} {lang}.{field} empty")
            if e["remainingPlaceholders"]:
                ph_units += 2
                for p in e["remainingPlaceholders"]:
                    self.assertIn(p, e["en"]["calloutBody"])
                    self.assertIn(p, e["ja"]["calloutBody"])
        self.assertEqual(ph_units, 18)

    def test_public_copy_safety(self):
        combined = json.dumps(self.data, ensure_ascii=False) + "\n" + self.md
        for pat in FORBIDDEN_PATTERNS:
            self.assertIsNone(re.search(pat, combined, re.IGNORECASE), f"forbidden pattern matched: {pat}")


if __name__ == "__main__":
    unittest.main()
