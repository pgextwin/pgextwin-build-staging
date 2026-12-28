import base64
import json
import pathlib
import subprocess
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "cli-install-flow-docs-option-c-direct-apply.json"
README_PATH = PACK_DIR / "README.md"
USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"


def gh_fetch_file(repo: str, path: str, ref: str | None = None) -> str:
    endpoint = f"repos/{repo}/contents/{path}"
    if ref:
        endpoint += f"?ref={ref}"
    raw = subprocess.check_output(["gh", "api", endpoint, "--jq", ".content"], text=True).strip()
    return base64.b64decode(raw).decode("utf-8")


class TestCliInstallFlowDocsOptionC(unittest.TestCase):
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

    def test_01_en_ja_parity_and_option_c_flags(self) -> None:
        self.assertEqual(len(self.hunks), 16)
        self.assertFalse(self.data["install_completion_claim"])
        self.assertFalse(self.data["owner_legacy_pin_decision_approved"])
        self.assertEqual(self.data["option_c_premises"]["cli_target_version"], "1.0.1")
        self.assertEqual(self.data["option_c_premises"]["production_central_slots"], 296)
        self.assertTrue(self.data["option_c_premises"]["online_proof_auto_fetch"])
        self.assertEqual(self.data["option_c_premises"]["proof_dir_role"], "offline_override")
        self.assertTrue(self.data["option_c_premises"]["feed_install_authorized_flag_unchanged"])
        self.assertFalse(self.data["option_c_premises"]["rebuild_or_rerelease_required"])

        pairs: dict[str, set[str]] = {}
        for h in self.hunks:
            pairs.setdefault(h["pair_id"], set()).add(h["lang"])
            self.assertNotEqual(h["before_string"], h["after_string"])
        self.assertEqual(len(pairs), 8)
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

    def test_03_zero_overlap_with_1686_1691_and_1703(self) -> None:
        p1691 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/cli_download_origin_mismatch_fix_pack/cli-download-origin-mismatch-4-hunks-direct-apply.json",
                ref="cfd7e1476f09203754577fd30f9cbdfdd10c765c",
            )
        )["hunks"]
        p1686 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/site_readme_defect_direct_apply_pack/readme-10-hunks-direct-apply.json",
                ref="aae17f5327a537f9703f33f1ff92fa938d6623be",
            )
        )["hunks"]
        p1703 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/cli-install-public-docs-direct-apply-v1/cli-install-public-docs-direct-apply.json",
                ref="180ba74fa36bf1690570f3c3b0988ea9526d880b",
            )
        )["hunks"]

        for existing in p1691 + p1686 + p1703:
            for h in self.hunks:
                if (h["target_repo"], h["file_path"]) == (existing["target_repo"], existing["file_path"]):
                    self.assertNotIn(existing["before_string"], h["before_string"])
                    self.assertNotIn(h["before_string"], existing["before_string"])

    def test_04_option_c_content_and_placeholders(self) -> None:
        en_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "en")
        ja_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "ja")

        required_tokens = [
            "cli-v1.0.1",
            "1.0.1",
            "296",
            "InstallTrust",
            "installAuthorized=false",
            "--proof-dir DIR",
            "hypopg",
            "CREATE EXTENSION hypopg;",
            "OWNERS.json",
            "pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH [--proof-dir DIR] [--apply [--replace]] [--json]",
            "pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --offline (--cache DIR | --bundle DIR) --proof-dir DIR [--apply [--replace]] [--json]",
            "[--output DIR | --cache DIR]",
        ]
        for token in required_tokens:
            self.assertIn(token, en_after, f"EN after_string missing token: {token}")
            self.assertIn(token, ja_after, f"JA after_string missing token: {token}")

        for p in self.data["unconfirmed_placeholders"]:
            tok = p["token"]
            self.assertIn(tok, en_after, f"EN missing placeholder {tok}")
            self.assertIn(tok, ja_after, f"JA missing placeholder {tok}")
            self.assertIn(tok, self.readme, f"README missing placeholder {tok}")

        # Verify unapproved legacy-pin owner decision is documented honestly
        for must in ["1405931353", "central-extension-attested.yml", "1512723737", "未確定", "未承認"]:
            self.assertIn(must, self.readme, f"README missing owner decision detail: {must}")

    def test_05_public_urls_http_200(self) -> None:
        urls = self.data["verified_public_urls"]
        self.assertEqual(len(urls), 12)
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

    def test_06_no_private_leak_and_no_premature_completion_claim(self) -> None:
        combined = JSON_PATH.read_text(encoding="utf-8") + "\n" + self.readme
        for forbidden in ["private-prep", "hold 48", "hold48"]:
            self.assertNotIn(forbidden.lower(), combined.lower())
        self.assertIn("0/1", self.readme)


if __name__ == "__main__":
    unittest.main()
