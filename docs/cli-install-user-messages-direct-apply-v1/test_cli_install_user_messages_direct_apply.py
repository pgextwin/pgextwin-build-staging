import base64
import json
import pathlib
import subprocess
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "cli-install-user-messages-direct-apply.json"
README_PATH = PACK_DIR / "README.md"
USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"

PRIOR_PACKS = [
    ("aae17f5327a537f9703f33f1ff92fa938d6623be", "docs/site_readme_defect_direct_apply_pack/readme-10-hunks-direct-apply.json"),
    ("cfd7e1476f09203754577fd30f9cbdfdd10c765c", "docs/cli_download_origin_mismatch_fix_pack/cli-download-origin-mismatch-4-hunks-direct-apply.json"),
    ("180ba74fa36bf1690570f3c3b0988ea9526d880b", "docs/cli-install-public-docs-direct-apply-v1/cli-install-public-docs-direct-apply.json"),
    ("cb2762791cf090d4f42be39f23f7f913475b6c1f", "docs/cli-install-flow-docs-option-c-v1/cli-install-flow-docs-option-c-direct-apply.json"),
    ("47fc6bfcedb08a67dcf6cf0a837463b3b0ac6f8f", "docs/cli-install-neon-correction-direct-apply-v1/cli-install-neon-correction-direct-apply.json"),
    ("8a455f4da7e1979832f3df2878833ee6ac36b0de", "docs/cli-install-remaining-docs-direct-apply-v1/cli-install-remaining-docs-direct-apply.json"),
]


def gh_fetch_file(repo: str, path: str, ref: str | None = None) -> str:
    endpoint = f"repos/{repo}/contents/{path}"
    if ref:
        endpoint += f"?ref={ref}"
    raw = subprocess.check_output(["gh", "api", endpoint, "--jq", ".content"], text=True).strip()
    return base64.b64decode(raw).decode("utf-8")


class TestCliInstallUserMessagesDirectApply(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.hunks = cls.data["hunks"]
        cls.prior_hunks = []
        for ref, path in PRIOR_PACKS:
            cls.prior_hunks.extend(
                json.loads(gh_fetch_file("pgextwin/pgextwin-build-staging", path, ref=ref))["hunks"]
            )
        cls.p1703 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/cli-install-public-docs-direct-apply-v1/cli-install-public-docs-direct-apply.json",
                ref="180ba74fa36bf1690570f3c3b0988ea9526d880b",
            )
        )["hunks"]
        cls.p1707 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/cli-install-neon-correction-direct-apply-v1/cli-install-neon-correction-direct-apply.json",
                ref="47fc6bfcedb08a67dcf6cf0a837463b3b0ac6f8f",
            )
        )["hunks"]

    def test_01_structure_and_en_ja_parity(self) -> None:
        self.assertEqual(len(self.hunks), 5)
        self.assertFalse(self.data["install_completion_claim"])
        doc_pairs: dict[str, set[str]] = {}
        for h in self.hunks:
            self.assertNotEqual(h["before_string"], h["after_string"])
            if h["lang"] in ("en", "ja"):
                doc_pairs.setdefault(h["pair_id"], set()).add(h["lang"])
        self.assertEqual(len(doc_pairs), 2)
        for pid, langs in doc_pairs.items():
            self.assertEqual(langs, {"en", "ja"}, f"Pair {pid} missing EN/JA symmetry")

    def test_02_exact_one_to_one_match_on_code_and_post_1703_1707_docs(self) -> None:
        # 1) CLI-MSG-01 against live Program.cs
        prog = gh_fetch_file("pgextwin/catalog", "dotnet/src/PgExtWin.Cli/Program.cs")
        h1 = self.hunks[0]
        self.assertEqual(prog.count(h1["before_string"]), 1)

        # 2) CLI-MSG-02..05 against post-#1703 + post-#1707 live docs
        for h in self.hunks[1:]:
            text = gh_fetch_file(h["target_repo"], h["file_path"])
            for prior in self.p1703 + self.p1707:
                if (prior["target_repo"], prior["file_path"]) == (h["target_repo"], h["file_path"]):
                    self.assertEqual(text.count(prior["before_string"]), 1, f"Prior {prior['id']} failed")
                    text = text.replace(prior["before_string"], prior["after_string"], 1)
            self.assertEqual(
                text.count(h["before_string"]),
                1,
                f"Hunk {h['id']} expected 1 match on post-#1703/#1707 {h['file_path']}",
            )

    def test_03_zero_duplicate_before_string_with_prior_prs(self) -> None:
        prior_set = {
            (h["target_repo"], h["file_path"], h["before_string"]) for h in self.prior_hunks
        }
        for h in self.hunks:
            self.assertNotIn((h["target_repo"], h["file_path"], h["before_string"]), prior_set)

    def test_04_exact_cli_output_tokens_in_en_and_ja(self) -> None:
        en_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "en")
        ja_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "ja")
        for tok in [
            "Verified plan only:",
            "No PostgreSQL file changed.",
            "Applied:",
            "install_route_not_approved",
            "verification_failed",
            "The Catalog, receipt or asset failed verification.",
            "local_io_error",
            "JOURNAL.json",
            "OWNERS.json",
        ]:
            self.assertIn(tok, en_after, f"EN missing {tok}")
            self.assertIn(tok, ja_after, f"JA missing {tok}")
        self.assertIn("{{CLI_INSTALL_VERSION}}", self.hunks[0]["after_string"])
        self.assertIn("{{CLI_INSTALL_VERSION}}", self.readme)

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
