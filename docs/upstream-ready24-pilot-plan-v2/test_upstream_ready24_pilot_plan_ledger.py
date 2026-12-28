import json
import re
import subprocess
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
LEDGER_JSON = PACK_DIR / "upstream-ready24-pilot-plan-ledger.json"
LEDGER_MD = PACK_DIR / "UPSTREAM-READY24-PILOT-PLAN-LEDGER.md"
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


class TestUpstreamReady24PilotPlanLedger(unittest.TestCase):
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

    def test_counts_3_pilot_20_next_day_1_hold_and_79_total(self):
        c = self.ledger["scope_counts"]
        self.assertEqual(c["day1_pilot"], 3)
        self.assertEqual(c["day2_remaining_active"], 20)
        self.assertEqual(c["hold_destination_pending"], 1)
        self.assertEqual(c["ready_total"], 24)
        self.assertEqual(c["day1_pilot"] + c["day2_remaining_active"] + c["hold_destination_pending"], 24)
        self.assertEqual(
            c["ready_total"] + c["defer_out_of_scope"] + c["watch_out_of_scope"] + c["hold48_out_of_scope"],
            79,
        )

        entries = self.ledger["entries"]
        held = self.ledger["held_entries"]
        self.assertEqual(len(entries), 23)
        self.assertEqual(len(held), 1)
        self.assertEqual([e["sendOrder"] for e in entries], list(range(1, 24)))

        pilot = [e for e in entries if e["phase"] == "day1_pilot"]
        day2_gh = [e for e in entries if e["phase"] == "day2_github_issues"]
        day2_gl = [e for e in entries if e["phase"] == "day2_gitlab"]
        self.assertEqual(len(pilot), 3)
        self.assertEqual(len(day2_gh), 19)
        self.assertEqual(len(day2_gl), 1)
        for p in pilot:
            self.assertTrue(p.get("pilotSelectionReason"))

        self.assertEqual(held[0]["rowId"], "CONTRIBUTION-14")
        self.assertEqual(held[0]["sqlExtensionName"], "pg_stat_monitor")
        self.assertEqual(held[0]["status"], "hold_destination_pending")
        self.assertIsNone(held[0]["sendOrder"])

        for row in entries + held:
            self.assertFalse(row["approved"])
            self.assertFalse(row["sent"])

    def test_verbatim_english_copy_unchanged_from_pr1722(self):
        all_rows = self.ledger["entries"] + self.ledger["held_entries"]
        self.assertEqual(
            {e["rowId"] for e in all_rows}, set(self.pr1722_by_rowid.keys())
        )
        for e in all_rows:
            src = self.pr1722_by_rowid[e["rowId"]]
            self.assertEqual(e["subjectEn"], src["subjectEn"], f"Subject altered for {e['rowId']}")
            self.assertEqual(e["bodyEn"], src["bodyEn"], f"Body altered for {e['rowId']}")
            self.assertEqual(e["destinationUrl"], src["destinationUrl"])
            self.assertEqual(e["channelType"], src["channelType"])
            self.assertIn(e["subjectEn"], self.md_text)
            self.assertIn(e["bodyEn"], self.md_text)

    def test_observation_items_stop_conditions_and_hold_explicit(self):
        for token in (
            "2026-12-28 20:41 JST",
            "パイロット 3 件",
            "翌日",
            "pg_stat_monitor",
            "宛先選択が未確定",
            "反応確認の観測項目",
            "停止条件",
            "403",
            "429",
            "既存スレッド返信型は 0 件",
        ):
            self.assertIn(token, self.md_text)

    def test_zero_forbidden_claims_placeholders_and_leaks(self):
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
