import base64
import json
import pathlib
import subprocess
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "cli-install-public-docs-direct-apply.json"
README_PATH = PACK_DIR / "README.md"
USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"


def gh_fetch_file(repo: str, path: str, ref: str | None = None) -> str:
    endpoint = f"repos/{repo}/contents/{path}"
    if ref:
        endpoint += f"?ref={ref}"
    raw = subprocess.check_output(["gh", "api", endpoint, "--jq", ".content"], text=True).strip()
    return base64.b64decode(raw).decode("utf-8")


class TestCliInstallPublicDocsDirectApply(unittest.TestCase):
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

    def test_01_en_ja_parity_and_structure(self) -> None:
        self.assertEqual(len(self.hunks), 18)
        self.assertFalse(self.data["install_completion_claim"])
        pairs: dict[str, set[str]] = {}
        for h in self.hunks:
            pairs.setdefault(h["pair_id"], set()).add(h["lang"])
            self.assertNotEqual(h["before_string"], h["after_string"])
        self.assertEqual(len(pairs), 9)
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

    def test_03_zero_overlap_with_1686_and_1691(self) -> None:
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

        for existing in p1691 + p1686:
            for h in self.hunks:
                if (h["target_repo"], h["file_path"]) == (existing["target_repo"], existing["file_path"]):
                    self.assertNotIn(existing["before_string"], h["before_string"])
                    self.assertNotIn(h["before_string"], existing["before_string"])

    def test_04_real_cli_syntax_and_error_rollback_coverage(self) -> None:
        en_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "en")
        ja_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "ja")

        required_tokens = [
            "pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --proof-dir DIR [--apply [--replace]] [--json]",
            "pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --offline (--cache DIR | --bundle DIR) --proof-dir DIR [--apply [--replace]] [--json]",
            "[--output DIR | --cache DIR]",
            "INSTALL-AUTHORIZATION.json",
            "INSTALL-AUTHORIZATION.sigstore.json",
            "ARTIFACT-PROVENANCE.sigstore.json",
            "install_trust_not_configured",
            "install_proofs_required",
            "install_asset_too_large",
            "unsupported_install_target",
            "PostgreSQL must be stopped by the operator.",
            "Unowned or modified destination.",
            "Changing owned bytes requires --replace.",
            "Previous authorization watermark cannot be replayed.",
            "Interrupted transaction requires reviewed recovery.",
            "JOURNAL.json",
            "OWNERS.json",
        ]
        for token in required_tokens:
            self.assertIn(token, en_after, f"EN after_string missing token: {token}")
            self.assertIn(token, ja_after, f"JA after_string missing token: {token}")

        # Verify all unconfirmed placeholders are declared and documented
        declared = {p["token"] for p in self.data["unconfirmed_placeholders"]}
        for tok in declared:
            self.assertIn(tok, en_after, f"EN missing declared placeholder {tok}")
            self.assertIn(tok, ja_after, f"JA missing declared placeholder {tok}")
            self.assertIn(tok, self.readme, f"README missing declared placeholder {tok}")

    def test_05_public_urls_http_200(self) -> None:
        urls = self.data["verified_public_urls"]
        self.assertGreaterEqual(len(urls), 12)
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
