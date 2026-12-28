import json
from pathlib import Path
import unittest

BASE_DIR = Path(__file__).resolve().parent


class TestSiteReadmeDefectDirectApplyPack(unittest.TestCase):
    def test_site_56_entries_complete_and_http_200(self):
        data = json.loads(
            (BASE_DIR / "site-56-links-direct-apply.json").read_text(encoding="utf-8")
        )
        self.assertEqual(data["direct_apply_ready_count"], 56)
        self.assertEqual(data["total_defect_count"], 56)
        self.assertEqual(data["affected_file_count"], 26)
        self.assertTrue(data["all_target_urls_http_200"])
        self.assertEqual(len(data["entries"]), 56)
        for e in data["entries"]:
            self.assertEqual(e["target_repo"], "pgextwin/catalog")
            self.assertIn("../../../", e["before_string"])
            self.assertIn("https://github.com/pgextwin/catalog/blob/main/", e["after_string"])
            self.assertEqual(e["target_http_status"], 200)

    def test_readme_10_hunks_complete_and_non_empty(self):
        data = json.loads(
            (BASE_DIR / "readme-10-hunks-direct-apply.json").read_text(encoding="utf-8")
        )
        self.assertEqual(data["direct_apply_ready_count"], 10)
        self.assertEqual(data["total_readme_hunks"], 10)
        self.assertTrue(data["all_before_strings_exact_unique_match"])
        self.assertEqual(len(data["hunks"]), 10)
        repos = {h["target_repo"] for h in data["hunks"]}
        self.assertEqual(repos, {"pgextwin/catalog", "pgextwin/build"})
        for h in data["hunks"]:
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
