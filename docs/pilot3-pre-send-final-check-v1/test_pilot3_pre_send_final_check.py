import hashlib
import json
import re
import subprocess
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
DATA_JSON = PACK_DIR / "pilot3-pre-send-final-check.json"
DOC_MD = PACK_DIR / "PILOT3-PRE-SEND-FINAL-CHECK.md"

PR1722_COMMIT = "28070c64ca8513de1f577f808271da1c3a73b641"
PR1737_COMMIT = "ba05e3c90e410ef05935ca3cafdda6b1a772cced"

FORBIDDEN_LEAK_RE = re.compile(
    r"(private-prep|PRIVATE_MASTER_|CartoDB/odbc_fdw|EnterpriseDB/sslutils|"
    r"file_text_array_fdw|pgroonga/pgroonga|theory/pg-semver|"
    r"PERMISSION-20|PERMISSION-24|CONTRIBUTION-04)",
    re.IGNORECASE,
)


def sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


class TestPilot3PreSendFinalCheck(unittest.TestCase):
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

    def test_exact_3_pilot_items_match_pr1722_and_pr1737_byte_for_byte(self):
        items = self.data["items"]
        self.assertEqual(len(items), 3)
        self.assertEqual(
            [it["rowId"] for it in items],
            ["CONTRIBUTION-12", "CONTRIBUTION-22", "CONTRIBUTION-01"],
        )
        for it in items:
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
            self.assertFalse(it["liveRepoCheck"]["archived"])

    def test_required_sections_and_stop_conditions(self):
        for token in (
            "## (a)",
            "## (b)",
            "## (c)",
            "投稿 URL",
            "投稿時刻（JST）",
            "返信監視開始",
            "残り 20 件は送信しません",
            "403",
            "429",
            "hold 48",
        ):
            self.assertIn(token, self.md)
        self.assertFalse(self.data["sent"])
        self.assertFalse(self.data["english_copy_modified"])

    def test_zero_out_of_scope_leaks(self):
        for path, content in ((DATA_JSON, DATA_JSON.read_text(encoding="utf-8")), (DOC_MD, self.md)):
            self.assertIsNone(FORBIDDEN_LEAK_RE.search(content), f"Leak in {path.name}")


if __name__ == "__main__":
    unittest.main()
