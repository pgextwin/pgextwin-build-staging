import hashlib
import json
import re
import subprocess
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_JSON = PACK_DIR / "remaining20-pre-send-final-check.json"
DOC_MD = PACK_DIR / "REMAINING20-PRE-SEND-FINAL-CHECK.md"

PR1722_COMMIT = "28070c64ca8513de1f577f808271da1c3a73b641"
PR1737_COMMIT = "ba05e3c90e410ef05935ca3cafdda6b1a772cced"
EXCLUDED_ROW_IDS = {"CONTRIBUTION-12", "CONTRIBUTION-22", "CONTRIBUTION-01", "CONTRIBUTION-14"}

PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_LEAK_RE = re.compile(
    r"(private-prep|PRIVATE_MASTER_|CartoDB/odbc_fdw|EnterpriseDB/sslutils|"
    r"file_text_array_fdw|pgroonga/pgroonga|theory/pg-semver|"
    r"PERMISSION-20|PERMISSION-24|CONTRIBUTION-04)",
    re.IGNORECASE,
)


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


class TestRemaining20PreSendFinalCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        cls.md = DOC_MD.read_text(encoding="utf-8")

        raw_1722 = subprocess.check_output(
            ["git", "show", f"{PR1722_COMMIT}:docs/upstream-ready24-english-final-live-verified-v2/upstream-ready24-english-final-v2.jsonl"],
            cwd=str(PACK_DIR.parent.parent),
            text=True,
        )
        cls.map_1722 = {
            r["rowId"]: r for r in (json.loads(line) for line in raw_1722.splitlines() if line.strip())
        }
        raw_1737 = subprocess.check_output(
            ["git", "show", f"{PR1737_COMMIT}:docs/upstream-ready24-pilot-plan-v2/upstream-ready24-pilot-plan-ledger.json"],
            cwd=str(PACK_DIR.parent.parent),
            text=True,
        )
        cls.map_1737 = {r["rowId"]: r for r in json.loads(raw_1737)["entries"]}

    def test_exact_20_items_exclude_pilot3_and_pg_stat_monitor(self):
        sc = self.data["scope_counts"]
        self.assertEqual(sc["remaining_target_count"], 20)
        self.assertEqual(sc["remaining_github_issues"], 19)
        self.assertEqual(sc["remaining_gitlab_work_items"], 1)
        self.assertEqual(sc["pilot_sent_excluded"] + sc["pg_stat_monitor_forum_separate"] + sc["remaining_target_count"], 24)

        items = self.data["items"]
        self.assertEqual(len(items), 20)
        self.assertEqual([it["day2Order"] for it in items], list(range(1, 21)))
        self.assertEqual({it["rowId"] for it in items} & EXCLUDED_ROW_IDS, set())

        gh = [it for it in items if it["phase"] == "day2_github_issues"]
        gl = [it for it in items if it["phase"] == "day2_gitlab"]
        self.assertEqual(len(gh), 19)
        self.assertEqual(len(gl), 1)

    def test_verbatim_match_pr1722_and_pr1737_byte_for_byte(self):
        for it in self.data["items"]:
            rid = it["rowId"]
            r1 = self.map_1722[rid]
            r2 = self.map_1737[rid]
            self.assertEqual(it["subjectEn"], r1["subjectEn"])
            self.assertEqual(it["subjectEn"], r2["subjectEn"])
            self.assertEqual(it["bodyEn"], r1["bodyEn"])
            self.assertEqual(it["bodyEn"], r2["bodyEn"])
            self.assertEqual(it["destinationUrl"], r1["destinationUrl"])
            self.assertEqual(it["channelType"], r1["channelType"])
            self.assertEqual(it["subjectSha256"], sha256_str(r1["subjectEn"]))
            self.assertEqual(it["bodySha256"], sha256_str(r1["bodyEn"]))
            self.assertIn(it["subjectEn"], self.md)
            self.assertIn(it["bodyEn"], self.md)
            self.assertFalse(it["sent"])

    def test_required_checks_and_zero_leaks_placeholders(self):
        self.assertFalse(self.data["english_copy_modified"])
        self.assertFalse(self.data["sent"])
        for token in (
            "2026-12-29",
            "パイロット反応確認と停止条件",
            "重複送信防止チェック",
            "投稿 URL",
            "投稿時刻（JST）",
            "hold 48",
            "403",
            "429",
        ):
            self.assertIn(token, self.md)

        for path, content in ((DATA_JSON, DATA_JSON.read_text(encoding="utf-8")), (DOC_MD, self.md)):
            self.assertIsNone(PLACEHOLDER_RE.search(content), f"Placeholder in {path.name}")
            self.assertIsNone(FORBIDDEN_LEAK_RE.search(content), f"Leak in {path.name}")


if __name__ == "__main__":
    unittest.main()
