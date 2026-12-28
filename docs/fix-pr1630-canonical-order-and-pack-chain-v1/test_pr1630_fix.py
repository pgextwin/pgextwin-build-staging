#!/usr/bin/env python3
"""Unit tests for PR #1630 canonical order & pack-chain sync fix (#6)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = PACK_DIR / "apply_pr1630_fix.py"
PATCH_PATH = PACK_DIR / "fix-pr1630-canonical-order-and-pack-chain.patch"
MANIFEST_PATH = PACK_DIR / "contradiction-fix-6-manifest.json"

sys.path.insert(0, str(PACK_DIR))
import apply_pr1630_fix as fixer  # noqa: E402


SAMPLE_PR1630_EXCERPT = """# G1 一括承認提示パック 最終統合版（1枚・日本語）

| **公開ドキュメント候補適用** | **60/68文書・74/84配置 維持**（残8文書・10配置は承認後へ移行・直接入力準備済み） | `#1614`（`786d6d51`: Wave A 6文書8配置＋Wave B 2文書2配置）、`#1574`（`4c9bbda2`: 4文書CLI_SHA256整合確認）、`#1619`（`5f50acca`） |
| **非収録21件（実表示8/29維持）** | **切替直後・即適用入力 21/21件（42 EN/JA表示）準備済み** | `#1621`（`ee8d9a3a`）、`#1625`（`e1be9660`） |
| **公開直後 外部検証（0/1）承認提示** | **承認提示 1/1件 完了**（3段階・15項目、約40〜65分） | `#1629`（`1c8910f6`）、参照 `#1494`/`#1507`/`#1519` |
| **SEO外部施策6件（0/6）承認提示** | **承認提示 1/1件 完了**（1→6順、約75〜115分） | `#1627`（`3736d02a`）、参照 `#1419`/`#1508` |
| **上流連絡79件（0/79）承認提示** | **承認提示 1/1件 完了**（送信可24・defer1・watch6・hold48） | `#1418`（`460f6eca`）、参照 `#1092` |

※`52199960358` の SHA-256 は未署名・未公開の候補値のため、公開ドキュメント（60/68維持）への正式投入は行わず、正式Release公開後の真正値で確定します。

- **承認後の実行順（ゲート厳守）**:
  1. **G1 exact target 最終確認**（`0/1 → 1/1`）
  2. **Phase B 正式切替**（`0/2 → 2/2`）＋ 正式Release公開 ＋ **Wave A 6文書8配置適用**（`#1614`: 60/68 → 66/68）＋ **非収録21件適用**（`#1625`: 8/29 → 29/29）
  3. **公開直後 外部検証**（`0/1 → 1/1`、`#1629` 3段階・15項目 `S1-1`〜`S3-5` 全PASS）
  4. **SEO外部施策6件**（`0/6 → 6/6`、`#1627` 1→6順）＋ `SEO-3` GA4実測定IDで **Wave B 2文書2配置適用**（`#1614`: 66/68 → 68/68・84/84）
  5. **上流連絡79件**（`#1418`、送信可24件から段階実施・ペース制限厳守）

- [ ] **G1 一括承認**: 上記の到達状況・3 Run成功・承認後実行順（1→5）を確認し、一括承認項目16件および次段（Phase B 切替）への移行を承認する。
"""


class TestPr1630Fix(unittest.TestCase):
    def test_manifest_integrity_and_real_numerators(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["fix_sequence_number"], 6)
        self.assertEqual(
            [p["pr_number"] for p in manifest["previous_fix_prs"]],
            [1639, 1641, 1642, 1643, 1645],
        )
        self.assertEqual(manifest["target_fix"]["pr_number"], 1630)
        self.assertEqual(
            manifest["numerator_movement"]["contradiction_fixes_cumulative"], "5 -> 6"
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
        self.assertEqual(real["public_docs_clean_main_apply_placements"], "0/84")
        self.assertEqual(real["not_included_live_display"], "8/29")
        self.assertEqual(real["not_included_live_cutover"], "0/21")
        self.assertEqual(real["external_verification_real"], "0/1")
        self.assertEqual(real["seo_external_measures_real"], "0/6")
        self.assertEqual(real["upstream_approved"], "0/79")
        self.assertEqual(real["upstream_sent"], "0/79")

    def test_transform_enforces_canonical_order_and_all_10_packs(self) -> None:
        updated = fixer.transform_content(SAMPLE_PR1630_EXCERPT)
        self.assertNotIn("承認後実行順（1→5）", updated)
        self.assertIn("承認前の残工程（1工程のみ）", updated)
        self.assertIn("承認後実行順（1→9、2026-12-28 10:14 JST 正本順）", updated)
        for token in (
            "#1632",
            "#1633",
            "#1634",
            "#1636`/`#1641",
            "#1637",
            "#1629`/`#1642",
            "#1627`/`#1645",
            "#1418`/`#1643",
            "#1639",
            "52de6c9",
            "#1644",
            "CLI本番動作は `0/6` のまま不変",
        ):
            self.assertIn(token, updated)

    def test_patch_file_structure_and_targets(self) -> None:
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn(f"--- a/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn(f"+++ b/{fixer.TARGET_REL_PATH}", patch_text)
        self.assertIn("#1632", patch_text)
        self.assertIn("#1645", patch_text)
        self.assertIn("52de6c9", patch_text)

    def test_cli_write_and_deterministic_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "orig.md"
            out = Path(tmpdir) / "patched.md"
            src.write_text(SAMPLE_PR1630_EXCERPT, encoding="utf-8")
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
            self.assertIn("承認前の残工程（1工程のみ）", patched)
            self.assertIn("52de6c9", patched)


if __name__ == "__main__":
    unittest.main()
