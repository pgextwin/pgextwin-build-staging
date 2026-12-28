import json
from pathlib import Path
import unittest

BASE_DIR = Path(__file__).resolve().parent


class TestNotIncludedResidualDefectsPack(unittest.TestCase):
    def test_counts_and_five_hunks_complete(self):
        data = json.loads(
            (BASE_DIR / "not-included-residual-5-hunks-direct-apply.json").read_text(
                encoding="utf-8"
            )
        )
        c = data["live_check_counts"]
        self.assertEqual(c["non_included_en_ja_paired_items"], 29)
        self.assertEqual(c["unique_official_item_urls_checked"], 28)
        self.assertEqual(c["unique_official_item_urls_http_200"], 28)
        self.assertEqual(c["broken_official_links"], 0)
        self.assertEqual(c["en_ja_id_date_url_mismatches"], 0)
        self.assertEqual(c["residual_defects_found"], 5)
        self.assertEqual(len(data["hunks"]), 5)
        for h in data["hunks"]:
            self.assertEqual(h["evidence_http_status"], 200)
            self.assertNotEqual(h["before_string"], h["after_string"])

    def test_typo_hunks_fix_taisho_byte_to_binary(self):
        data = json.loads(
            (BASE_DIR / "not-included-residual-5-hunks-direct-apply.json").read_text(
                encoding="utf-8"
            )
        )
        typo_hunks = [h for h in data["hunks"] if h["defect_type"] == "ja_typo"]
        self.assertEqual(len(typo_hunks), 3)
        for h in typo_hunks:
            self.assertIn("対象バイト", h["before_string"])
            self.assertIn("対象バイナリ", h["after_string"])
            self.assertNotIn("対象バイト", h["after_string"])

    def test_no_private_prep_or_stale_leaks(self):
        forbidden = ("private-prep", "hold48", "noindex", "private preview", "G-XXXXXXXX")
        for path in BASE_DIR.iterdir():
            if path.suffix in (".md", ".json"):
                text = path.read_text(encoding="utf-8")
                for word in forbidden:
                    self.assertNotIn(word, text, f"Unexpected {word!r} in {path.name}")


if __name__ == "__main__":
    unittest.main()
