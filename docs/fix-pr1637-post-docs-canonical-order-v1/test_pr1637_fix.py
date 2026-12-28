#!/usr/bin/env python3
"""Unit tests for PR #1637 post-docs canonical order fix (#7)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = PACK_DIR / "apply_pr1637_fix.py"
PATCH_PATH = PACK_DIR / "fix-pr1637-post-docs-canonical-order.patch"
MANIFEST_PATH = PACK_DIR / "contradiction-fix-7-manifest.json"

sys.path.insert(0, str(PACK_DIR))
import apply_pr1637_fix as fixer  # noqa: E402


SAMPLE_PR1637_EXCERPT = """# 非収録実表示 8/29→29/29（実ページ切替 0/21）オーナー承認提示パック（1枚・日本語）

| **切替順序制約（`sslutils`）** | 現行本番 `pgextwin/catalog:index.json` に `sslutils` が残存しているため、**Phase B の `index.json` 切替（`sslutils` 除外）と同時適用**が必須 | 他20件は現行 `index.json` と重複 `0` 件 |

| **1** | **正本 JSON パッチ適用** | 約2分 | Phase B `index.json` 切替と同時に `site/data/not-included.json` へ `#1625` パッチを適用 | `git apply` 成功・`cli-unsupported` が `8 → 29` 件・`sslutils` 重複 `0` |

- [ ] **非収録21件の本番切替承認**: Phase B `index.json` 切替と同時に `#1625` パッチを適用し、4面を `8/29 → 29/29件` へ切り替えてよい。

- **(1) 公開ドキュメント68文書 承認提示（重複回避）**: PR `#1636`（`8d9b368927c479d72f4246d2f115961ea8fdc401`）
- **連動承認提示パック**: `#1629`（外部検証 `S1-3`）、`#1630`（G1最終統合）
"""


class TestPr1637Fix(unittest.TestCase):
    def test_manifest_integrity_and_4_pack_reaudit(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["fix_sequence_number"], 7)
        self.assertEqual(
            [p["pr_number"] for p in manifest["previous_fix_prs"]],
            [1639, 1641, 1642, 1643, 1645, 1647],
        )
        self.assertEqual(manifest["target_fix"]["pr_number"], 1637)
        self.assertEqual(
            manifest["numerator_movement"]["contradiction_fixes_cumulative"], "6 -> 7"
        )

        audited_prs = [item["pr_number"] for item in manifest["reaudited_4_remaining_packs"]]
        self.assertEqual(audited_prs, [1632, 1633, 1634, 1637])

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

    def test_transform_fixes_post_docs_canonical_order(self) -> None:
        updated = fixer.transform_content(SAMPLE_PR1637_EXCERPT)
        self.assertNotIn("Phase B の `index.json` 切替（`sslutils` 除外）と同時適用", updated)
        self.assertNotIn("Phase B `index.json` 切替と同時に", updated)
        self.assertIn("2026-12-28 10:14 JST 正本順", updated)
        self.assertIn("#1636`/`#1641", updated)
        self.assertIn("#1630`/`#1647", updated)
        self.assertIn("#1629`/`#1642", updated)
        self.assertIn("#1574`/`#1639", updated)

    def test_patch_file_structure_and_targets(self) -> None:
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn(f"--- a/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn(f"+++ b/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn("#1641", patch_text)
        self.assertIn("#1647", patch_text)

    def test_cli_write_and_deterministic_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "orig.md"
            out = Path(tmpdir) / "patched.md"
            src.write_text(SAMPLE_PR1637_EXCERPT, encoding="utf-8")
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
            self.assertIn("#1647", patched)


if __name__ == "__main__":
    unittest.main()
