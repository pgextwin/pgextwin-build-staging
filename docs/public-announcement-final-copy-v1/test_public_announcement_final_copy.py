import base64
import json
import pathlib
import re
import subprocess
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
SUMMARY_MD = PACK_DIR / "OWNER-APPROVAL-SUMMARY.md"
X_JA_MD = PACK_DIR / "ANNOUNCEMENT-X-JA.md"
X_EN_MD = PACK_DIR / "ANNOUNCEMENT-X-EN.md"
GH_MD = PACK_DIR / "ANNOUNCEMENT-GITHUB-DISCUSSION-README-JA-EN.md"

USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)
URL_RE = re.compile(r"https://[^\s)`>]+")
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def x_weighted_len(text: str) -> int:
    # X counts each URL as 23 chars; non-ASCII CJK/fullwidth chars count as 2, ASCII as 1.
    replaced = URL_RE.sub("x" * 23, text.strip())
    total = 0
    for ch in replaced:
        total += 1 if ord(ch) < 128 else 2
    return total


def extract_code_blocks(md_text: str, lang: str = "text") -> list[str]:
    return re.findall(rf"```{lang}\n(.*?)\n```", md_text, re.S)


class TestPublicAnnouncementFinalCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.summary = SUMMARY_MD.read_text(encoding="utf-8")
        cls.x_ja = X_JA_MD.read_text(encoding="utf-8")
        cls.x_en = X_EN_MD.read_text(encoding="utf-8")
        cls.gh_md = GH_MD.read_text(encoding="utf-8")
        cls.all_text = "\n".join([cls.summary, cls.x_ja, cls.x_en, cls.gh_md])

    def test_01_live_feed_and_release_facts_match(self) -> None:
        raw = subprocess.check_output(
            ["curl", "-fsSL", "-A", USER_AGENT, "https://pgextwin.github.io/catalog/feed/v1/current.json"]
        )
        outer = json.loads(raw.decode("utf-8"))
        feed = json.loads(base64.b64decode(outer["feedBytesBase64"]).decode("utf-8"))

        central = [it for it in feed["items"] if it.get("origin") == "central"]
        distinct_exts = {it["name"] for it in central}
        pgs = sorted({it["pgMajor"] for it in central if it.get("pgMajor") is not None})
        self.assertEqual(len(distinct_exts), 63)
        self.assertEqual(len(central), 296)
        self.assertEqual(pgs, [15, 16, 17, 18, 19])

        for doc in [self.summary, self.x_ja, self.x_en, self.gh_md]:
            self.assertIn("63", doc)
            self.assertIn("296", doc)
            self.assertIn("15–19", doc)

        self.assertIn("a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe", self.gh_md)
        self.assertIn("10,091,520", self.gh_md)

    def test_02_all_cited_urls_return_http_200(self) -> None:
        urls = sorted(set(URL_RE.findall(self.all_text)))
        self.assertGreaterEqual(len(urls), 10)
        for u in urls:
            u_clean = u.rstrip(".,;:））」』")
            req = urllib.request.Request(u_clean, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=20) as resp:
                self.assertEqual(resp.status, 200, f"Non-200 URL: {u_clean}")

    def test_03_x_posts_within_280_weighted_chars(self) -> None:
        ja_posts = extract_code_blocks(self.x_ja, "text")
        en_posts = extract_code_blocks(self.x_en, "text")
        self.assertEqual(len(ja_posts), 4)  # 1 single + 3 thread
        self.assertEqual(len(en_posts), 4)  # 1 single + 3 thread

        for idx, p in enumerate(ja_posts, 1):
            w = x_weighted_len(p)
            self.assertLessEqual(w, 280, f"JA X post #{idx} exceeds 280 weighted chars ({w}): {p}")
        for idx, p in enumerate(en_posts, 1):
            w = x_weighted_len(p)
            self.assertLessEqual(w, 280, f"EN X post #{idx} exceeds 280 weighted chars ({w}): {p}")

    def test_04_no_unmerged_pr_misrepresentation_or_private_leaks(self) -> None:
        # Must not claim WinGet or awesome-postgres are already merged/listed/available
        lower_copy = "\n".join([self.x_ja, self.x_en, self.gh_md]).lower()
        for bad_claim in [
            "winget収録済み",
            "wingetに収録",
            "wingetで利用可能",
            "awesome-postgres収録済み",
            "awesome-postgresに掲載",
            "available on winget",
            "available via winget",
            "listed in awesome-postgres",
            "merged into winget",
        ]:
            self.assertNotIn(bad_claim, lower_copy, f"Misleading unmerged PR claim found: {bad_claim}")

        # Must have zero unresolved placeholders and zero private/hold48 mentions
        self.assertEqual(TOKEN_RE.findall(self.all_text), [])
        for forbidden in ["private-prep", "hold48", "hold_48", "clean-candidate", "pgextwin-build-staging"]:
            self.assertNotIn(forbidden, self.all_text.lower(), f"Forbidden internal/private marker found: {forbidden}")


if __name__ == "__main__":
    unittest.main()
