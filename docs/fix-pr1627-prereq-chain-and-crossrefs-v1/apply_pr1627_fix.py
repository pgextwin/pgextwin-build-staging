#!/usr/bin/env python3
"""Deterministic patcher & verifier for PR #1627 prerequisite chain & cross-reference fix (#5).

Updates PR #1627 (docs/seo-6-owner-approval-presentation-pack-v1/SEO-6-OWNER-APPROVAL-ONEPAGER.md)
so its prerequisites, Wave B downstream links, and reference section align with the
2026-12-28 10:14 JST canonical post-approval sequence (#1630, #1574/#1639, #1632, #1633,
#1634, #1636/#1641, #1637, #1629/#1642, #1418/#1643).
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TARGET_REL_PATH = (
    "docs/seo-6-owner-approval-presentation-pack-v1/"
    "SEO-6-OWNER-APPROVAL-ONEPAGER.md"
)

REPLACEMENTS: list[tuple[str, str]] = [
    (
        "※本資料は**公開後（Phase B 正式切替 2/2 および公開直後検証 `#1507` 全件 PASS 後）**に実施する外部登録6施策の判断材料です。正式公開前の登録・提出は一切行いません。",
        "※本資料は**2026-12-28 10:14 JST 正本順の前提7工程（Phase B 正式切替 `#1574`/`#1639` → `registry` `#1632` → 真正署名feed `#1633` → CLI本番動作6件 `#1634` → 公開ドキュメント Wave A `#1636`/`#1641` → 非収録29/29 `#1637` → 公開直後 外部検証 `#1629`/`#1642`・`#1507` 全件 PASS）完了後**に実施する外部登録6施策の判断材料です。正式公開前の登録・提出は一切行いません。",
    ),
    (
        "- **下流への接続**: `SEO-1`〜`SEO-6` の完了（`6/6`）により、公開ドキュメント残2文書・2配置（Wave B `#1614` の `GA_ID` 反映）が完了し、さらに上流連絡79件（`#1418`）の前提ゲート「SEO 6/6完了」が揃います。",
        "- **下流への接続**: `SEO-1`〜`SEO-6` の完了（`6/6`）により、公開ドキュメント残2文書・2配置（Wave B `#1614`・`#1636`/`#1641` の `GA_ID` 反映、`66/68・82/84 → 68/68・84/84`）が完了し、さらに上流連絡79件（`#1418`/`#1643`）の前提ゲート「SEO 6/6完了」が揃います。",
    ),
    (
        "| **4** | **winget** | GitHub（＋Windows実機） | 公開済みCLI 1.0の版・URL・SHA-256で3 YAMLを作成 → Windows実機で `wingetcreate` / `winget validate` → `microsoft/winget-pkgs` へフォーク＆PR提出 | 約20〜30分（＋レビュー待ち） | 正式公開CLI 1.0の匿名HTTP 200・SHA-256一致確認済み（`#1507`） |",
        "| **4** | **winget** | GitHub（＋Windows実機） | 公開済みCLI 1.0の版・URL・SHA-256で3 YAMLを作成 → Windows実機で `wingetcreate` / `winget validate` → `microsoft/winget-pkgs` へフォーク＆PR提出 | 約20〜30分（＋レビュー待ち） | CLI本番動作6件（`#1634`）および外部検証（`#1629`/`#1642`・`#1507`）で正式公開CLI 1.0の匿名HTTP 200・SHA-256一致確認済み |",
    ),
    (
        "3. **一括承認と順序厳守**: 正式公開（Phase B `2/2`）および公開直後検証（`#1507`）PASS 後に、上記 **1 → 6 の順**で実施開始してよいか（`[ ] 一括承認 / [ ] 個別判断`）。",
        "3. **一括承認と順序厳守**: 前提7工程（`#1574`/`#1639`〜`#1637`）および公開直後 外部検証（`#1629`/`#1642`・`#1507`）全件 PASS 後に、上記 **1 → 6 の順**で実施開始してよいか（`[ ] 一括承認 / [ ] 個別判断`）。",
    ),
    (
        "- **上流連絡79件オーナー承認提示パック（既存・重複回避）**: PR `#1418`（`460f6ecaf6b8c32b26138cff6d72290b5f67b07d`）",
        "- **上流連絡79件オーナー承認提示パック（既存・重複回避）**: PR `#1418`（`460f6ecaf6b8c32b26138cff6d72290b5f67b07d`、前提鎖整合パッチ `#1643` / `f7aa66c448f8a49c47d85bd45ae936eed990b44e`）\n- **連動承認提示パック（2026-12-28 10:14 JST 正本順）**: `#1630`（G1最終統合）、`#1574`/`#1639`（Phase B）、`#1632`（registry）、`#1633`（真正署名feed）、`#1634`（CLI本番動作6件）、`#1636`/`#1641`（公開ドキュメント68文書・Wave A/B）、`#1637`（非収録29/29）、`#1629`/`#1642`（外部検証 `1/1`・直前前提）",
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
        description="Apply, check, or emit unified diff for PR #1627 prerequisite chain & cross-ref fix."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to original SEO-6-OWNER-APPROVAL-ONEPAGER.md from PR #1627.",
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
