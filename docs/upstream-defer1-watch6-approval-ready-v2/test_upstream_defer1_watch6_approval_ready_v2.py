import base64
import json
import pathlib
import re
import subprocess
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSONL_PATH = PACK_DIR / "upstream-defer1-watch6-approval-ready-v2.jsonl"
DOC_PATH = PACK_DIR / "UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md"
README_PATH = PACK_DIR / "README.md"

USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def fetch_live_feed() -> dict:
    raw = subprocess.check_output(
        [
            "curl",
            "-fsSL",
            "-A",
            USER_AGENT,
            "https://pgextwin.github.io/catalog/feed/v1/current.json",
        ]
    )
    outer = json.loads(raw.decode("utf-8"))
    return json.loads(base64.b64decode(outer["feedBytesBase64"]).decode("utf-8"))


class TestUpstreamDefer1Watch6ApprovalReadyV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = [
            json.loads(line)
            for line in JSONL_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.doc_md = DOC_PATH.read_text(encoding="utf-8")
        cls.readme_md = README_PATH.read_text(encoding="utf-8")
        cls.live_feed = fetch_live_feed()

    def test_01_exact_7_items_breakdown_and_default_unsent(self) -> None:
        self.assertEqual(len(self.rows), 7)
        cats = {}
        for r in self.rows:
            cats[r["category"]] = cats.get(r["category"], 0) + 1
            self.assertIs(r["doNotSendByDefault"], True)
            self.assertIs(r["polished"], True)
            self.assertIs(r["approved"], False)
            self.assertIs(r["sent"], False)
            self.assertTrue(r["ownerApprovalGuidanceJa"])
        self.assertEqual(cats, {"defer": 1, "watch_public_pool": 4, "watch_non_public": 2})

    def test_02_live_feed_and_not_included_match(self) -> None:
        # 1. defer odbc_fdw matches live feed 0.5.2.3 PG 15-19
        defer_row = [r for r in self.rows if r["category"] == "defer"][0]
        hits = [it for it in self.live_feed["items"] if it["name"] == "odbc_fdw"]
        self.assertEqual(sorted({it["pgMajor"] for it in hits}), [15, 16, 17, 18, 19])
        self.assertEqual(sorted({it["version"] for it in hits}), [defer_row["publishedVersionLiveFeed"]])
        self.assertIn("https://github.com/pgextwin/build", defer_row["bodyEn"])
        self.assertIn("https://github.com/pgextwin/catalog", defer_row["bodyEn"])
        self.assertIn(f"`{defer_row['publishedVersionLiveFeed']}`", defer_row["bodyEn"])

        # 2. watch public 4 are NOT in live feed and ARE in live not-included.json
        req = urllib.request.Request(
            "https://raw.githubusercontent.com/pgextwin/catalog/main/site/data/not-included.json",
            headers={"User-Agent": USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            not_inc_text = resp.read().decode("utf-8")

        for r in [x for x in self.rows if x["category"] == "watch_public_pool"]:
            sql = r["sqlExtensionName"]
            self.assertEqual([it for it in self.live_feed["items"] if it["name"] == sql], [])
            self.assertIn(sql, not_inc_text)

    def test_03_placeholders_and_overpromising_guard(self) -> None:
        for r in self.rows:
            used = set(TOKEN_RE.findall(r["destinationUrl"] + "\n" + r["subjectEn"] + "\n" + r["bodyEn"]))
            self.assertEqual(used, set(r["requiredPlaceholders"]), f"Placeholder mismatch in {r['canonicalId']}")
            self.assertNotIn("immediately", r["bodyEn"].lower())
            self.assertIn(r["subjectEn"], self.doc_md)

    def test_04_no_private_leak_and_hold48_count_only(self) -> None:
        combined = (
            JSONL_PATH.read_text(encoding="utf-8") + "\n" + self.doc_md + "\n" + self.readme_md
        ).lower()
        for forbidden in ["private-prep", "hold48", "hold_48", "clean-candidate", "pgextwin-build-staging"]:
            self.assertNotIn(forbidden, combined, f"Forbidden internal/private marker leaked: {forbidden}")
        self.assertIn("保留 48件", self.readme_md)


if __name__ == "__main__":
    unittest.main()
