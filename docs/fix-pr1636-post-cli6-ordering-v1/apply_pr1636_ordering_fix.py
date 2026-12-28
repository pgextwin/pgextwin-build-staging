#!/usr/bin/env python3
"""Deterministic patcher & verifier for PR #1636 post-CLI-6 ordering contradiction fix (#2).

Fixes the execution-order contradiction in PR #1636
(docs/public-docs-68-owner-approval-pack-v1/PUBLIC-DOCS-68-OWNER-APPROVAL-ONEPAGER.md)
against the 2026-12-28 10:14 JST canonical post-approval sequence (G1 #1630).
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TARGET_REL_PATH = (
    "docs/public-docs-68-owner-approval-pack-v1/"
    "PUBLIC-DOCS-68-OWNER-APPROVAL-ONEPAGER.md"
)

REPLACEMENTS: list[tuple[str, str]] = [
    (
        "- **承認後に起きること**: Phase B 切替（`#1574`）および正式 Release・GA4 発行に連動して、候補適用済み60文書（＋4文書の正式 `CLI_SHA256` 差し替え）と残8文書（Wave A 6文書＋Wave B 2文書）を clean 本番リポジトリ（`build` / `catalog`）へ **0/68 → 68/68文書（84/84配置）** 本適用します。",
        "- **承認後に起きること（2026-12-28 10:14 JST 正本順）**: 一括承認後の `Phase B 切替（#1574／#1639）→ registry 真正生成（#1632）→ 真正署名 feed・実 asset（#1633）→ CLI 本番動作 6 件（#1634）` 完了後・clean 本適用の前に、候補適用済み60文書・74配置（＋4文書の正式 `CLI_SHA256` 差し替え）と残8文書・10配置（Wave A 6文書・8配置＋GA4発行後 Wave B 2文書・2配置）を clean 本番リポジトリ（`build` / `catalog`）へ **0/68 → 68/68文書（84/84配置）** 本適用します。",
    ),
    (
        "| **1** | **本適用フェーズ1（切替同時）** | 約10〜15分 | 候補適用済み60文書・74配置の本番反映＋4文書（`website-copy`/`install` EN/JA）の正式 `CLI_SHA256` 差し替え＋Wave A 6文書・8配置（`#1614`）適用 | **66/68文書・82/84配置** |",
        "| **1** | **本適用フェーズ1（CLI本番動作6件 #1634 完了後）** | 約10〜15分 | `CLI本番動作6件（#1634）` 完了後・clean本適用として、候補適用済み60文書・74配置の本番反映＋4文書（`website-copy`/`install` EN/JA）の正式 `CLI_SHA256` 差し替え＋Wave A 6文書・8配置（`#1614`）を適用 | **66/68文書・82/84配置** |",
    ),
    (
        "- [ ] **本適用承認**: 正式 Release・切替日・GA4 実測定IDの確定後に、フェーズ1（66/68）→ フェーズ2（68/68）の順で clean 本番リポジトリへ本適用してよい。",
        "- [ ] **本適用承認**: `CLI本番動作6件（#1634）` 完了および正式 Release・切替日・GA4 実測定IDの確定後に、フェーズ1（66/68・82/84）→ フェーズ2（68/68・84/84）の順で clean 本番リポジトリへ本適用してよい。",
    ),
    (
        "- **4文書 CLI_SHA256 整合確認・Phase B 承認サマリー**: PR `#1574`（`4c9bbda21dd853bfce0099b7a7ffbf3fdb2bbf2f`）",
        "- **4文書 CLI_SHA256 整合確認・Phase B 承認サマリー**: PR `#1574`（`4c9bbda21dd853bfce0099b7a7ffbf3fdb2bbf2f`、候補値最新化パッチ `#1639` / `55dda1731a06af50ee24ca6ac8e7f2a2ed0a5338`）",
    ),
    (
        "- **連動承認提示パック**: `#1627`（SEO 6件）、`#1629`（外部検証）、`#1630`（G1最終統合）",
        "- **連動承認提示パック（2026-12-28 10:14 JST 正本順）**: `#1630`（G1最終統合）、`#1632`（registry真正生成）、`#1633`（真正署名feed・実asset）、`#1634`（CLI本番動作6件・直前前提）、`#1637`（非収録実表示）、`#1629`（外部検証）、`#1627`（SEO 6件）",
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
        description="Apply, check, or emit unified diff for PR #1636 ordering fix."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to original PUBLIC-DOCS-68-OWNER-APPROVAL-ONEPAGER.md from PR #1636.",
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
        print(f"OK: {args.check} matches deterministic output ({len(REPLACEMENTS)} hunks/edits).")
        return 0

    if args.write_target is not None:
        args.write_target.write_text(updated, encoding="utf-8")
        print(f"Wrote updated markdown: {args.write_target}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
