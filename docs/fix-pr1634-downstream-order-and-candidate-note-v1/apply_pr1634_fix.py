#!/usr/bin/env python3
"""Deterministic patcher & verifier for PR #1634 downstream order & candidate note fix (#8).

Aligns PR #1634 (docs/cli-production-6-owner-approval-pack-v1/CLI-PRODUCTION-6-OWNER-APPROVAL-ONEPAGER.md)
with the 2026-12-28 10:14 JST canonical post-approval sequence so downstream handoff and fail-closed
halt gates explicitly connect to immediate next stages (#1636/#1641 public docs Wave A and #1637/#1648
non-included live display) before external verification (#1629/#1642) and SEO (#1627/#1645), and adds
the candidate-side PR #1644 (HEAD 52de6c9) note while keeping CLI production at 0/6.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TARGET_REL_PATH = (
    "docs/cli-production-6-owner-approval-pack-v1/"
    "CLI-PRODUCTION-6-OWNER-APPROVAL-ONEPAGER.md"
)

REPLACEMENTS: list[tuple[str, str]] = [
    (
        "- **下流への接続**: 本6件の全PASS（`6/6`）が、公開直後 外部検証（`#1629`、とくに `S3-1`〜`S3-5`）および SEO 外部施策6件（`#1627`: winget / Scoop 提出）へ進むための実動作根拠になります。",
        "- **下流への接続（2026-12-28 10:14 JST 正本順）**: 本6件の全PASS（`6/6`）が、直後の **公開ドキュメント候補適用（60/68文書・74/84配置）→ clean本適用 Wave A（`#1636`/`#1641`、66/68・82/84）**、**非収録実表示 8/29→29/29（`#1637`/`#1648`）**、**公開直後 外部検証（`#1629`/`#1642`、とくに `S3-1`〜`S3-5`）**、および **SEO 外部施策6件（`#1627`/`#1645`: winget / Scoop 提出）** へ進むための実動作根拠になります。",
    ),
    (
        "以下のいずれか1件でも発生した場合、**即時中止**し、後続の外部検証完了宣言・winget/Scoop提出・告知へ進みません:",
        "以下のいずれか1件でも発生した場合、**即時中止**し、後続の公開ドキュメント clean本適用（`#1636`/`#1641`）・非収録切替（`#1637`/`#1648`）・外部検証完了宣言・winget/Scoop提出・告知へ進みません:",
    ),
    (
        "- [ ] **フェイルクローズ承認**: 6件のうち1件でも不合格が出た場合は即停止し、原因解消と再PASSまで winget / Scoop / 告知へ進まない。",
        "- [ ] **フェイルクローズ承認**: 6件のうち1件でも不合格が出た場合は即停止し、原因解消と再PASSまで公開ドキュメント clean本適用・非収録切替・外部検証・winget / Scoop / 告知へ進まない。",
    ),
    (
        "- **候補CI成功実績**: `pgextwin/catalog-clean-candidate` Run `52199960358`（候補ビルド）、Run `52199992931`（Windows契約フィクスチャ、HEAD `cb69dec7`、`success`）",
        "- **候補CI成功実績**: `pgextwin/catalog-clean-candidate` Run `52199960358`（候補ビルド）、Run `52199992931`（Windows契約フィクスチャ、HEAD `cb69dec7`、`success`）。追補: 合成296枠E2E接続コード（PR `#1644`）は候補HEAD `52de6c9` へ適用済み（CLI本番動作は `0/6` のまま維持）",
    ),
    (
        "- **後続 公開直後外部検証・SEO承認提示**: PR `#1629`（`1c8910f6`）、PR `#1627`（`3736d02a`）、PR `#1630`（`318c71a4`）",
        "- **後続・連動承認提示パック（2026-12-28 10:14 JST 正本順）**: `#1636`/`#1641`（公開ドキュメント68文書・直後工程）、`#1637`/`#1648`（非収録29/29）、`#1629`/`#1642`（外部検証）、`#1627`/`#1645`（SEO 6件）、`#1630`/`#1647`（G1最終統合）",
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
        description="Apply, check, or emit unified diff for PR #1634 downstream order & candidate note fix."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to original CLI-PRODUCTION-6-OWNER-APPROVAL-ONEPAGER.md from PR #1634.",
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
