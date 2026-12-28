import json
import re
import subprocess
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
LEDGER_JSON = PACK_DIR / "upstream-ready24-send-ready-ledger.json"
LEDGER_MD = PACK_DIR / "UPSTREAM-READY24-SEND-READY-LEDGER.md"
README_MD = PACK_DIR / "README.md"

PR1722_COMMIT = "28070c64ca8513de1f577f808271da1c3a73b641"
PR1722_JSONL_PATH = (
    "docs/upstream-ready24-english-final-live-verified-v2/"
    "upstream-ready24-english-final-v2.jsonl"
)

PLACEHOLDER_RE = re.compile(r"(\{\{.*?\}\}|TODO|TBD|FIXME|\[Insert)")
FORBIDDEN_CLAIMS_RE = [
    re.compile(r"winget\s*で\s*(入手|利用|インストール)\s*可能", re.IGNORECASE),
    re.compile(r"winget\s*から\s*インストール", re.IGNORECASE),
    re.compile(r"winget\s+install\b", re.IGNORECASE),
    re.compile(r"(available|live|installable)\s+(on|via|in)\s+winget", re.IGNORECASE),
    re.compile(r"winget\s*収録済み", re.IGNORECASE),
    re.compile(r"awesome-postgres\s*(収録済み|掲載済み|に収録)", re.IGNORECASE),
    re.compile(r"(listed|included|merged)\s+in\s+awesome-postgres", re.IGNORECASE),
    re.compile(r"中央ビルド"),
]
OUT_OF_SCOPE_LEAK_RE = re.compile(
    r"(private-prep|PRIVATE_MASTER_|CartoDB/odbc_fdw|EnterpriseDB/sslutils|"
    r"file_text_array_fdw|pgroonga/pgroonga|theory/pg-semver|"
    r"PERMISSION-20|PERMISSION-24|CONTRIBUTION-04)",
    re.IGNORECASE,
)


class TestUpstreamReady24SendReadyLedger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(LEDGER_JSON.read_text(encoding="utf-8"))
        cls.md_text = LEDGER_MD.read_text(encoding="utf-8")
        cls.readme_text = README_MD.read_text(encoding="utf-8")

        raw = subprocess.check_output(
            ["git", "show", f"{PR1722_COMMIT}:{PR1722_JSONL_PATH}"],
            cwd=str(PACK_DIR.parent.parent),
            text=True,
        )
        cls.pr1722_by_rowid = {
            row["rowId"]: row
            for row in (json.loads(line) for line in raw.splitlines() if line.strip())
        }

    def test_exact_24_entries_batches_and_scope_counts(self):
        counts = self.ledger["scope_counts"]
        self.assertEqual(counts["ready_in_scope"], 24)
        self.assertEqual(counts["defer_out_of_scope"], 1)
        self.assertEqual(counts["watch_out_of_scope"], 6)
        self.assertEqual(counts["hold_out_of_scope"], 48)
        self.assertEqual(
            counts["ready_in_scope"]
            + counts["defer_out_of_scope"]
            + counts["watch_out_of_scope"]
            + counts["hold_out_of_scope"],
            79,
        )

        entries = self.ledger["entries"]
        self.assertEqual(len(entries), 24)
        self.assertEqual([e["sendOrder"] for e in entries], list(range(1, 25)))

        batch1 = [e for e in entries if e["batch"] == "batch_1_pilot"]
        batch2 = [e for e in entries if e["batch"] == "batch_2_github_issues"]
        batch3 = [e for e in entries if e["batch"] == "batch_3_gitlab"]
        self.assertEqual(len(batch1), 3)
        self.assertEqual(len(batch2), 20)
        self.assertEqual(len(batch3), 1)
        self.assertEqual(
            [e["rowId"] for e in batch1],
            ["CONTRIBUTION-12", "CONTRIBUTION-22", "CONTRIBUTION-01"],
        )
        self.assertEqual([e["rowId"] for e in batch3], ["CONTRIBUTION-25"])

        for e in entries:
            self.assertFalse(e["approved"])
            self.assertFalse(e["sent"])

    def test_verbatim_english_copy_unchanged_from_pr1722(self):
        entries = self.ledger["entries"]
        self.assertEqual(
            {e["rowId"] for e in entries}, set(self.pr1722_by_rowid.keys())
        )
        for e in entries:
            src = self.pr1722_by_rowid[e["rowId"]]
            self.assertEqual(e["subjectEn"], src["subjectEn"], f"Subject altered for {e['rowId']}")
            self.assertEqual(e["bodyEn"], src["bodyEn"], f"Body altered for {e['rowId']}")
            self.assertEqual(e["destinationUrl"], src["destinationUrl"])
            self.assertEqual(e["upstreamRepoUrl"], src["upstreamRepoUrl"])
            self.assertEqual(e["channelType"], src["channelType"])
            self.assertIn(e["subjectEn"], self.md_text)
            self.assertIn(e["bodyEn"], self.md_text)

    def test_execution_policy_spacing_monitoring_and_stop_conditions(self):
        for token in (
            "Batch 1",
            "Batch 2",
            "Batch 3",
            "3〜5 分以上",
            "24 時間",
            "72 時間",
            "403",
            "429",
            "即停止",
            "0/79 件",
        ):
            self.assertIn(token, self.md_text)

    def test_zero_forbidden_claims_placeholders_and_out_of_scope_leaks(self):
        for path in (LEDGER_JSON, LEDGER_MD, README_MD):
            content = path.read_text(encoding="utf-8")
            for pat in FORBIDDEN_CLAIMS_RE:
                self.assertIsNone(
                    pat.search(content),
                    f"Forbidden claim {pat.pattern!r} found in {path.name}",
                )
            self.assertIsNone(
                PLACEHOLDER_RE.search(content), f"Placeholder found in {path.name}"
            )
            self.assertIsNone(
                OUT_OF_SCOPE_LEAK_RE.search(content),
                f"Out-of-scope / private leak found in {path.name}",
            )


if __name__ == "__main__":
    unittest.main()
