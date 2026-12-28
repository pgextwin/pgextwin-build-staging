import json
import pathlib
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
PACK_JSON = PACK_DIR / "cli-install-entry-docs-direct-apply.json"
PACK_README = PACK_DIR / "README.md"
USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8")


def check_http_200(url: str) -> int:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 405):
            req_get = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req_get, timeout=25) as resp:
                return resp.status
        raise


def extract_target_files_from_prior_pack(pack_data: dict) -> set[tuple[str, str]]:
    """Extract normalized (target_repo, target_path) pairs from any prior pack schema."""
    found: set[tuple[str, str]] = set()
    for key in ("hunks", "fixes", "items", "entries", "patches"):
        items = pack_data.get(key)
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            repo = item.get("target_repo") or item.get("repo") or item.get("repository") or ""
            path = (
                item.get("target_path")
                or item.get("path")
                or item.get("file_path")
                or item.get("file")
                or ""
            )
            if repo and path:
                found.add((repo.strip(), path.strip()))
    return found


class TestCliInstallEntryDocsDirectApply(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = json.loads(PACK_JSON.read_text(encoding="utf-8"))
        cls.readme_text = PACK_README.read_text(encoding="utf-8")
        cls.raw_cache: dict[tuple[str, str], str] = {}
        for h in cls.pack["hunks"]:
            key = (h["target_repo"], h["target_path"])
            if key not in cls.raw_cache:
                url = f"https://raw.githubusercontent.com/{h['target_repo']}/{h['target_branch']}/{h['target_path']}"
                cls.raw_cache[key] = fetch_text(url)

    def test_01_en_ja_symmetry_and_uncompleted_premise(self) -> None:
        self.assertIs(self.pack["install_completion_claim"], False)
        hunks = self.pack["hunks"]
        self.assertEqual(len(hunks), 6)
        pairs: dict[str, set[str]] = {}
        for h in hunks:
            pairs.setdefault(h["pair_id"], set()).add(h["lang"])
            self.assertNotEqual(h["before_string"], h["after_string"])
        self.assertEqual(len(pairs), 3)
        for pair_id, langs in pairs.items():
            self.assertEqual(langs, {"en", "ja"}, f"Asymmetric pair: {pair_id}")

    def test_02_exact_live_main_before_string_match(self) -> None:
        for h in self.pack["hunks"]:
            live_text = self.raw_cache[(h["target_repo"], h["target_path"])]
            count = live_text.count(h["before_string"])
            self.assertEqual(
                count,
                1,
                f"{h['hunk_id']} must match live main exactly once (got {count}) in "
                f"{h['target_repo']}:{h['target_path']}",
            )

    def test_03_zero_file_overlap_against_all_eight_prior_prs(self) -> None:
        prior_prs = self.pack["prior_prs_checked_for_zero_overlap"]
        self.assertEqual(
            [p["pr"] for p in prior_prs],
            [1686, 1691, 1703, 1705, 1707, 1708, 1710, 1711],
        )
        our_targets = {(h["target_repo"], h["target_path"]) for h in self.pack["hunks"]}
        self.assertEqual(len(our_targets), 4)

        for entry in prior_prs:
            url = (
                "https://raw.githubusercontent.com/pgextwin/pgextwin-build-staging/"
                f"{entry['head_sha']}/{entry['pack_path']}"
            )
            prior_json = json.loads(fetch_text(url))
            prior_targets = extract_target_files_from_prior_pack(prior_json)
            self.assertGreater(
                len(prior_targets),
                0,
                f"Failed to parse targets from prior PR #{entry['pr']}",
            )
            overlap = our_targets & prior_targets
            self.assertEqual(
                overlap,
                set(),
                f"Overlap detected with PR #{entry['pr']}: {overlap}",
            )

    def test_04_neon_decision_and_token_discipline(self) -> None:
        all_after = "\n".join(h["after_string"] for h in self.pack["hunks"])
        # No legacy pin, no hardcoded cli-v1.0.1, no auto-fetch proof claim, no postgis --origin central
        for forbidden in (
            "1405931353",
            "cli-v1.0.1",
            "auto-fetch",
            "postgis --origin central",
            "c83dbc86efda9b4ec965127f636fbdaff1ee578eec33d05376ac1736d17f8233",
            "dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda",
        ):
            self.assertNotIn(forbidden, all_after, f"Forbidden string in after_string: {forbidden}")

        # Required Neon alignment invariants
        for required in ("1512723678", "refs/tags/<releaseTag>", "--proof-dir DIR", "OWNERS.json"):
            self.assertIn(required, all_after)

        # Every declared token must appear in both EN & JA after_strings and README
        en_after = "\n".join(h["after_string"] for h in self.pack["hunks"] if h["lang"] == "en")
        ja_after = "\n".join(h["after_string"] for h in self.pack["hunks"] if h["lang"] == "ja")
        tokens = [t["token"] for t in self.pack["unresolved_tokens"]]
        self.assertEqual(len(tokens), 7)
        for tok in tokens:
            self.assertIn(tok, en_after, f"Missing token in EN hunks: {tok}")
            self.assertIn(tok, ja_after, f"Missing token in JA hunks: {tok}")
            self.assertIn(tok, self.readme_text, f"Missing token in README: {tok}")

    def test_05_public_entry_urls_http_200(self) -> None:
        urls = [
            "https://pgextwin.github.io/catalog",
            "https://github.com/pgextwin/catalog/blob/main/site/en/docs/install.md",
            "https://github.com/pgextwin/catalog/blob/main/site/ja/docs/install.md",
            "https://github.com/pgextwin/catalog/blob/main/site/en/docs/verify.md",
            "https://github.com/pgextwin/catalog/blob/main/site/ja/docs/verify.md",
            "https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md",
            "https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md",
        ]
        for url in urls:
            self.assertEqual(check_http_200(url), 200, f"URL did not return 200: {url}")

    def test_06_no_private_leak_and_zero_of_one_preserved(self) -> None:
        combined = (PACK_JSON.read_text(encoding="utf-8") + "\n" + self.readme_text).lower()
        for forbidden in ("private-prep", "hold48", "hold-live-01"):
            self.assertNotIn(forbidden, combined)
        self.assertIn("0/1", self.readme_text)
        self.assertIn("5/6", self.readme_text)


if __name__ == "__main__":
    unittest.main()
