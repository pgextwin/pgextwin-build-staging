#!/usr/bin/env python3
"""Deterministic patcher & verifier for PR #1637 post-docs canonical order fix (#7).

Fixes the execution-order contradiction in PR #1637
(docs/not-included-29-live-display-owner-approval-pack-v1/NOT-INCLUDED-29-LIVE-DISPLAY-OWNER-APPROVAL-ONEPAGER.md)
where applying the 21-item not-included patch was described as 'Phase B の index.json 切替と同時適用が必須'
instead of running at Step 6 of the 2026-12-28 10:14 JST canonical post-approval sequence
(after Phase B #1574/#1639, registry #1632, signed feed #1633, CLI 6/6 #1634, and public docs
Wave A #1636/#1641, and before external verification #1629/#1642), while preserving the sslutils
non-overlap guard.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TARGET_REL_PATH = (
    "docs/not-included-29-live-display-owner-approval-pack-v1/"
    "NOT-INCLUDED-29-LIVE-DISPLAY-OWNER-APPROVAL-ONEPAGER.md"
)

REPLACEMENTS: list[tuple[str, str]] = [
    (
        "| **切替順序制約（`sslutils`）** | 現行本番 `pgextwin/catalog:index.json` に `sslutils` が残存しているため、**Phase B の `index.json` 切替（`sslutils` 除外）と同時適用**が必須 | 他20件は現行 `index.json` と重複 `0` 件 |",
        "| **切替順序制約（`sslutils`・正本順）** | 現行本番 `pgextwin/catalog:index.json` に `sslutils` が残存しているため、Phase B（`#1574`/`#1639`）で `index.json` から `sslutils` 除外済みであること、かつ **2026-12-28 10:14 JST 正本順（`#1632`→`#1633`→`#1634`→`#1636`/`#1641` clean本適用 Wave A 完了後・`#1629`/`#1642` 外部検証前）** で適用することが必須 | 他20件は現行 `index.json` と重複 `0` 件 |",
    ),
    (
        "| **1** | **正本 JSON パッチ適用** | 約2分 | Phase B `index.json` 切替と同時に `site/data/not-included.json` へ `#1625` パッチを適用 | `git apply` 成功・`cli-unsupported` が `8 → 29` 件・`sslutils` 重複 `0` |",
        "| **1** | **正本 JSON パッチ適用** | 約2分 | 公開ドキュメント clean本適用 Wave A（`#1636`/`#1641`）完了後（Phase B で `index.json` から `sslutils` 除外済みの状態）に `site/data/not-included.json` へ `#1625` パッチを適用 | `git apply` 成功・`cli-unsupported` が `8 → 29` 件・`sslutils` 重複 `0` |",
    ),
    (
        "- [ ] **非収録21件の本番切替承認**: Phase B `index.json` 切替と同時に `#1625` パッチを適用し、4面を `8/29 → 29/29件` へ切り替えてよい。",
        "- [ ] **非収録21件の本番切替承認**: 2026-12-28 10:14 JST 正本順に従い、Phase B（`sslutils` 除外）→ `registry`（`#1632`）→ 署名feed（`#1633`）→ CLI本番6件（`#1634`）→ 公開ドキュメント clean本適用 Wave A（`#1636`/`#1641`）完了後に `#1625` パッチを適用し、4面を `8/29 → 29/29件` へ切り替えてよい。",
    ),
    (
        "- **(1) 公開ドキュメント68文書 承認提示（重複回避）**: PR `#1636`（`8d9b368927c479d72f4246d2f115961ea8fdc401`）",
        "- **(1) 公開ドキュメント68文書 承認提示（重複回避・直前前提）**: PR `#1636`（`8d9b368927c479d72f4246d2f115961ea8fdc401`、順序整合パッチ `#1641` / `df9debce8682303cd56bed9c3408785649ff096f`）",
    ),
    (
        "- **連動承認提示パック**: `#1629`（外部検証 `S1-3`）、`#1630`（G1最終統合）",
        "- **連動承認提示パック（2026-12-28 10:14 JST 正本順）**: `#1630`/`#1647`（G1最終統合）、`#1574`/`#1639`（Phase B）、`#1632`（registry）、`#1633`（署名feed）、`#1634`（CLI本番6件）、`#1636`/`#1641`（公開ドキュメント68文書）、`#1629`/`#1642`（外部検証 `S1-3`・直後工程）",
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
        description="Apply, check, or emit unified diff for PR #1637 post-docs canonical order fix."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to original NOT-INCLUDED-29-LIVE-DISPLAY-OWNER-APPROVAL-ONEPAGER.md from PR #1637.",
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
