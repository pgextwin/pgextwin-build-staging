import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
ONEPAGER = PACK_DIR / "OWNER-DECISION-ONEPAGER.md"
README = PACK_DIR / "README.md"

URL_RE = re.compile(r"https://[^\s\)\]`>」）（。、,]+")
PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_LEAK_RE = re.compile(r"(private-prep|PRIVATE_MASTER_)", re.IGNORECASE)

FORBIDDEN_CLAIMS_RE = [
    re.compile(r"winget\s*で\s*(入手|利用|インストール)\s*可能", re.IGNORECASE),
    re.compile(r"winget\s*から\s*インストール", re.IGNORECASE),
    re.compile(r"winget\s+install\b", re.IGNORECASE),
    re.compile(r"(available|live|installable)\s+(on|via|in)\s+winget", re.IGNORECASE),
    re.compile(r"winget\s*収録済み", re.IGNORECASE),
    re.compile(r"awesome-postgres\s*(収録済み|掲載済み|に収録)", re.IGNORECASE),
    re.compile(r"(listed|included|merged)\s+in\s+awesome-postgres", re.IGNORECASE),
    re.compile(r"中央ビルド"),
]

VERIFIED_URLS = {
    "https://pgextwin.github.io/catalog/ja/",
    "https://pgextwin.github.io/catalog/en/",
    "https://github.com/pgextwin/scoop-pgextwin",
    "https://github.com/microsoft/winget-pkgs/pull/519647",
    "https://github.com/dhamaniasad/awesome-postgres/pull/741",
}


class TestOwnerDecisionOnepager(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = ONEPAGER.read_text(encoding="utf-8")
        cls.readme_text = README.read_text(encoding="utf-8")

    def test_three_required_sections_and_pr_refs(self):
        for heading in ("## (1)", "## (2)", "## (3)"):
            self.assertIn(heading, self.text)
        for token in ("#1731", "#1728", "#519647", "#741"):
            self.assertIn(token, self.text)

    def test_upstream_79_counts_and_options_a_to_d(self):
        self.assertEqual(24 + 1 + 6 + 48, 79)
        for token in (
            "79 件",
            "ready 24 件",
            "defer 1 件",
            "watch 6 件",
            "48 件",
            "0/79 件",
            "選択肢 A",
            "選択肢 B",
            "選択肢 C",
            "選択肢 D",
            "3〜5 分以上",
            "5 分以上",
            "即停止",
        ):
            self.assertIn(token, self.text)

    def test_remaining_status_and_announcement_facts(self):
        for token in (
            "63 拡張・296 枠",
            "70/70 件",
            "非収録 29 件",
            "1.0.0",
            "提出済み・マージ待ち",
            "公開済み",
            "オーナー承認待ち",
        ):
            self.assertIn(token, self.text)

    def test_zero_forbidden_claims_placeholders_and_leaks(self):
        for path, content in ((ONEPAGER, self.text), (README, self.readme_text)):
            for pat in FORBIDDEN_CLAIMS_RE:
                self.assertIsNone(
                    pat.search(content),
                    f"Forbidden claim {pat.pattern!r} found in {path.name}",
                )
            self.assertIsNone(
                PLACEHOLDER_RE.search(content), f"Placeholder found in {path.name}"
            )
            self.assertIsNone(
                FORBIDDEN_LEAK_RE.search(content), f"Private leak found in {path.name}"
            )

    def test_all_urls_verified(self):
        urls = {u.rstrip(".,;:") for u in URL_RE.findall(self.text)}
        self.assertEqual(urls - VERIFIED_URLS, set())


if __name__ == "__main__":
    unittest.main()
