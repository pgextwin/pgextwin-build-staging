#!/usr/bin/env python3
"""Unit tests for four-docs-cli-sha256-candidate-apply-patch-v1."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from verify_four_docs_cli_sha256_candidate_patch import (
    CANDIDATE_SHA256,
    PACK_DIR,
    verify_pack,
)


class TestFourDocsCliSha256CandidatePatch(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads((PACK_DIR / "manifest.json").read_text(encoding="utf-8"))

    def test_verify_pack_passes_cleanly(self) -> None:
        result = verify_pack(PACK_DIR)
        self.assertTrue(result["ok"], msg=f"Verification failed: {result['errors']}")
        self.assertEqual(result["documentsChecked"], 4)
        self.assertEqual(result["duplicateCount"], 0)
        self.assertEqual(result["missingCount"], 0)

    def test_numerator_deltas_and_target_heads(self) -> None:
        base = self.manifest["baselineCandidateState"]
        self.assertEqual(base["documentsAppliedBefore"], 54)
        self.assertEqual(base["documentsAppliedAfter"], 58)
        self.assertEqual(base["documentsDelta"], 4)
        self.assertEqual(base["slotsAppliedBefore"], 68)
        self.assertEqual(base["slotsAppliedAfter"], 72)
        self.assertEqual(base["slotsDelta"], 4)
        self.assertEqual(
            base["buildCleanCandidate"]["head"],
            "9e22892bddda8caf1484ed4fbeef4abc6c9c0fb6",
        )
        self.assertEqual(
            base["catalogCleanCandidate"]["head"],
            "f2677bc56fd0f04af66ca622c6ab866d83474486",
        )
        self.assertEqual(base["buildCleanCandidate"]["addedSlotsByThisPatch"], 0)
        self.assertEqual(base["catalogCleanCandidate"]["addedSlotsByThisPatch"], 4)

    def test_candidate_sha_applied_and_official_placeholders_preserved(self) -> None:
        for doc in self.manifest["documents"]:
            path = PACK_DIR / doc["candidateFileRelativePath"]
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("{{CLI_SHA256}}", text)
            self.assertEqual(text.count(CANDIDATE_SHA256), 1)
            self.assertEqual(text.count("{{CLI_RELEASE_TAG}}"), 1)
            self.assertEqual(text.count("{{CLI_EXE_URL}}"), 1)

    def test_unresolved_official_release_values_stay_null(self) -> None:
        unresolved = self.manifest["officialReleaseUnresolvedValues"]
        self.assertEqual(
            unresolved,
            {
                "CLI_RELEASE_TAG": None,
                "CLI_EXE_URL": None,
                "OFFICIAL_SIGNED_CLI_SHA256": None,
            },
        )
        self.assertFalse(self.manifest["isOfficialRelease"])

    def test_git_apply_and_reverse_in_clean_repo(self) -> None:
        patch_path = PACK_DIR / "candidate.patch"
        with tempfile.TemporaryDirectory() as tmpdir:
            repo = Path(tmpdir) / "catalog-clean-candidate"
            repo.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "muse@example.invalid"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Muse"], cwd=repo, check=True)
            subprocess.run(["git", "commit", "--allow-empty", "-q", "-m", "init"], cwd=repo, check=True)

            subprocess.run(["git", "apply", "--check", str(patch_path)], cwd=repo, check=True)
            subprocess.run(["git", "apply", str(patch_path)], cwd=repo, check=True)

            created = sorted(
                str(p.relative_to(repo))
                for p in repo.rglob("*.md")
            )
            self.assertEqual(
                created,
                [
                    "docs/website/website-copy-en.md",
                    "docs/website/website-copy-ja.md",
                    "site/en/docs/install.md",
                    "site/ja/docs/install.md",
                ],
            )
            subprocess.run(["git", "apply", "-R", str(patch_path)], cwd=repo, check=True)
            remaining = list(repo.rglob("*.md"))
            self.assertEqual(remaining, [])

    def test_governance_flags_and_muse_self_reference(self) -> None:
        self.assertEqual(self.manifest["ownerAuthor"], "Muse")
        gov = self.manifest["governance"]
        for key, val in gov.items():
            if key in ("duplicateCount", "missingCount"):
                self.assertEqual(val, 0)
            else:
                self.assertFalse(val, msg=f"governance.{key} must be False")


if __name__ == "__main__":
    unittest.main()
