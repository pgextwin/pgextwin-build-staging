#!/usr/bin/env python3
"""Deterministic patcher & verifier for PR #1630 canonical order & pack-chain sync fix (#6).

Aligns PR #1630 (docs/g1-batch-approval-final-integrated-onepager-v1/G1-BATCH-APPROVAL-FINAL-ONEPAGER.md)
with the 2026-12-28 10:14 JST canonical pre/post-approval sequence, all 10 owner-approval packs,
contradiction-fix PRs #1639/#1641/#1642/#1643/#1645, and catalog-clean-candidate HEAD 52de6c9 (#1644)
while keeping all real-process numerators strictly unchanged.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TARGET_REL_PATH = (
    "docs/g1-batch-approval-final-integrated-onepager-v1/"
    "G1-BATCH-APPROVAL-FINAL-ONEPAGER.md"
)

REPLACEMENTS: list[tuple[str, str]] = [
    (
        "| **公開ドキュメント候補適用** | **60/68文書・74/84配置 維持**（残8文書・10配置は承認後へ移行・直接入力準備済み） | `#1614`（`786d6d51`: Wave A 6文書8配置＋Wave B 2文書2配置）、`#1574`（`4c9bbda2`: 4文書CLI_SHA256整合確認）、`#1619`（`5f50acca`） |\n"
        "| **非収録21件（実表示8/29維持）** | **切替直後・即適用入力 21/21件（42 EN/JA表示）準備済み** | `#1621`（`ee8d9a3a`）、`#1625`（`e1be9660`） |\n"
        "| **公開直後 外部検証（0/1）承認提示** | **承認提示 1/1件 完了**（3段階・15項目、約40〜65分） | `#1629`（`1c8910f6`）、参照 `#1494`/`#1507`/`#1519` |\n"
        "| **SEO外部施策6件（0/6）承認提示** | **承認提示 1/1件 完了**（1→6順、約75〜115分） | `#1627`（`3736d02a`）、参照 `#1419`/`#1508` |\n"
        "| **上流連絡79件（0/79）承認提示** | **承認提示 1/1件 完了**（送信可24・defer1・watch6・hold48） | `#1418`（`460f6eca`）、参照 `#1092` |",
        "| **Phase B・registry・署名feed・CLI本番6件 承認提示** | **各承認提示 1/1件 完了**（実工程は Phase B `0/2`・registry `0/1`・署名feed `0/1`・CLI本番 `0/6` 維持） | `#1574`/`#1639`（Phase B）、`#1632`（registry）、`#1633`（署名feed）、`#1634`（CLI本番6件） |\n"
        "| **公開ドキュメント候補適用／clean本適用** | **候補適用 60/68文書・74/84配置／clean本適用 0/68文書・0/84配置 維持**（残8文書・10配置は承認後へ移行・直接入力準備済み） | `#1636`/`#1641`（承認提示）、`#1614`（`786d6d51`: Wave A 6文書8配置＋Wave B 2文書2配置）、`#1574`/`#1639`、`#1619`（`5f50acca`） |\n"
        "| **非収録21件（実表示8/29・実切替0/21維持）** | **承認提示 1/1件・切替直後即適用入力 21/21件（42 EN/JA表示）準備済み** | `#1637`（承認提示）、`#1621`（`ee8d9a3a`）、`#1625`（`e1be9660`） |\n"
        "| **公開直後 外部検証（0/1）承認提示** | **承認提示 1/1件 完了**（3段階・15項目、約40〜65分） | `#1629`/`#1642`（`1c8910f6`）、参照 `#1494`/`#1507`/`#1519` |\n"
        "| **SEO外部施策6件（0/6）承認提示** | **承認提示 1/1件 完了**（1→6順、約75〜115分） | `#1627`/`#1645`（`3736d02a`）、参照 `#1419`/`#1508` |\n"
        "| **上流連絡79件（承認0/79・実送信0/79）承認提示** | **承認提示 1/1件 完了**（送信可24・defer1・watch6・hold48） | `#1418`/`#1643`（`460f6eca`）、参照 `#1092` |",
    ),
    (
        "※`52199960358` の SHA-256 は未署名・未公開の候補値のため、公開ドキュメント（60/68維持）への正式投入は行わず、正式Release公開後の真正値で確定します。",
        "※`52199960358` の SHA-256 は未署名・未公開の候補値のため、公開ドキュメント（60/68維持）への正式投入は行わず、正式Release公開後の真正値で確定します。\n"
        "※追補（候補側進捗）: `pgextwin/catalog-clean-candidate` では合成296枠E2E接続コード（PR `#1644`）が候補HEAD `52de6c9` へ適用済み（Windows workflow接続処理中）ですが、**CLI本番動作は `0/6` のまま不変**です。",
    ),
    (
        "- **承認後の実行順（ゲート厳守）**:\n"
        "  1. **G1 exact target 最終確認**（`0/1 → 1/1`）\n"
        "  2. **Phase B 正式切替**（`0/2 → 2/2`）＋ 正式Release公開 ＋ **Wave A 6文書8配置適用**（`#1614`: 60/68 → 66/68）＋ **非収録21件適用**（`#1625`: 8/29 → 29/29）\n"
        "  3. **公開直後 外部検証**（`0/1 → 1/1`、`#1629` 3段階・15項目 `S1-1`〜`S3-5` 全PASS）\n"
        "  4. **SEO外部施策6件**（`0/6 → 6/6`、`#1627` 1→6順）＋ `SEO-3` GA4実測定IDで **Wave B 2文書2配置適用**（`#1614`: 66/68 → 68/68・84/84）\n"
        "  5. **上流連絡79件**（`#1418`、送信可24件から段階実施・ペース制限厳守）",
        "- **承認前の残工程（1工程のみ）**: **G1 exact target 最終確認**（`0/1`・未供給入力17件：一括判断16件・実行時観測1件・事前実測可能0件）\n"
        "- **一括承認後の実行順（2026-12-28 10:14 JST 正本順・ゲート厳守）**:\n"
        "  1. **Phase B 実切替**（`0/2 → 2/2`リポ、`#1574`/`#1639`）\n"
        "  2. **`registry/current.json` 真正生成**（`0/1 → 1/1`、`#1632`）\n"
        "  3. **真正署名feed・実asset**（`0/1 → 1/1`、`#1633`）\n"
        "  4. **CLI本番動作 6件**（`0/6 → 6/6`、`#1634`: `list` / `download` / `verify` / `install` / 固定feed URL・署名検証 / Windows E2E・切り戻し 各`0/1`）\n"
        "  5. **公開ドキュメント候補適用（60/68文書・74/84配置）→ clean本適用（0/68文書・0/84配置）**（`#1636`/`#1641`・`#1614`: 残8文書10配置は真正値待ち、切替時 Wave A `66/68・82/84`、GA4発行後 Wave B `68/68・84/84`）\n"
        "  6. **非収録実表示 8/29件（実ページ切替 0/21 → 21/21、計29/29）**（`#1637`・`#1625`）\n"
        "  7. **公開直後 外部検証**（`0/1 → 1/1`、`#1629`/`#1642`: 3段階・15項目 `S1-1`〜`S3-5` 全PASS）\n"
        "  8. **SEO外部施策 6件**（`0/6 → 6/6`、`#1627`/`#1645`: 1→6順）＋ `SEO-3` GA4実測定IDで **Wave B 2文書・2配置適用**（`68/68・84/84`完了）\n"
        "  9. **上流連絡 79件**（承認 `0/79` → 実送信 `0/79`、`#1418`/`#1643`: 送信可24件から段階実施・ペース制限厳守）",
    ),
    (
        "- [ ] **G1 一括承認**: 上記の到達状況・3 Run成功・承認後実行順（1→5）を確認し、一括承認項目16件および次段（Phase B 切替）への移行を承認する。",
        "- [ ] **G1 一括承認**: 上記の到達状況・3 Run成功・承認後実行順（1→9、2026-12-28 10:14 JST 正本順）を確認し、一括承認項目16件および次段（Phase B 切替）への移行を承認する。",
    ),
]


def transform_content(original: str) -> str:
    updated = original
    for idx, (old, new) in enumerate(REPLACEMENTS, start=1):
        count = updated.count(old)
        if count != 1:
            raise ValueError(
                f"Replacement #{idx} expected exactly 1 match, found {count}"
            )
        updated = updated.replace(old, new, 1)
    return updated


def build_unified_diff(original: str, updated: str) -> str:
    orig_lines = original.splitlines(keepends=True)
    upd_lines = updated.splitlines(keepends=True)
    diff_lines = list(
        difflib.unified_diff(
            orig_lines,
            upd_lines,
            fromfile=f"a/{TARGET_REL_PATH}",
            tofile=f"b/{TARGET_REL_PATH}",
            n=3,
        )
    )
    return "".join(diff_lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apply, check, or emit unified diff for PR #1630 canonical order & pack-chain fix."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to original G1-BATCH-APPROVAL-FINAL-ONEPAGER.md from PR #1630.",
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--emit-patch",
        type=Path,
        help="Write unified diff patch to this path.",
    )
    mode.add_argument(
        "--check",
        type=Path,
        help="Verify that the existing patch file matches deterministic output.",
    )
    mode.add_argument(
        "--write-target",
        type=Path,
        help="Write transformed markdown directly to this output path.",
    )
    args = parser.parse_args(argv)

    original = args.source.read_text(encoding="utf-8")
    updated = transform_content(original)
    patch_text = build_unified_diff(original, updated)

    if args.emit_patch is not None:
        args.emit_patch.write_text(patch_text, encoding="utf-8")
        print(f"Wrote patch: {args.emit_patch} ({len(patch_text.splitlines())} lines)")
        return 0

    if args.check is not None:
        existing = args.check.read_text(encoding="utf-8")
        if existing != patch_text:
            print("ERROR: Patch file does not match deterministic output.", file=sys.stderr)
            return 1
        print(f"OK: {args.check} matches deterministic output ({len(REPLACEMENTS)} edits).")
        return 0

    if args.write_target is not None:
        args.write_target.write_text(updated, encoding="utf-8")
        print(f"Wrote updated markdown: {args.write_target}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
