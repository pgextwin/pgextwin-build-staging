import base64
import json
import pathlib
import re
import subprocess
import unittest
import urllib.request

PACK_DIR = pathlib.Path(__file__).resolve().parent
JSONL_PATH = PACK_DIR / "upstream-ready24-english-final-v2.jsonl"
COPY_MD_PATH = PACK_DIR / "UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md"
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


class TestUpstreamReady24EnglishFinalV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = [
            json.loads(line)
            for line in JSONL_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.copy_md = COPY_MD_PATH.read_text(encoding="utf-8")
        cls.readme_md = README_PATH.read_text(encoding="utf-8")
        cls.live_feed = fetch_live_feed()

    def test_01_exact_24_ready_items_and_unsent_status(self) -> None:
        self.assertEqual(len(self.rows), 24)
        expected_ids = [f"CONTRIBUTION-{i:02d}" for i in range(1, 26) if i != 4]
        self.assertEqual([r["rowId"] for r in self.rows], expected_ids)

        channels = {}
        for r in self.rows:
            self.assertIs(r["polished"], True)
            self.assertIs(r["approved"], False)
            self.assertIs(r["sent"], False)
            channels[r["channelType"]] = channels.get(r["channelType"], 0) + 1
        self.assertEqual(
            channels,
            {
                "GitHub Issues": 21,
                "GitHub Discussions": 2,
                "GitLab Work Items (Public Issue Tracker)": 1,
            },
        )

    def test_02_live_feed_pg_ranges_and_versions_match_24_of_24(self) -> None:
        ext_info = {}
        for it in self.live_feed["items"]:
            name = it["name"]
            rec = ext_info.setdefault(name, {"pgs": set(), "vers": set()})
            if it.get("pgMajor") is not None:
                rec["pgs"].add(int(it["pgMajor"]))
            if it.get("version"):
                rec["vers"].add(str(it["version"]))

        pg15_18 = []
        for r in self.rows:
            sql = r["sqlExtensionName"]
            self.assertIn(sql, ext_info, f"{sql} missing from live feed")
            live_pgs = sorted(ext_info[sql]["pgs"])
            live_vers = sorted(ext_info[sql]["vers"])
            self.assertEqual(r["pgMajorsVerified"], live_pgs, f"PG mismatch for {sql}")
            self.assertEqual(live_vers, [r["publishedVersionLiveFeed"]], f"Version mismatch for {sql}")
            self.assertIn(f"`{r['publishedVersionLiveFeed']}`", r["bodyEn"])
            self.assertIn(r["pgRangeLabel"], r["bodyEn"])
            self.assertIn(r["pgRangeLabel"], r["subjectEn"])
            if live_pgs == [15, 16, 17, 18]:
                pg15_18.append(sql)

        self.assertEqual(sorted(pg15_18), ["pg_failover_slots", "pg_store_plans", "pg_variables"])

    def test_03_public_links_http_200_and_copy_quality_rules(self) -> None:
        for url in [
            "https://pgextwin.github.io/catalog/",
            "https://github.com/pgextwin/catalog",
            "https://github.com/pgextwin/build",
        ]:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=20) as resp:
                self.assertEqual(resp.status, 200, f"Non-200 for {url}")

        for r in self.rows:
            subj = r["subjectEn"]
            body = r["bodyEn"]
            self.assertNotIn(") (", subj, f"Double parentheses in subject: {r['rowId']}")
            if r["channelType"] == "GitHub Discussions":
                self.assertFalse(subj.startswith("[Info]"), f"Discussion should not start with [Info]: {r['rowId']}")
            else:
                self.assertTrue(subj.startswith("[Info] "), f"Issue/WorkItem should start with [Info]: {r['rowId']}")

            self.assertIn("https://pgextwin.github.io/catalog/", body)
            self.assertIn("https://github.com/pgextwin/catalog", body)
            self.assertIn("https://github.com/pgextwin/build", body)
            self.assertIn(r["upstreamRepoUrl"], body)
            self.assertIn("promptly", body)
            self.assertIn("no action or Windows support is requested", body)
            self.assertNotIn("immediately", body.lower())
            self.assertEqual(TOKEN_RE.findall(subj + "\n" + body), [])
            self.assertNotIn("TBD", body)
            self.assertNotIn("TODO", body)
            self.assertIn(subj, self.copy_md)

    def test_04_no_private_or_hold48_leak(self) -> None:
        combined_all = (
            JSONL_PATH.read_text(encoding="utf-8") + "\n" + self.copy_md + "\n" + self.readme_md
        ).lower()
        for forbidden in ["private-prep", "hold48", "hold_48", "clean-candidate", "pgextwin-build-staging"]:
            self.assertNotIn(forbidden, combined_all, f"Forbidden internal/private term leaked: {forbidden}")


if __name__ == "__main__":
    unittest.main()
