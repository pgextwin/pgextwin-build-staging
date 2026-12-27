#!/usr/bin/env python3
"""Unit tests for the remaining-10-docs candidate-apply slice (2 applied / 8 deferred)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_remaining10_candidate_slice as verifier  # noqa: E402


class TestRemaining10CandidateSlice(unittest.TestCase):
    def test_pack_passes_all_verifier_checks(self) -> None:
        errors = verifier.verify_pack(HERE)
        self.assertEqual(errors, [])

    def test_patch_applies_cleanly_to_empty_git_repo_and_matches_candidate_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            subprocess.check_call(["git", "init", "-q"], cwd=repo)
            patch = HERE / "candidate.patch"
            subprocess.check_call(["git", "apply", "--check", str(patch)], cwd=repo)
            subprocess.check_call(["git", "apply", str(patch)], cwd=repo)
            for rel in ("docs/releases/release-notes-en.md", "docs/releases/release-notes-ja.md"):
                applied_text = (repo / rel).read_text(encoding="utf-8")
                expected_text = (HERE / "candidate" / rel).read_text(encoding="utf-8")
                self.assertEqual(applied_text, expected_text)

    def test_candidate_notice_clearly_distinguishes_from_official_release(self) -> None:
        en_text = (HERE / "candidate/docs/releases/release-notes-en.md").read_text(encoding="utf-8")
        ja_text = (HERE / "candidate/docs/releases/release-notes-ja.md").read_text(encoding="utf-8")
        self.assertIn("NOT the official Release SHA-256", en_text)
        self.assertIn("NOT the final official release count", en_text)
        self.assertIn("正式 Release 値ではありません", ja_text)
        self.assertIn("正式公開時の最終確定数ではありません", ja_text)
        self.assertIn("{{SIGNED_CATALOG_SHA256}}", en_text)
        self.assertIn("{{SIGNED_CATALOG_SHA256}}", ja_text)

    def test_deferred_8_docs_10_slots_cover_all_non_determinable_items(self) -> None:
        manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
        deferred_ids = sorted(d["docId"] for d in manifest["deferredDocuments"])
        self.assertEqual(
            deferred_ids,
            [
                "changelog-en",
                "changelog-ja",
                "docs-hub-en",
                "docs-hub-ja",
                "privacy-en",
                "privacy-ja",
                "terms-en",
                "terms-ja",
            ],
        )
        total_deferred_slots = sum(len(d["slots"]) for d in manifest["deferredDocuments"])
        self.assertEqual(total_deferred_slots, 10)


if __name__ == "__main__":
    unittest.main()
