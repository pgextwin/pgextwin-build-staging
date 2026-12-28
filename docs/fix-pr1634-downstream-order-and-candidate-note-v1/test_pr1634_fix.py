#!/usr/bin/env python3
"""Unit tests for PR #1634 downstream order & candidate note fix (#8)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = PACK_DIR / "apply_pr1634_fix.py"
PATCH_PATH = PACK_DIR / "fix-pr1634-downstream-order-and-candidate-note.patch"
MANIFEST_PATH = PACK_DIR / "contradiction-fix-8-manifest.json"

sys.path.insert(0, str(PACK_DIR))
import apply_pr1634_fix as fixer  # noqa: E402


SAMPLE_PR1634_EXCERPT = """# CLI本番動作6件（0/6）オーナー承認提示パック（1枚・日本語）

- **下流への接続**: 本6件の全PASS（`6/6`）が、公開直後 外部検証（`#1629`、とくに `S3-1`〜`S3-5`）および SEO 外部施策6件（`#1627`: winget / Scoop 提出）へ進むための実動作根拠になります。

以下のいずれか1件でも発生した場合、**即時中止**し、後続の外部検証完了宣言・winget/Scoop提出・告知へ進みません:

- [ ] **フェイルクローズ承認**: 6件のうち1件でも不合格が出た場合は即停止し、原因解消と再PASSまで winget / Scoop / 告知へ進まない。

- **候補CI成功実績**: `pgextwin/catalog-clean-candidate` Run `52199960358`（候補ビルド）、Run `52199992931`（Windows契約フィクスチャ、HEAD `cb69dec7`、`success`）
- **後続 公開直後外部検証・SEO承認提示**: PR `#1629`（`1c8910f6`）、PR `#1627`（`3736d02a`）、PR `#1630`（`318c71a4`）
"""


class TestPr1634Fix(unittest.TestCase):
    def test_manifest_integrity_and_real_numerators(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["fix_sequence_number"], 8)
        self.assertEqual(
            [p["pr_number"] for p in manifest["previous_fix_prs"]],
            [1639, 1641, 1642, 1643, 1645, 1647, 1648],
        )
        self.assertEqual(manifest["target_fix"]["pr_number"], 1634)
        self.assertEqual(
            manifest["numerator_movement"]["contradiction_fixes_cumulative"], "7 -> 8"
        )

        real = manifest["real_process_numerators_unchanged"]
        self.assertEqual(real["g1_real_check"], "0/1")
        self.assertEqual(real["phase_b_real_cutover"], "0/2")
        self.assertEqual(real["registry_real_generation"], "0/1")
        self.assertEqual(real["signed_feed_real_asset"], "0/1")
        self.assertEqual(real["cli_production_verification"], "0/6")
        self.assertEqual(real["public_docs_candidate_apply_docs"], "60/68")
        self.assertEqual(real["public_docs_candidate_apply_placements"], "74/84")
        self.assertEqual(real["public_docs_clean_main_apply_docs"], "0/68")
        self.assertEqual(real["not_included_live_display"], "8/29")
        self.assertEqual(real["not_included_live_cutover"], "0/21")
        self.assertEqual(real["external_verification_real"], "0/1")
        self.assertEqual(real["seo_external_measures_real"], "0/6")
        self.assertEqual(real["upstream_approved"], "0/79")
        self.assertEqual(real["upstream_sent"], "0/79")

    def test_transform_aligns_downstream_order_and_candidate_note(self) -> None:
        updated = fixer.transform_content(SAMPLE_PR1634_EXCERPT)
        self.assertNotIn("- **下流への接続**: 本6件の全PASS", updated)
        for token in (
            "#1636`/`#1641",
            "#1637`/`#1648",
            "#1629`/`#1642",
            "#1627`/`#1645",
            "#1630`/`#1647",
            "52de6c9",
            "#1644",
            "CLI本番動作は `0/6` のまま維持",
        ):
            self.assertIn(token, updated)

    def test_patch_file_structure_and_targets(self) -> None:
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn(f"--- a/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn(f"+++ b/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn("#1636`/`#1641", patch_text)
        self.assertIn("#1648", patch_text)
        self.assertIn("52de6c9", patch_text)

    def test_cli_write_and_deterministic_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "orig.md"
            out = Path(tmpdir) / "patched.md"
            src.write_text(SAMPLE_PR1634_EXCERPT, encoding="utf-8")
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
            self.assertIn("#1636`/`#1641", patched)
            self.assertIn("#1648", patched)


if __name__ == "__main__":
    unittest.main()
