#!/usr/bin/env python3
"""Unit tests for PR #1636 post-CLI-6 ordering contradiction fix (#2)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = PACK_DIR / "apply_pr1636_ordering_fix.py"
PATCH_PATH = PACK_DIR / "fix-pr1636-post-cli6-ordering.patch"
MANIFEST_PATH = PACK_DIR / "contradiction-fix-2-manifest.json"

sys.path.insert(0, str(PACK_DIR))
import apply_pr1636_ordering_fix as fixer  # noqa: E402


SAMPLE_PR1636_EXCERPT = """# 公開ドキュメント 68文書・84配置（候補適用60/68・clean本適用0/68）オーナー承認提示パック（1枚・日本語）

## 2. 承認で何が起きるか・必要な真正入力

- **承認後に起きること**: Phase B 切替（`#1574`）および正式 Release・GA4 発行に連動して、候補適用済み60文書（＋4文書の正式 `CLI_SHA256` 差し替え）と残8文書（Wave A 6文書＋Wave B 2文書）を clean 本番リポジトリ（`build` / `catalog`）へ **0/68 → 68/68文書（84/84配置）** 本適用します。

## 3. 承認後の実行順と所要目安（計 約20〜30分）

| 順 | フェーズ | 所要目安 | 実施内容 | 到達状態 |
|---:|---|---:|---|---|
| **1** | **本適用フェーズ1（切替同時）** | 約10〜15分 | 候補適用済み60文書・74配置の本番反映＋4文書（`website-copy`/`install` EN/JA）の正式 `CLI_SHA256` 差し替え＋Wave A 6文書・8配置（`#1614`）適用 | **66/68文書・82/84配置** |

## 5. オーナー承認チェック（2点）

- [ ] **本適用承認**: 正式 Release・切替日・GA4 実測定IDの確定後に、フェーズ1（66/68）→ フェーズ2（68/68）の順で clean 本番リポジトリへ本適用してよい。

## 6. 参照する既存PR（重複なし）

- **4文書 CLI_SHA256 整合確認・Phase B 承認サマリー**: PR `#1574`（`4c9bbda21dd853bfce0099b7a7ffbf3fdb2bbf2f`）
- **連動承認提示パック**: `#1627`（SEO 6件）、`#1629`（外部検証）、`#1630`（G1最終統合）
"""


class TestPr1636OrderingFix(unittest.TestCase):
    def test_manifest_integrity_and_8_pack_audit(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["fix_sequence_number"], 2)
        self.assertEqual(manifest["previous_fix_pr"]["pr_number"], 1639)
        self.assertEqual(manifest["target_fix"]["pr_number"], 1636)
        self.assertEqual(
            manifest["numerator_movement"]["contradiction_fixes_cumulative"], "1 -> 2"
        )

        audited_prs = [item["pr_number"] for item in manifest["audited_8_packs"]]
        self.assertEqual(
            audited_prs, [1632, 1633, 1634, 1636, 1637, 1629, 1627, 1418]
        )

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

    def test_transform_enforces_post_cli6_order(self) -> None:
        updated = fixer.transform_content(SAMPLE_PR1636_EXCERPT)
        self.assertNotIn("本適用フェーズ1（切替同時）", updated)
        self.assertIn("2026-12-28 10:14 JST 正本順", updated)
        self.assertIn("CLI本番動作6件 #1634 完了後", updated)
        self.assertIn("`CLI本番動作6件（#1634）` 完了後・clean本適用", updated)
        self.assertIn("#1639", updated)
        self.assertIn("#1632", updated)
        self.assertIn("#1633", updated)
        self.assertIn("#1637", updated)

    def test_patch_file_structure_and_targets(self) -> None:
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn(f"--- a/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn(f"+++ b/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn("-| **1** | **本適用フェーズ1（切替同時）**", patch_text)
        self.assertIn("+| **1** | **本適用フェーズ1（CLI本番動作6件 #1634 完了後）**", patch_text)
        self.assertIn("#1634", patch_text)
        self.assertIn("#1639", patch_text)

    def test_cli_write_and_deterministic_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "orig.md"
            out = Path(tmpdir) / "patched.md"
            src.write_text(SAMPLE_PR1636_EXCERPT, encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--source", str(src), "--write-target", str(out)],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("Wrote updated markdown", proc.stdout)
            patched = out.read_text(encoding="utf-8")
            self.assertIn("CLI本番動作6件 #1634 完了後", patched)
            self.assertNotIn("本適用フェーズ1（切替同時）", patched)


if __name__ == "__main__":
    unittest.main()
