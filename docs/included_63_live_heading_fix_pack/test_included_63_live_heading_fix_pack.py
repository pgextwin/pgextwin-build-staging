import json
from pathlib import Path
import unittest

BASE_DIR = Path(__file__).resolve().parent


class TestIncluded63LiveHeadingFixPack(unittest.TestCase):
    def test_counts_and_four_heading_hunks(self):
        data = json.loads(
            (BASE_DIR / "included-63-stale-heading-4-hunks-direct-apply.json").read_text(
                encoding="utf-8"
            )
        )
        c = data["live_check_counts"]
        self.assertEqual(c["included_extensions_verified"], 63)
        self.assertEqual(c["included_slots_verified"], 296)
        self.assertEqual(c["en_ja_extension_parity_matches"], 63)
        self.assertEqual(c["site_vs_signed_feed_slot_matches"], 296)
        self.assertEqual(c["broken_links"], 0)
        self.assertEqual(c["stale_heading_defects_found"], 4)
        self.assertEqual(len(data["hunks"]), 4)
        for h in data["hunks"]:
            self.assertEqual(h["target_repo"], "pgextwin/catalog")
            self.assertEqual(h["evidence_http_status"], 200)
            self.assertNotEqual(h["before_string"], h["after_string"])

    def test_no_private_prep_or_stale_leaks(self):
        forbidden = ("private-prep", "hold48", "noindex", "private preview", "G-XXXXXXXX")
        for path in BASE_DIR.iterdir():
            if path.suffix in (".md", ".json"):
                text = path.read_text(encoding="utf-8")
                for word in forbidden:
                    self.assertNotIn(word, text, f"Unexpected {word!r} in {path.name}")


if __name__ == "__main__":
    unittest.main()
