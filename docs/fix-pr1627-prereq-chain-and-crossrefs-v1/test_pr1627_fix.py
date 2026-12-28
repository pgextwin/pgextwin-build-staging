#!/usr/bin/env python3
"""Unit tests for PR #1627 prerequisite chain & cross-reference fix (#5)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = PACK_DIR / "apply_pr1627_fix.py"
PATCH_PATH = PACK_DIR / "fix-pr1627-prereq-chain-and-crossrefs.patch"
MANIFEST_PATH = PACK_DIR / "contradiction-fix-5-manifest.json"

sys.path.insert(0, str(PACK_DIR))
import apply_pr1627_fix as fixer  # noqa: E402


SAMPLE_PR1627_EXCERPT = """# SEO外部施策6件 オーナー承認提示パック（1枚・日本語）

**ステータス: オーナー承認提示のみ（承認 `0/1`・外部登録／提出 `0/6` 維持）**
※本資料は**公開後（Phase B 正式切替 2/2 および公開直後検証 `#1507` 全件 PASS 後）**に実施する外部登録6施策の判断材料です。正式公開前の登録・提出は一切行いません。

## 1. 全体像・所要時間・必要なアカウント

- **下流への接続**: `SEO-1`〜`SEO-6` の完了（`6/6`）により、公開ドキュメント残2文書・2配置（Wave B `#1614` の `GA_ID` 反映）が完了し、さらに上流連絡79件（`#1418`）の前提ゲート「SEO 6/6完了」が揃います。

## 2. 公開後の実施順序（1→6）・アカウント操作・所要目安

| **4** | **winget** | GitHub（＋Windows実機） | 公開済みCLI 1.0の版・URL・SHA-256で3 YAMLを作成 → Windows実機で `wingetcreate` / `winget validate` → `microsoft/winget-pkgs` へフォーク＆PR提出 | 約20〜30分（＋レビュー待ち） | 正式公開CLI 1.0の匿名HTTP 200・SHA-256一致確認済み（`#1507`） |

## 3. 承認前にオーナーが決める3点

3. **一括承認と順序厳守**: 正式公開（Phase B `2/2`）および公開直後検証（`#1507`）PASS 後に、上記 **1 → 6 の順**で実施開始してよいか（`[ ] 一括承認 / [ ] 個別判断`）。

## 5. 参照する既存準備パック（重複なし・流用関係）

- **上流連絡79件オーナー承認提示パック（既存・重複回避）**: PR `#1418`（`460f6ecaf6b8c32b26138cff6d72290b5f67b07d`）
"""


class TestPr1627Fix(unittest.TestCase):
    def test_manifest_integrity_and_5_pack_audit(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["fix_sequence_number"], 5)
        self.assertEqual(
            [p["pr_number"] for p in manifest["previous_fix_prs"]],
            [1639, 1641, 1642, 1643],
        )
        self.assertEqual(manifest["target_fix"]["pr_number"], 1627)
        self.assertEqual(
            manifest["numerator_movement"]["contradiction_fixes_cumulative"], "4 -> 5"
        )

        audited_prs = [item["pr_number"] for item in manifest["audited_5_packs"]]
        self.assertEqual(audited_prs, [1632, 1633, 1634, 1637, 1627])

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

    def test_transform_aligns_prereq_chain_and_crossrefs(self) -> None:
        updated = fixer.transform_content(SAMPLE_PR1627_EXCERPT)
        self.assertNotIn("公開後（Phase B 正式切替 2/2 および公開直後検証 `#1507` 全件 PASS 後）", updated)
        self.assertIn("前提7工程", updated)
        self.assertIn("#1629`/`#1642", updated)
        self.assertIn("#1636`/`#1641", updated)
        self.assertIn("#1418`/`#1643", updated)
        self.assertIn("#1630", updated)
        self.assertIn("#1634", updated)

    def test_patch_file_structure_and_targets(self) -> None:
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn(f"--- a/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn(f"+++ b/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn("#1629`/`#1642", patch_text)
        self.assertIn("#1643", patch_text)

    def test_cli_write_and_deterministic_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "orig.md"
            out = Path(tmpdir) / "patched.md"
            src.write_text(SAMPLE_PR1627_EXCERPT, encoding="utf-8")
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
            self.assertIn("前提7工程", patched)
            self.assertIn("#1630", patched)


if __name__ == "__main__":
    unittest.main()
