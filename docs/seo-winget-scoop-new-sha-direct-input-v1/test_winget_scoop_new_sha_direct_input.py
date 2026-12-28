import hashlib
import json
import pathlib
import re
import time
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSON_PATH = PACK_DIR / "winget-scoop-new-sha-sync.json"
README_PATH = PACK_DIR / "README.md"
WINGET_MD = PACK_DIR / "winget-new-sha-direct-input.md"
SCOOP_MD = PACK_DIR / "scoop-new-sha-direct-input.md"

USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
OLD_SHA_LOWER = "c83dbc86efda9b4ec965127f636fbdaff1ee578eec33d05376ac1736d17f8233"


def fetch_bytes(url: str) -> bytes:
    last_err = None
    for attempt in range(3):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except Exception as exc:  # pragma: no cover - transient retry
            last_err = exc
            time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


class TestWingetScoopNewShaDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.winget_md = WINGET_MD.read_text(encoding="utf-8")
        cls.scoop_md = SCOOP_MD.read_text(encoding="utf-8")

    def test_01_live_cli_v1_0_0_release_and_sha256sums_match(self) -> None:
        facts = self.data["live_release_facts"]
        release = json.loads(
            fetch_bytes("https://api.github.com/repos/pgextwin/catalog/releases/tags/cli-v1.0.0").decode("utf-8")
        )
        assets = {a["name"]: a for a in release["assets"]}
        exe = assets["pgextwin.exe"]
        sums = assets["SHA256SUMS.txt"]

        self.assertEqual(exe["size"], 10091520)
        self.assertEqual(exe["size"], facts["exe_size_bytes"])
        self.assertEqual(exe["digest"], f"sha256:{facts['exe_sha256_lower']}")
        self.assertEqual(facts["exe_sha256_upper"], facts["exe_sha256_lower"].upper())

        sums_bytes = fetch_bytes(facts["sha256sums_url"])
        self.assertEqual(len(sums_bytes), facts["sha256sums_size_bytes"])
        self.assertEqual(hashlib.sha256(sums_bytes).hexdigest(), facts["sha256sums_sha256_lower"])
        self.assertEqual(sums["digest"], f"sha256:{facts['sha256sums_sha256_lower']}")

        # Verify Scoop autoupdate regex extracts the exact new SHA-256 from live SHA256SUMS.txt
        scoop_ch = [c for c in self.data["channels"] if c["channel"] == "Scoop"][0]
        pat = scoop_ch["autoupdate_hash_regex"].replace("$sha256", r"(?P<sha>[0-9a-f]{64})")
        matches = re.findall(pat, sums_bytes.decode("utf-8"))
        self.assertEqual(matches, [facts["exe_sha256_lower"]])

    def test_02_winget_and_scoop_docs_resolved_and_consistent(self) -> None:
        facts = self.data["live_release_facts"]
        self.assertEqual(len(self.data["channels"]), 2)
        self.assertEqual(self.data["winget_scoop_new_sha_alignment_count"], "2/2")
        self.assertEqual(self.data["seo_external_executed_count"], "0/6")
        self.assertIs(self.data["external_submission_executed"], False)
        self.assertEqual(self.data["new_denominators_or_gates_added"], 0)
        self.assertEqual(self.data["unresolved_tokens_count"], 0)

        # WinGet doc checks
        self.assertIn(f"InstallerSha256: {facts['exe_sha256_upper']}", self.winget_md)
        self.assertIn("10,091,520", self.winget_md)
        self.assertNotIn(OLD_SHA_LOWER, self.winget_md.lower())
        # No unresolved tokens in finalized WinGet / Scoop manifests or PR bodies
        # (Allow descriptive mention of #1663's old tokens only in the diff summary section if any)
        self.assertEqual(TOKEN_RE.findall(self.winget_md.split("## 1. 確定版", 1)[1]), [])
        self.assertEqual(TOKEN_RE.findall(self.scoop_md.split("## 1. 確定版", 1)[1]), [])

        # Scoop doc checks: parse the embedded JSON manifest block
        m = re.search(r"```json\n(.*?)\n```", self.scoop_md, re.S)
        self.assertIsNotNone(m, "Scoop JSON manifest block missing")
        scoop_manifest = json.loads(m.group(1))
        self.assertEqual(scoop_manifest["version"], "1.0.0")
        self.assertEqual(scoop_manifest["architecture"]["64bit"]["hash"], facts["exe_sha256_lower"])
        self.assertEqual(scoop_manifest["architecture"]["64bit"]["url"], facts["exe_url"])
        self.assertEqual(scoop_manifest["description"], facts["description"])
        self.assertLessEqual(len(facts["description"]), 256)
        self.assertNotIn(OLD_SHA_LOWER, self.scoop_md.lower())

    def test_03_non_duplication_and_no_private_prep_leak(self) -> None:
        prs = [p["pr"] for p in self.data["non_duplication_against_existing_prs"]]
        self.assertIn(1663, prs)
        self.assertIn(1685, prs)
        dirs = {p["dir"] for p in self.data["non_duplication_against_existing_prs"]}
        self.assertNotIn("docs/seo-winget-scoop-new-sha-direct-input-v1", dirs)

        combined = "\n".join([self.readme, self.winget_md, self.scoop_md, JSON_PATH.read_text(encoding="utf-8")]).lower()
        for forbidden in ["private-prep", "hold48", "hold_48"]:
            self.assertNotIn(forbidden, combined, f"Forbidden private marker found: {forbidden}")


if __name__ == "__main__":
    unittest.main()
