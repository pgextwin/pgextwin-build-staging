#!/usr/bin/env python3
"""Unit tests for remaining-8 public docs direct-apply input and fail-closed applier."""

from __future__ import annotations

import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import apply_remaining8_direct_input as mod  # noqa: E402


class Remaining8DirectApplyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = mod.load_direct_input()

    def test_committed_spec_has_zero_fabricated_values_and_matches_live_counts(self) -> None:
        mod.check_spec(self.spec)
        snap = self.spec["candidateStateSnapshot"]
        self.assertEqual(snap["buildCleanCandidate"]["prNumber"], 1)
        self.assertEqual(snap["catalogCleanCandidateDocs"]["prNumber"], 2)
        self.assertEqual(snap["buildCleanCandidate"]["releasesCount"], 0)
        self.assertEqual(snap["catalogCleanCandidateDocs"]["releasesCount"], 0)
        self.assertEqual(snap["cleanProductionAppliedDocuments"], 0)

    def test_rejects_placeholder_and_malformed_values(self) -> None:
        for bad in [
            {"{{RELEASE_DATE}}": "TBD"},
            {"{{RELEASE_DATE}}": "2026/12/28"},
            {"{{GA_ID}}": "G-XXXX"},
            {"{{CLI_RELEASE_TAG}}": "v1.0.0"},
            {"{{CLI_VERSION}}": "{{CLI_VERSION}}"},
        ]:
            with self.assertRaises(ValueError):
                mod.validate_token_values(self.spec, bad)

    def test_wave_a_unlocks_6_docs_8_placements_while_keeping_privacy_blocked(self) -> None:
        wave_a_values = {
            "{{CLI_VERSION}}": "1.0.0",
            "{{CLI_RELEASE_TAG}}": "cli-v1.0.0",
            "{{RELEASE_TAG}}": "v1.0.0",
            "{{RELEASE_DATE}}": "2027-01-15",
            "{{REVIEW_DATE}}": "2027-01-15",
            "{{EFFECTIVE_DATE}}": "2027-01-15",
            "{{GA_ID}}": None,
        }
        with tempfile.TemporaryDirectory() as tmp:
            tpl_dir = pathlib.Path(tmp) / "tpl"
            out_dir = pathlib.Path(tmp) / "out"
            tpl_dir.mkdir()
            for doc in self.spec["documents"]:
                body = f"# {doc['docId']}\n" + "\n".join(doc["requiredTokens"]) + "\n"
                (tpl_dir / f"{doc['docId']}.md").write_text(body, encoding="utf-8")

            res = mod.apply_ready_documents(self.spec, wave_a_values, tpl_dir, out_dir)
            self.assertEqual(res["appliedDocuments"], 6)
            self.assertEqual(res["appliedPlacements"], 8)
            self.assertEqual(res["blockedDocuments"], 2)
            blocked_ids = {b["docId"] for b in res["blockedDetails"]}
            self.assertEqual(blocked_ids, {"privacy-en", "privacy-ja"})

    def test_wave_a_plus_b_unlocks_all_8_docs_10_placements_with_zero_leaks(self) -> None:
        full_values = {
            "{{CLI_VERSION}}": "1.0.0",
            "{{CLI_RELEASE_TAG}}": "cli-v1.0.0",
            "{{RELEASE_TAG}}": "v1.0.0",
            "{{RELEASE_DATE}}": "2027-01-15",
            "{{REVIEW_DATE}}": "2027-01-15",
            "{{EFFECTIVE_DATE}}": "2027-01-15",
            "{{GA_ID}}": "G-99999999",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tpl_dir = pathlib.Path(tmp) / "tpl"
            out_dir = pathlib.Path(tmp) / "out"
            tpl_dir.mkdir()
            for doc in self.spec["documents"]:
                body = f"# {doc['docId']}\n" + "\n".join(doc["requiredTokens"]) + "\n"
                (tpl_dir / f"{doc['docId']}.md").write_text(body, encoding="utf-8")

            res = mod.apply_ready_documents(self.spec, full_values, tpl_dir, out_dir)
            self.assertEqual(res["appliedDocuments"], 8)
            self.assertEqual(res["appliedPlacements"], 10)
            self.assertEqual(res["blockedDocuments"], 0)
            for p in out_dir.rglob("*.md"):
                txt = p.read_text(encoding="utf-8")
                self.assertNotIn("{{", txt)
                self.assertNotIn("}}", txt)


if __name__ == "__main__":
    unittest.main()
