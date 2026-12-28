import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
PACK_MD = PACK_DIR / "ANNOUNCEMENT-POST-READY-PACK.md"
README_MD = PACK_DIR / "README.md"

URL_RE = re.compile(r"https://[^\s\)\]`>」）（。、,]+")
PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_LEAK_RE = re.compile(r"(private-prep|hold48|hold\s*48|PRIVATE_MASTER_)", re.IGNORECASE)

FORBIDDEN_CLAIMS_RE = [
    re.compile(r"winget\s*で\s*(入手|利用|インストール)\s*可能", re.IGNORECASE),
    re.compile(r"winget\s*から\s*インストール", re.IGNORECASE),
    re.compile(r"winget\s+install\b", re.IGNORECASE),
    re.compile(r"(available|live|installable)\s+(on|via|in)\s+winget", re.IGNORECASE),
    re.compile(r"install\s+via\s+winget", re.IGNORECASE),
    re.compile(r"winget\s*収録済み", re.IGNORECASE),
    re.compile(r"awesome-postgres\s*(収録済み|掲載済み|に収録)", re.IGNORECASE),
    re.compile(r"(listed|included|merged)\s+in\s+awesome-postgres", re.IGNORECASE),
    re.compile(r"中央ビルド"),
]

VERIFIED_URLS = {
    "https://github.com/pgextwin/catalog/discussions",
    "https://pgextwin.github.io/catalog/ja/",
    "https://pgextwin.github.io/catalog/ja/not-included.html",
    "https://pgextwin.github.io/catalog/en/",
    "https://github.com/pgextwin/catalog",
    "https://github.com/pgextwin/build",
    "https://github.com/pgextwin/scoop-pgextwin",
    "https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0",
    "https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md",
    "https://github.com/pgextwin/catalog/blob/main/site/ja/docs/quickstart.md",
    "https://github.com/pgextwin/catalog/blob/main/site/ja/docs/install.md",
    "https://github.com/pgextwin/catalog/blob/main/site/ja/docs/cli-reference.md",
    "https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md",
    "https://github.com/pgextwin/catalog/blob/main/site/en/docs/quickstart.md",
    "https://github.com/pgextwin/catalog/blob/main/site/en/docs/install.md",
    "https://github.com/pgextwin/catalog/blob/main/site/en/docs/cli-reference.md",
    "https://github.com/microsoft/winget-pkgs/pull/519647",
    "https://github.com/dhamaniasad/awesome-postgres/pull/741",
}

EXPECTED_X_WEIGHTED_LENGTHS = [263, 246, 276, 235, 271, 269, 261, 232]


def x_weighted_len(text: str) -> int:
    replaced = URL_RE.sub("X" * 23, text.strip())
    return sum(1 if ord(ch) <= 0x10FF or ch in ("–", "—", "…") else 2 for ch in replaced)


class TestAnnouncementPostReadyPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = PACK_MD.read_text(encoding="utf-8")
        cls.readme_text = README_MD.read_text(encoding="utf-8")

    def test_discussions_live_category_and_order_checklist(self):
        for token in (
            "hasDiscussionsEnabled",
            "`true`",
            "**`Announcements`**",
            "`announcements`",
            "https://github.com/pgextwin/catalog/discussions",
            "15〜30 分以上",
            "- [ ] **GitHub Discussion（日本語）**",
            "- [ ] **GitHub Discussion（英語）**",
            "- [ ] **X（日本語）**",
            "- [ ] **X（英語）**",
        ):
            self.assertIn(token, self.text)

    def test_all_8_x_posts_exact_weighted_lengths_under_280(self):
        # Extract text blocks: first 2 are Discussion JA/EN titles, next 8 are X posts (JA 4 + EN 4)
        blocks = re.findall(r"```text\n(.*?)\n```", self.text, re.S)
        self.assertEqual(len(blocks), 10, f"Expected 10 text blocks (2 titles + 8 X posts), got {len(blocks)}")
        x_posts = blocks[2:]
        actual_lengths = [x_weighted_len(p) for p in x_posts]
        self.assertEqual(actual_lengths, EXPECTED_X_WEIGHTED_LENGTHS)
        for idx, wlen in enumerate(actual_lengths, 1):
            self.assertLessEqual(wlen, 280, f"X post #{idx} exceeds 280 ({wlen})")

    def test_required_facts_and_pr_numbers(self):
        for token in (
            "63",
            "70/70",
            "29",
            "296",
            "1.0.0",
            "#519647",
            "#741",
            "10,091,520 bytes",
            "a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe",
            "提出済み・マージ待ち",
            "公開済み",
        ):
            self.assertIn(token, self.text)

    def test_zero_forbidden_claims_placeholders_and_leaks(self):
        for path, content in ((PACK_MD, self.text), (README_MD, self.readme_text)):
            for pat in FORBIDDEN_CLAIMS_RE:
                self.assertIsNone(
                    pat.search(content),
                    f"Forbidden claim {pat.pattern!r} found in {path.name}",
                )
            self.assertIsNone(
                PLACEHOLDER_RE.search(content), f"Placeholder found in {path.name}"
            )
            self.assertIsNone(
                FORBIDDEN_LEAK_RE.search(content), f"Private/hold leak found in {path.name}"
            )

    def test_all_urls_verified(self):
        urls = {u.rstrip(".,;:") for u in URL_RE.findall(self.text)}
        self.assertEqual(urls - VERIFIED_URLS, set())


if __name__ == "__main__":
    unittest.main()
