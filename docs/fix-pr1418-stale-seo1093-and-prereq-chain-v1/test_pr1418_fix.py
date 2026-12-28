#!/usr/bin/env python3
"""Unit tests for PR #1418 stale SEO #1093 ref & prerequisite chain fix (#4)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = PACK_DIR / "apply_pr1418_fix.py"
PATCH_PATH = PACK_DIR / "fix-pr1418-stale-seo1093-and-prereq-chain.patch"
MANIFEST_PATH = PACK_DIR / "contradiction-fix-4-manifest.json"

sys.path.insert(0, str(PACK_DIR))
import apply_pr1418_fix as fixer  # noqa: E402


SAMPLE_PR1418_EXCERPT = """# Upstream-Contact Owner Approval Presentation Sheet (79 Items)

## 2. Global Send-Eligibility Prerequisites (All 79 Currently Blocked)

1. Formal catalog publication completed and anonymous HTTP 200 readback verified for {{CATALOG_URL}} and {{RELEASE_URL}}
2. Post-publication SEO 6/6 completed (#1093, currently 0/6)
3. #610 PGPORT check resolved or explicitly deferred by owner

## 6. Reconciliation Notes Across Staging Artifacts

- **Supplementary frozen-63 prep PRs (`#1108` `pg_background`, `#1111` `pg_bulkload`)**: Recorded as reconciled references; they do not expand the canonical 79-row approval denominator.
"""


class TestPr1418Fix(unittest.TestCase):
    def test_manifest_integrity_and_6_pack_audit(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["fix_sequence_number"], 4)
        self.assertEqual(
            [p["pr_number"] for p in manifest["previous_fix_prs"]],
            [1639, 1641, 1642],
        )
        self.assertEqual(manifest["target_fix"]["pr_number"], 1418)
        self.assertEqual(
            manifest["numerator_movement"]["contradiction_fixes_cumulative"], "3 -> 4"
        )

        audited_prs = [item["pr_number"] for item in manifest["audited_6_packs"]]
        self.assertEqual(audited_prs, [1632, 1633, 1634, 1637, 1627, 1418])

        real = manifest["real_process_numerators_unchanged"]
        self.assertEqual(real["g1_real_check"], "0/1")
        self.assertEqual(real["phase_b_real_cutover"], "0/2")
        self.assertEqual(real["registry_real_generation"], "0/1")
        self.assertEqual(real["signed_feed_real_asset"], "0/1")
        self.assertEqual(real["cli_production_verification"], "0/6")
        self.assertEqual(real["public_docs_candidate_apply_docs"], "60/68")
        self.assertEqual(real["public_docs_candidate_apply_placements"], "74/84")
        self.assertEqual(real["public_docs_clean_main_apply"], "0/68")
        self.assertEqual(real["not_included_live_display"], "8/29")
        self.assertEqual(real["not_included_live_cutover"], "0/21")
        self.assertEqual(real["external_verification_real"], "0/1")
        self.assertEqual(real["seo_external_measures_real"], "0/6")
        self.assertEqual(real["upstream_approved"], "0/79")
        self.assertEqual(real["upstream_sent"], "0/79")

    def test_transform_replaces_stale_1093_and_anchors_chain(self) -> None:
        updated = fixer.transform_content(SAMPLE_PR1418_EXCERPT)
        self.assertNotIn("completed (#1093, currently 0/6)", updated)
        self.assertIn("owner approval pack #1627", updated)
        self.assertIn("supersedes legacy #1093", updated)
        self.assertIn("external verification 1/1 #1629/#1642", updated)
        self.assertIn("Wave B public docs privacy EN/JA (68/68 docs, 84/84 placements", updated)
        self.assertIn("17 unsupplied inputs: 16 batch decision / 1 runtime observed / 0 pre-measurable", updated)

    def test_patch_file_structure_and_targets(self) -> None:
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn(f"--- a/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn(f"+++ b/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn("-2. Post-publication SEO 6/6 completed (#1093, currently 0/6)", patch_text)
        self.assertIn("owner approval pack #1627", patch_text)
        self.assertIn("#1642", patch_text)

    def test_cli_write_and_deterministic_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "orig.md"
            out = Path(tmpdir) / "patched.md"
            src.write_text(SAMPLE_PR1418_EXCERPT, encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_PATH),
                    "--source",
                    str(src),
                    "--write-target",
                    str(out),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("Wrote updated markdown", proc.stdout)
            patched = out.read_text(encoding="utf-8")
            self.assertIn("owner approval pack #1627", patched)
            self.assertIn("#1630", patched)


if __name__ == "__main__":
    unittest.main()
