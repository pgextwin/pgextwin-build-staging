import base64
import json
import pathlib
import subprocess
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "cli-install-neon-correction-direct-apply.json"
README_PATH = PACK_DIR / "README.md"
USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"

PR_1686_REF = "aae17f5327a537f9703f33f1ff92fa938d6623be"
PR_1691_REF = "cfd7e1476f09203754577fd30f9cbdfdd10c765c"
PR_1703_REF = "180ba74fa36bf1690570f3c3b0988ea9526d880b"
PR_1705_REF = "cb2762791cf090d4f42be39f23f7f913475b6c1f"


def gh_fetch_file(repo: str, path: str, ref: str | None = None) -> str:
    endpoint = f"repos/{repo}/contents/{path}"
    if ref:
        endpoint += f"?ref={ref}"
    raw = subprocess.check_output(["gh", "api", endpoint, "--jq", ".content"], text=True).strip()
    return base64.b64decode(raw).decode("utf-8")


class TestCliInstallNeonCorrection(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.hunks = cls.data["hunks"]

        cls.p1686 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/site_readme_defect_direct_apply_pack/readme-10-hunks-direct-apply.json",
                ref=PR_1686_REF,
            )
        )["hunks"]
        cls.p1691 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/cli_download_origin_mismatch_fix_pack/cli-download-origin-mismatch-4-hunks-direct-apply.json",
                ref=PR_1691_REF,
            )
        )["hunks"]
        cls.p1703 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/cli-install-public-docs-direct-apply-v1/cli-install-public-docs-direct-apply.json",
                ref=PR_1703_REF,
            )
        )["hunks"]
        cls.p1705 = json.loads(
            gh_fetch_file(
                "pgextwin/pgextwin-build-staging",
                "docs/cli-install-flow-docs-option-c-v1/cli-install-flow-docs-option-c-direct-apply.json",
                ref=PR_1705_REF,
            )
        )["hunks"]

        # Build simulated post-#1703 + post-#1705 live catalog files
        cls.post_docs: dict[tuple[str, str], str] = {}
        for h in cls.hunks:
            key = (h["target_repo"], h["file_path"])
            if key not in cls.post_docs:
                text = gh_fetch_file(h["target_repo"], h["file_path"])
                for prior in cls.p1703 + cls.p1705:
                    if (prior["target_repo"], prior["file_path"]) == key:
                        assert text.count(prior["before_string"]) == 1, f"Prior hunk {prior['id']} failed on {key}"
                        text = text.replace(prior["before_string"], prior["after_string"], 1)
                cls.post_docs[key] = text

    def test_01_en_ja_parity_and_neon_flags(self) -> None:
        self.assertEqual(len(self.hunks), 18)
        self.assertFalse(self.data["install_completion_claim"])
        self.assertFalse(self.data["legacy_pin_required"])
        self.assertTrue(self.data["cli_rebuild_and_rerelease_required"])
        self.assertEqual(self.data["neon_ground_truth"]["build_repo_id"], "1512723678")
        self.assertFalse(self.data["neon_ground_truth"]["legacy_build_repo_id_1405931353_used"])

        pairs: dict[str, set[str]] = {}
        for h in self.hunks:
            pairs.setdefault(h["pair_id"], set()).add(h["lang"])
            self.assertNotEqual(h["before_string"], h["after_string"])
        self.assertEqual(len(pairs), 9)
        for pid, langs in pairs.items():
            self.assertEqual(langs, {"en", "ja"}, f"Pair {pid} missing EN/JA symmetry")

    def test_02_exact_one_to_one_match_and_clean_post_state(self) -> None:
        working = dict(self.post_docs)
        for h in self.hunks:
            key = (h["target_repo"], h["file_path"])
            count = working[key].count(h["before_string"])
            self.assertEqual(count, 1, f"Correction hunk {h['id']} expected 1 match on {key}, got {count}")
            working[key] = working[key].replace(h["before_string"], h["after_string"], 1)

        # Ensure zero superseded Option-C contradictions remain in any corrected doc
        forbidden_after = [
            "cli-v1.0.1",
            "1.0.1",
            "1405931353",
            "central-extension-attested.yml",
            "fetch proofs automatically",
            "automatically fetches signed",
            "自動取得",
            "296 central slots",
            "296 枠",
            "[--proof-dir DIR]",
        ]
        for key, text in working.items():
            for bad in forbidden_after:
                self.assertNotIn(bad, text, f"Superseded token {bad!r} still present in corrected {key}")

    def test_03_zero_duplicate_before_string_with_existing_prs(self) -> None:
        existing_pairs = {
            (h["target_repo"], h["file_path"], h["before_string"])
            for h in (self.p1686 + self.p1691 + self.p1703 + self.p1705)
        }
        for h in self.hunks:
            self.assertNotIn(
                (h["target_repo"], h["file_path"], h["before_string"]),
                existing_pairs,
                f"Hunk {h['id']} duplicates an existing PR before_string",
            )

    def test_04_required_neon_tokens_and_documentation(self) -> None:
        en_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "en")
        ja_after = "\n".join(h["after_string"] for h in self.hunks if h["lang"] == "ja")

        for tok in [
            "1512723678",
            "refs/tags/<releaseTag>",
            "hypopg/v1.4.6-windows.2",
            "catalog@main",
            "CREATE EXTENSION hypopg;",
            "OWNERS.json",
            "--proof-dir DIR",
        ]:
            self.assertIn(tok, en_after, f"EN after_string missing {tok}")
            self.assertIn(tok, ja_after, f"JA after_string missing {tok}")

        for t in self.data["unconfirmed_tokens"]:
            tok = t["token"]
            self.assertIn(tok, en_after, f"EN after_string missing token {tok}")
            self.assertIn(tok, ja_after, f"JA after_string missing token {tok}")
            self.assertIn(tok, self.readme, f"README missing token {tok}")

    def test_05_public_urls_http_200(self) -> None:
        urls = self.data["verified_public_urls"]
        self.assertEqual(len(urls), 14)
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
