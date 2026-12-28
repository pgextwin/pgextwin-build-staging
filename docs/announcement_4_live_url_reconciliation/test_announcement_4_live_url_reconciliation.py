from pathlib import Path
import re
import unittest

BASE_DIR = Path(__file__).resolve().parent
ANNOUNCEMENT_FILES = ("DISCUSSION-EN.md", "DISCUSSION-JA.md", "SHORT-EN.md", "SHORT-JA.md")


class TestAnnouncement4LiveUrlReconciliation(unittest.TestCase):
    def test_zero_unresolved_placeholders_in_all_four_announcements(self):
        pat = re.compile(r"\{\{[^}]+\}\}|TBD|PLACEHOLDER", re.IGNORECASE)
        for fname in ANNOUNCEMENT_FILES:
            text = (BASE_DIR / fname).read_text(encoding="utf-8")
            self.assertIsNone(pat.search(text), f"Unresolved placeholder found in {fname}")

    def test_required_live_urls_present_in_all_four_announcements(self):
        required = (
            "2026-12-28",
            "https://pgextwin.github.io/catalog",
            "https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0",
            "https://github.com/pgextwin/build/releases",
        )
        for fname in ANNOUNCEMENT_FILES:
            text = (BASE_DIR / fname).read_text(encoding="utf-8")
            for token in required:
                self.assertIn(token, text, f"Missing {token!r} in {fname}")

    def test_discussion_files_include_pinned_feed_and_repo_urls(self):
        extra = (
            "https://pgextwin.github.io/catalog/feed/v1/current.json",
            "https://github.com/pgextwin/build",
            "https://github.com/pgextwin/catalog",
        )
        for fname in ("DISCUSSION-EN.md", "DISCUSSION-JA.md"):
            text = (BASE_DIR / fname).read_text(encoding="utf-8")
            for token in extra:
                self.assertIn(token, text, f"Missing {token!r} in {fname}")

    def test_no_private_prep_or_stale_leaks(self):
        forbidden = ("private-prep", "hold48", "noindex", "private preview", "G-XXXXXXXX", "pgextwin-build-staging")
        for fname in ANNOUNCEMENT_FILES:
            text = (BASE_DIR / fname).read_text(encoding="utf-8")
            for word in forbidden:
                self.assertNotIn(word, text, f"Unexpected {word!r} in {fname}")


if __name__ == "__main__":
    unittest.main()
