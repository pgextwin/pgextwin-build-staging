import base64
import json
import pathlib
import subprocess
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "cli-install-recovery-flow-direct-apply.json"
README_PATH = PACK_DIR / "README.md"
USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"

PRIOR_PACKS = [
    ("aae17f5327a537f9703f33f1ff92fa938d6623be", "docs/site_readme_defect_direct_apply_pack/readme-10-hunks-direct-apply.json"),
    ("cfd7e1476f09203754577fd30f9cbdfdd10c765c", "docs/cli_download_origin_mismatch_fix_pack/cli-download-origin-mismatch-4-hunks-direct-apply.json"),
    ("180ba74fa36bf1690570f3c3b0988ea9526d880b", "docs/cli-install-public-docs-direct-apply-v1/cli-install-public-docs-direct-apply.json"),
    ("cb2762791cf090d4f42be39f23f7f913475b6c1f", "docs/cli-install-flow-docs-option-c-v1/cli-install-flow-docs-option-c-direct-apply.json"),
    ("47fc6bfcedb08a67dcf6cf0a837463b3b0ac6f8f", "docs/cli-install-neon-correction-direct-apply-v1/cli-install-neon-correction-direct-apply.json"),
    ("8a455f4da7e1979832f3df2878833ee6ac36b0de", "docs/cli-install-remaining-docs-direct-apply-v1/cli-install-remaining-docs-direct-apply.json"),
    ("dda27cce808a0809546cde5a504522db77c16692", "docs/cli-install-user-messages-direct-apply-v1/cli-install-user-messages-direct-apply.json"),
]


def gh_fetch_file(repo: str, path: str, ref: str | None = None) -> str:
    endpoint = f"repos/{repo}/contents/{path}"
    if ref:
        endpoint += f"?ref={ref}"
    raw = subprocess.check_output(["gh", "api", endpoint, "--jq", ".content"], text=True).strip()
    return base64.b64decode(raw).decode("utf-8")


class TestCliInstallRecoveryFlowDirectApply(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.hunks = cls.data["hunks"]
        cls.live_files: dict[tuple[str, str], str] = {}
        for h in cls.hunks:
            key = (h["target_repo"], h["file_path"])
            if key not in cls.live_files:
                cls.live_files[key] = gh_fetch_file(h["target_repo"], h["file_path"])

    def test_01_en_ja_parity_and_counts(self) -> None:
        self.assertEqual(len(self.hunks), 4)
        self.assertFalse(self.data["install_completion_claim"])
        pairs: dict[str, set[str]] = {}
        for h in self.hunks:
            pairs.setdefault(h["pair_id"], set()).add(h["lang"])
            self.assertNotEqual(h["before_string"], h["after_string"])
        self.assertEqual(len(pairs), 2)
        for pid, langs in pairs.items():
            self.assertEqual(langs, {"en", "ja"}, f"Pair {pid} missing EN/JA symmetry")

    def test_02_exact_one_to_one_live_match(self) -> None:
        for h in self.hunks:
            content = self.live_files[(h["target_repo"], h["file_path"])]
            count = content.count(h["before_string"])
            self.assertEqual(
                count,
                1,
                f"Hunk {h['id']} ({h['target_repo']}:{h['file_path']}) expected 1 match in live main, got {count}",
            )

    def test_03_zero_file_overlap_with_all_prior_prs(self) -> None:
        prior_files = set()
        for ref, path in PRIOR_PACKS:
            for existing in json.loads(gh_fetch_file("pgextwin/pgextwin-build-staging", path, ref=ref))["hunks"]:
                prior_files.add((existing["target_repo"], existing["file_path"]))
        for h in self.hunks:
            self.assertNotIn(
                (h["target_repo"], h["file_path"]),
                prior_files,
                f"Target file {h['target_repo']}:{h['file_path']} overlaps a prior PR",
            )

    def test_04_recovery_pillars_and_tokens(self) -> None:
        en_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "en")
        ja_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "ja")
        for tok in [
            "JOURNAL.json",
            "OWNERS.json",
            "pending",
            "verification_failed",
            "local_io_error",
            "--replace",
            "1512723678",
            "https://github.com/pgextwin/catalog/issues",
            "https://github.com/pgextwin/build/issues",
            "https://github.com/pgextwin/catalog/discussions",
        ]:
            self.assertIn(tok, en_after, f"EN missing {tok}")
            self.assertIn(tok, ja_after, f"JA missing {tok}")

        for t in self.data["unconfirmed_tokens"]:
            tok = t["token"]
            self.assertIn(tok, en_after, f"EN missing token {tok}")
            self.assertIn(tok, ja_after, f"JA missing token {tok}")
            self.assertIn(tok, self.readme, f"README missing token {tok}")

        for bad in ["1405931353", "cli-v1.0.1", "自動取得"]:
            self.assertNotIn(bad, en_after)
            self.assertNotIn(bad, ja_after)

    def test_05_public_urls_http_200(self) -> None:
        urls = self.data["verified_public_urls"]
        self.assertEqual(len(urls), 9)
        for url in urls:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    status = resp.status
            except Exception:
                req_get = urllib.request.Request(url, method="GET", headers={"User-Agent": USER_AGENT})
                with urllib.request.urlopen(req_get, timeout=15) as resp:
                    status = resp.status
            self.assertEqual(status, 200, f"URL {url} returned HTTP {status}")

    def test_06_no_private_leak_and_zero_completion_claim(self) -> None:
        combined = JSON_PATH.read_text(encoding="utf-8") + "\n" + self.readme
        for forbidden in ["private-prep", "hold 48", "hold48"]:
            self.assertNotIn(forbidden.lower(), combined.lower())
        self.assertIn("0/1", self.readme)


if __name__ == "__main__":
    unittest.main()
