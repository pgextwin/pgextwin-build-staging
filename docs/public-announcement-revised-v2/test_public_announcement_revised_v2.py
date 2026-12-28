import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
X_JA = PACK_DIR / "ANNOUNCEMENT-X-JA.md"
X_EN = PACK_DIR / "ANNOUNCEMENT-X-EN.md"
DISC = PACK_DIR / "ANNOUNCEMENT-GITHUB-DISCUSSION-README-JA-EN.md"
SUMMARY = PACK_DIR / "OWNER-APPROVAL-SUMMARY.md"
CHANGELOG = PACK_DIR / "CHANGELOG-AND-SOURCES.md"

USER_FACING_DOCS = (X_JA, X_EN, DISC, SUMMARY)
ALL_DOCS = (X_JA, X_EN, DISC, SUMMARY, CHANGELOG)

URL_RE = re.compile(r"https://[^\s\)\]`>」）（。、,]+")
PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_LEAK_RE = re.compile(r"(private-prep|hold48|hold\s*48)", re.IGNORECASE)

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


def x_weighted_len(text: str) -> int:
    """Compute X weighted character count (URLs=23, ASCII/Latin-1=1, CJK/wide=2)."""
    replaced = URL_RE.sub("X" * 23, text.strip())
    total = 0
    for ch in replaced:
        total += 1 if ord(ch) <= 0x10FF or ch in ("–", "—", "…") else 2
    return total


def extract_text_blocks(md_text: str) -> list[str]:
    return re.findall(r"```text\n(.*?)\n```", md_text, re.S)


class TestPublicAnnouncementRevisedV2(unittest.TestCase):
    def test_x_posts_within_280_weighted_chars(self):
        for path in (X_JA, X_EN):
            blocks = extract_text_blocks(path.read_text(encoding="utf-8"))
            self.assertEqual(len(blocks), 4, f"Expected 4 post blocks in {path.name}")
            for idx, post in enumerate(blocks, 1):
                wlen = x_weighted_len(post)
                self.assertLessEqual(
                    wlen,
                    280,
                    f"{path.name} post #{idx} exceeds 280 weighted chars ({wlen}): {post}",
                )

    def test_required_facts_and_numbers_present(self):
        x_ja = X_JA.read_text(encoding="utf-8")
        x_en = X_EN.read_text(encoding="utf-8")
        disc = DISC.read_text(encoding="utf-8")

        for text in (x_ja, x_en, disc):
            for token in ("63", "296", "70", "29", "1.0.0", "519647", "741", "scoop-pgextwin"):
                self.assertIn(token, text)

        # CLI 1.0.0 exact size & SHA-256 in Discussion/README
        self.assertIn("10,091,520 bytes", disc)
        self.assertIn(
            "a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe", disc
        )
        # Split README mention
        self.assertIn("二分構成", disc)
        self.assertIn("For PostgreSQL users", disc)
        self.assertIn("For extension developers and upstream maintainers", disc)

    def test_zero_forbidden_claims_in_user_facing_docs(self):
        for path in USER_FACING_DOCS:
            content = path.read_text(encoding="utf-8")
            for pattern in FORBIDDEN_CLAIMS_RE:
                self.assertIsNone(
                    pattern.search(content),
                    f"Forbidden claim {pattern.pattern!r} found in {path.name}",
                )

    def test_zero_placeholders_and_zero_private_leaks(self):
        for path in ALL_DOCS:
            content = path.read_text(encoding="utf-8")
            self.assertIsNone(
                PLACEHOLDER_RE.search(content),
                f"Placeholder found in {path.name}",
            )
            self.assertIsNone(
                FORBIDDEN_LEAK_RE.search(content),
                f"Private/hold leak found in {path.name}",
            )

    def test_all_urls_are_verified_allowlist(self):
        for path in ALL_DOCS:
            content = path.read_text(encoding="utf-8")
            urls = {u.rstrip(".,;:") for u in URL_RE.findall(content)}
            unexpected = urls - VERIFIED_URLS
            self.assertEqual(
                unexpected,
                set(),
                f"Unverified URLs in {path.name}: {unexpected}",
            )


if __name__ == "__main__":
    unittest.main()
