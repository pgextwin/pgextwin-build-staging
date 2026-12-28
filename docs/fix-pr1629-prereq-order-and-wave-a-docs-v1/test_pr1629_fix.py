#!/usr/bin/env python3
"""Unit tests for PR #1629 prerequisite order & Wave A doc-count contradiction fix (#3)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = PACK_DIR / "apply_pr1629_fix.py"
PATCH_PATH = PACK_DIR / "fix-pr1629-prereq-order-and-wave-a-docs.patch"
MANIFEST_PATH = PACK_DIR / "contradiction-fix-3-manifest.json"

sys.path.insert(0, str(PACK_DIR))
import apply_pr1629_fix as fixer  # noqa: E402


SAMPLE_PR1629_EXCERPT = """# 公開直後 外部検証（0/1）オーナー承認提示パック（1枚・日本語）

**ステータス: オーナー承認提示のみ（外部検証承認提示 `0/1 → 1/1`・実外部検証 `0/1` 維持）**
※本資料は、**Phase B 正式切替（2/2）の完了直後**、SEO外部施策6件（`#1627`）・公開告知・上流連絡79件（`#1418`）へ進む前に実施する「公開直後 外部検証（3段階・全15項目 `S1-1`〜`S3-5`）」のオーナー承認判断用1枚物です。実検証・外部登録・送信・公開・マージは一切行っていません。

## 1. 実施概要・所要時間・前提条件

- **開始条件**: Phase B 正式切替（`2/2`）および公開GitHub Pages / Releaseデプロイ完了後。

## 3. 承認後に即実施する3段階手順・判定基準・証拠の残し方

| **1** | **未ログイン site／README 確認**（`S1-1`〜`S1-5`） | 約10〜15分 | シークレットブラウザ＋匿名 `curl` でEN/JAトップ・68文書84配置・非収録29/29件・README/SECURITY/SUPPORTを確認し、未置換トークン・個人メールを機械スキャン | 全対象 HTTP 200／404リンク `0` 件／旧リポ名（`-dev`/`-staging`/`-clean-candidate`）参照 `0` 件／非収録EN・JAとも `29/29` 件／未置換 `{{...}}` `0` 件／個人メール・`mailto:` `0` 件 | UTCタイムスタンプ付きHTTPログ、EN/JAスクリーンショット、リンク検査サマリ、スキャナ終了コード `0` ログ |

## 5. オーナー承認チェック（3点）

- [ ] **範囲承認**: Phase B 正式切替（`2/2`）直後に、上記3段階・全15項目（`S1-1`〜`S3-5`）を外部検証として実施する。

## 6. 参照する既存準備パック（重複なし・流用関係）

- **後続 SEO 6件 オーナー承認提示パック**: PR `#1627`（`3736d02a66`）
"""


class TestPr1629Fix(unittest.TestCase):
    def test_manifest_integrity_and_7_pack_audit(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["fix_sequence_number"], 3)
        self.assertEqual(
            [p["pr_number"] for p in manifest["previous_fix_prs"]], [1639, 1641]
        )
        self.assertEqual(manifest["target_fix"]["pr_number"], 1629)
        self.assertEqual(
            manifest["numerator_movement"]["contradiction_fixes_cumulative"], "2 -> 3"
        )

        audited_prs = [item["pr_number"] for item in manifest["audited_7_packs"]]
        self.assertEqual(audited_prs, [1632, 1633, 1634, 1637, 1629, 1627, 1418])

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

    def test_transform_fixes_prereq_order_and_wave_a_docs(self) -> None:
        updated = fixer.transform_content(SAMPLE_PR1629_EXCERPT)
        self.assertNotIn("**Phase B 正式切替（2/2）の完了直後**", updated)
        self.assertNotIn("EN/JAトップ・68文書84配置・非収録29/29件", updated)
        self.assertIn("Wave A 完了済み66文書82配置", updated)
        self.assertIn("残Wave B 2文書2配置", updated)
        self.assertIn("#1632", updated)
        self.assertIn("#1633", updated)
        self.assertIn("#1634", updated)
        self.assertIn("#1636`/`#1641", updated)
        self.assertIn("#1637", updated)
        self.assertIn("#1630", updated)

    def test_patch_file_structure_and_targets(self) -> None:
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn(f"--- a/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn(f"+++ b/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn("Wave A 完了済み66文書82配置", patch_text)
        self.assertIn("#1634", patch_text)
        self.assertIn("#1641", patch_text)

    def test_cli_write_and_deterministic_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "orig.md"
            out = Path(tmpdir) / "patched.md"
            src.write_text(SAMPLE_PR1629_EXCERPT, encoding="utf-8")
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
            self.assertIn("Wave A 完了済み66文書82配置", patched)
            self.assertIn("前提6工程", patched)


if __name__ == "__main__":
    unittest.main()
