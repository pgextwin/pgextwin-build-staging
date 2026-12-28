import json
from pathlib import Path
import unittest

BASE_DIR = Path(__file__).resolve().parent


class TestCliDownloadOriginMismatchFixPack(unittest.TestCase):
    def test_counts_and_four_command_hunks(self):
        data = json.loads(
            (BASE_DIR / "cli-download-origin-mismatch-4-hunks-direct-apply.json").read_text(
                encoding="utf-8"
            )
        )
        c = data["live_check_counts"]
        self.assertEqual(c["checked_doc_pages"], 42)
        self.assertEqual(c["cli_command_lines_verified"], 224)
        self.assertEqual(c["unique_external_urls_checked"], 14)
        self.assertEqual(c["unique_external_urls_http_200"], 14)
        self.assertEqual(c["cli_install_subcommand_false_claims"], 0)
        self.assertEqual(c["origin_mismatch_defects_found"], 4)
        self.assertEqual(len(data["hunks"]), 4)
        for h in data["hunks"]:
            self.assertEqual(h["evidence_http_status"], 200)
            self.assertIn("download postgis --origin central", h["before_string"])
            self.assertIn("download vector --origin central", h["after_string"])

    def test_no_private_prep_or_stale_leaks(self):
        forbidden = ("private-prep", "hold48", "noindex", "private preview", "G-XXXXXXXX")
        for path in BASE_DIR.iterdir():
            if path.suffix in (".md", ".json"):
                text = path.read_text(encoding="utf-8")
                for word in forbidden:
                    self.assertNotIn(word, text, f"Unexpected {word!r} in {path.name}")


if __name__ == "__main__":
    unittest.main()
