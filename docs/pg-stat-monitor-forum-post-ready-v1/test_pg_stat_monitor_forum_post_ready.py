import hashlib
import json
import re
import subprocess
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_JSON = PACK_DIR / "pg-stat-monitor-forum-post-ready.json"
DOC_MD = PACK_DIR / "PG-STAT-MONITOR-FORUM-POST-READY.md"

PR1722_COMMIT = "28070c64ca8513de1f577f808271da1c3a73b641"
FORBIDDEN_LEAK_RE = re.compile(
    r"(private-prep|PRIVATE_MASTER_|CartoDB/odbc_fdw|EnterpriseDB/sslutils|"
    r"file_text_array_fdw|pgroonga/pgroonga|theory/pg-semver|"
    r"PERMISSION-20|PERMISSION-24|CONTRIBUTION-04)",
    re.IGNORECASE,
)


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


class TestPgStatMonitorForumPostReady(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        cls.md = DOC_MD.read_text(encoding="utf-8")

        raw_1722 = subprocess.check_output(
            ["git", "show", f"{PR1722_COMMIT}:docs/upstream-ready24-english-final-live-verified-v2/upstream-ready24-english-final-v2.jsonl"],
            cwd=str(PACK_DIR.parent.parent),
            text=True,
        )
        by_id = {
            r["rowId"]: r for r in (json.loads(line) for line in raw_1722.splitlines() if line.strip())
        }
        cls.src = by_id["CONTRIBUTION-14"]

    def test_verbatim_title_and_body_match_pr1722(self):
        self.assertEqual(self.data["row_id"], "CONTRIBUTION-14")
        self.assertEqual(self.data["title_verbatim"], self.src["subjectEn"])
        self.assertEqual(self.data["body_verbatim"], self.src["bodyEn"])
        self.assertEqual(self.data["title_sha256"], sha256_str(self.src["subjectEn"]))
        self.assertEqual(self.data["body_sha256"], sha256_str(self.src["bodyEn"]))
        self.assertIn(self.src["subjectEn"], self.md)
        self.assertIn(self.src["bodyEn"], self.md)
        self.assertFalse(self.data["english_copy_modified"])
        self.assertFalse(self.data["posted"])

    def test_destination_login_recording_and_duplicate_checks(self):
        dest = self.data["owner_confirmed_destination"]
        self.assertEqual(dest["category_id"], 69)
        self.assertEqual(dest["url"], "https://forums.percona.com/c/postgresql/pg-stat-monitor/69")
        self.assertTrue(dest["login_required"])
        self.assertGreaterEqual(len(self.data["duplicate_prevention_checks"]), 3)
        for token in (
            "ログインが必要",
            "重複投稿防止の確認項目",
            "投稿 URL",
            "投稿日時（JST・秒まで）",
            "返信監視方法",
            "hold 48",
        ):
            self.assertIn(token, self.md)

    def test_zero_out_of_scope_leaks(self):
        for path, content in ((DATA_JSON, DATA_JSON.read_text(encoding="utf-8")), (DOC_MD, self.md)):
            self.assertIsNone(FORBIDDEN_LEAK_RE.search(content), f"Leak in {path.name}")


if __name__ == "__main__":
    unittest.main()
