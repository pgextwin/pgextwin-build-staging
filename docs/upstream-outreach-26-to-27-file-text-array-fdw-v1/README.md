# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `adunstan/file_text_array_fdw`（`file_textarray_fdw` v1.0.1）

## 概要・分子変化
- **対象拡張**: `file_textarray_fdw` v1.0.1（`adunstan/file_text_array_fdw`）
- **対象行IDの位置づけ**:
  - PR `#610`（`unified-outreach-public-safe-worksheet.json`）および PR `#832`（`publicExistingWatchThreadsFromPr610`）に公開一次証拠として掲載されている既存公開スレッド4件のうちの1件（`https://github.com/adunstan/file_text_array_fdw/issues/6`）を対象とします。
  - `#610` の `rowWorksheet` では `PERMISSION-01..54` のうち `priorWatchOnly=true` が6行、そのうち `publicReferenceAvailableInPrivateMaster=true` がちょうど4行（**`PERMISSION-05`, `PERMISSION-34`, `PERMISSION-43`, `PERMISSION-45`**）です。
  - したがって本件は公開証拠により `{PERMISSION-05, PERMISSION-34, PERMISSION-43, PERMISSION-45}` のいずれか1行に対応し、dot 担当の PR `#960`（`PERMISSION-31`、`priorWatchOnly=false`・非ウォッチ行）および既存の `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）とは完全に非重複です。
  - **未確認事項の明示**: 4行のうち厳密にどの行番号か（1対1の行ID対応）はオーナーのローカル私的マスタのみに保持されており、本PRでは推測・捏造・転記を行わず `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` として明示します。
- **分子変化**:
  - 並行オープン済み PR `#960`（`PERMISSION-31`: `25/79 → 26/79`）を含めた合算: **`26/79 → 27/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/adunstan/file_text_array_fdw`（`archived: false`, `disabled: false`, `has_issues: true`, `default_branch: master`, `pushed_at: 2026-07-04T12:39:42Z`）
- **公式連絡経路**: `https://github.com/adunstan/file_text_array_fdw/issues/6`
  - `META.json` の `resources.bugtracker.web` にて `https://github.com/adunstan/file_text_array_fdw/issues` が公式バグトラッカーとして明記されている（個人メールアドレスは `#610` 規約に従い公開stagingへ転載しない）
  - 既存Issue `#6`（`Please add a LICENSE file (PostgreSQL License)`、2026-11-19T07:39:14Z 作成、状態 `open`、**コメント 0 件** — 37日間返信なし）
- **ライセンス表記の現状**:
  - `META.json` は `"version": "1.0.1"`, `"license": "postgresql"` を宣言
  - リポジトリルートに `LICENSE` ファイルが存在しないため、GitHub API 上の `license` は `null` となっており、バイナリ再配布の前提であるリビジョン固定ライセンステキストが未整備

## 上流フォローアップ下書き（英語・未送信・承認待ち）
- **投稿先（案）**: 既存Issue `https://github.com/adunstan/file_text_array_fdw/issues/6` へのコメント（新規Issue重複作成はしない）
- **件名メモ**: `Follow-up on Issue #6: Adding a PostgreSQL License LICENSE file (PR offer)`

```text
Hi Andrew,

Following up gently on this issue from November 19.

We still have `file_textarray_fdw` (v1.0.1) on hold for Windows binary packaging solely because there is no `LICENSE` file in the repository root matching the `"license": "postgresql"` declaration in `META.json`.

If it would save you time, I would be happy to open a minimal pull request adding a standard PostgreSQL License `LICENSE` file (with no code changes) for your review. Please let me know if a PR would be helpful, or if you prefer to handle this directly when convenient.

Thank you again for maintaining `file_textarray_fdw`.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/adunstan/file_text_array_fdw
- https://github.com/adunstan/file_text_array_fdw/issues/6
- https://github.com/adunstan/file_text_array_fdw/blob/master/META.json
- https://github.com/adunstan/file_text_array_fdw/blob/master/file_textarray_fdw.control
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・送信前チェックリスト
1. **私的マスタ上の行番号確定**: オーナーのローカル私的マスタ側で `PERMISSION-05` / `PERMISSION-34` / `PERMISSION-43` / `PERMISSION-45` のいずれに該当するかを照合確認すること（公開stagingへは転記しない）。
2. **送信直前の最新スレッド確認**: 投稿前に `adunstan/file_text_array_fdw#6` に新規返信や `LICENSE` 追加コミットがないことを再確認すること。
3. **メンテナ希望の確認**: 最小PR（`LICENSE` 追加のみ）を受け入れるか、メンテナ自身の直接コミットを希望するか、対象ブランチ（`master` のみか `REL_15_STABLE..REL_19_STABLE` を含むか）は未確認。
4. **明示的承認ゲート**: オーナーの個別承認なしにコメント投稿・PR作成・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-26-to-27-file-text-array-fdw-v1/test_file_text_array_fdw_delta.py
```
