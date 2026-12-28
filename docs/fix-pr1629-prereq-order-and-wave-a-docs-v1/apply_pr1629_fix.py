#!/usr/bin/env python3
"""Deterministic patcher & verifier for PR #1629 prerequisite order & Wave A doc-count fix (#3).

Fixes the execution-order and Wave A/B document-count contradictions in PR #1629
(docs/external-verification-owner-approval-presentation-pack-v1/EXTERNAL-VERIFICATION-OWNER-APPROVAL-ONEPAGER.md)
against the 2026-12-28 10:14 JST canonical post-approval sequence (G1 #1630).
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TARGET_REL_PATH = (
    "docs/external-verification-owner-approval-presentation-pack-v1/"
    "EXTERNAL-VERIFICATION-OWNER-APPROVAL-ONEPAGER.md"
)

REPLACEMENTS: list[tuple[str, str]] = [
    (
        "※本資料は、**Phase B 正式切替（2/2）の完了直後**、SEO外部施策6件（`#1627`）・公開告知・上流連絡79件（`#1418`）へ進む前に実施する「公開直後 外部検証（3段階・全15項目 `S1-1`〜`S3-5`）」のオーナー承認判断用1枚物です。実検証・外部登録・送信・公開・マージは一切行っていません。",
        "※本資料は、2026-12-28 10:14 JST 正本順の前提工程（**Phase B 正式切替 `#1574`/`#1639` → `registry/current.json` 真正生成 `#1632` → 真正署名feed・実asset `#1633` → CLI本番動作6件 `#1634` → 公開ドキュメント Wave A clean本適用 `#1636`/`#1641` → 非収録実表示29/29 `#1637`**）完了後、SEO外部施策6件（`#1627`）・公開告知・上流連絡79件（`#1418`）へ進む前に実施する「公開直後 外部検証（3段階・全15項目 `S1-1`〜`S3-5`）」のオーナー承認判断用1枚物です。実検証・外部登録・送信・公開・マージは一切行っていません。",
    ),
    (
        "- **開始条件**: Phase B 正式切替（`2/2`）および公開GitHub Pages / Releaseデプロイ完了後。",
        "- **開始条件（2026-12-28 10:14 JST 正本順）**: Phase B 正式切替（`2/2`・`#1574`/`#1639`）、`registry/current.json` 真正生成（`1/1`・`#1632`）、真正署名feed・実asset（`1/1`・`#1633`）、CLI本番動作6件（`6/6`・`#1634`）、公開ドキュメント Wave A clean本適用（`66/68文書・82/84配置`・`#1636`/`#1641`）、および非収録実表示切替（`29/29`・`#1637`）の完了後。",
    ),
    (
        "| **1** | **未ログイン site／README 確認**（`S1-1`〜`S1-5`） | 約10〜15分 | シークレットブラウザ＋匿名 `curl` でEN/JAトップ・68文書84配置・非収録29/29件・README/SECURITY/SUPPORTを確認し、未置換トークン・個人メールを機械スキャン | 全対象 HTTP 200／404リンク `0` 件／旧リポ名（`-dev`/`-staging`/`-clean-candidate`）参照 `0` 件／非収録EN・JAとも `29/29` 件／未置換 `{{...}}` `0` 件／個人メール・`mailto:` `0` 件 | UTCタイムスタンプ付きHTTPログ、EN/JAスクリーンショット、リンク検査サマリ、スキャナ終了コード `0` ログ |",
        "| **1** | **未ログイン site／README 確認**（`S1-1`〜`S1-5`） | 約10〜15分 | シークレットブラウザ＋匿名 `curl` でEN/JAトップ・Wave A 完了済み66文書82配置（残Wave B 2文書2配置 `privacy` EN/JA は `SEO-3` の実 `GA_ID` 発行後に本適用）・非収録29/29件・README/SECURITY/SUPPORTを確認し、未置換トークン・個人メールを機械スキャン | 全対象 HTTP 200／404リンク `0` 件／旧リポ名（`-dev`/`-staging`/`-clean-candidate`）参照 `0` 件／非収録EN・JAとも `29/29` 件／未置換 `{{...}}` `0` 件／個人メール・`mailto:` `0` 件 | UTCタイムスタンプ付きHTTPログ、EN/JAスクリーンショット、リンク検査サマリ、スキャナ終了コード `0` ログ |",
    ),
    (
        "- [ ] **範囲承認**: Phase B 正式切替（`2/2`）直後に、上記3段階・全15項目（`S1-1`〜`S3-5`）を外部検証として実施する。",
        "- [ ] **範囲承認**: 前提6工程（`#1574`/`#1639`・`#1632`・`#1633`・`#1634`・`#1636`/`#1641` Wave A・`#1637`）の完了後に、上記3段階・全15項目（`S1-1`〜`S3-5`）を外部検証として実施する。",
    ),
    (
        "- **後続 SEO 6件 オーナー承認提示パック**: PR `#1627`（`3736d02a66`）",
        "- **後続 SEO 6件 オーナー承認提示パック**: PR `#1627`（`3736d02a66`）\n- **連動承認提示パック（2026-12-28 10:14 JST 正本順）**: `#1630`（G1最終統合）、`#1574`/`#1639`（Phase B）、`#1632`（registry）、`#1633`（真正署名feed）、`#1634`（CLI本番動作6件）、`#1636`/`#1641`（公開ドキュメント68文書・Wave A/B）、`#1637`（非収録実表示29/29）",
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
        description="Apply, check, or emit unified diff for PR #1629 ordering & Wave A fix."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to original EXTERNAL-VERIFICATION-OWNER-APPROVAL-ONEPAGER.md from PR #1629.",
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
