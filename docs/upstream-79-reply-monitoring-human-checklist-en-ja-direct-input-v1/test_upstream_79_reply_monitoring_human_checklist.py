#!/usr/bin/env python3
"""Unit tests for upstream-79 reply monitoring EN/JA human checklist direct input."""
import json
import pathlib
import subprocess
import sys
import unittest

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import verify_upstream_79_reply_monitoring_human_checklist as verifier  # noqa: E402


class TestUpstream79ReplyMonitoringHumanChecklist(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (BASE_DIR / "upstream-79-reply-monitoring-human-checklist-manifest.json").read_text(encoding="utf-8")
        )
        self.en_text = (BASE_DIR / self.manifest["checklistFiles"]["en"]).read_text(encoding="utf-8")
        self.ja_text = (BASE_DIR / self.manifest["checklistFiles"]["ja"]).read_text(encoding="utf-8")

    def test_01_verifier_passes(self):
        res = verifier.verify()
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["checkGroups"], 6)
        self.assertEqual(res["upstreamTotal"], 79)
        self.assertEqual(res["nullTokens"], 10)
        self.assertEqual(res["duplicates"], 0)
        self.assertEqual(res["missing"], 0)

    def test_02_en_ja_check_group_parity(self):
        expected = [f"UM-{i}" for i in range(1, 7)]
        self.assertEqual([g["id"] for g in self.manifest["checkGroups"]], expected)
        for gid in expected:
            self.assertIn(f"### {gid}:", self.en_text)
            self.assertIn(f"### {gid}:", self.ja_text)

    def test_03_duplicate_avoidance_pr1496_recorded(self):
        dup = self.manifest["duplicateAvoidanceEvidence"]["primaryDuplicatePr"]
        self.assertEqual(dup["pr"], 1496)
        self.assertEqual(dup["head"], "c4bae7618b943a444eab315f57cad7ea892b2651")

    def test_04_null_tokens_strictly_maintained(self):
        self.assertEqual(len(self.manifest["nullTokens10"]), 10)
        for item in self.manifest["nullTokens10"]:
            self.assertIsNone(item["value"])
            self.assertIn(item["token"], self.en_text)
            self.assertIn(item["token"], self.ja_text)

    def test_05_governance_flags(self):
        self.assertEqual(self.manifest["numerator"]["upstreamApprovedActual"], "0/79")
        self.assertEqual(self.manifest["numerator"]["upstreamSentActual"], "0/79")
        self.assertTrue(self.manifest["governance"]["stagingDraftPrOnly"])
        self.assertFalse(self.manifest["governance"]["upstreamSent"])
        self.assertFalse(self.manifest["governance"]["announced"])

    def test_06_cli_verifier_exit_zero(self):
        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "verify_upstream_79_reply_monitoring_human_checklist.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
