# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `theory/pg-semver`（`semver` v0.43.0）

## 概要・分子変化
- **対象拡張**: `semver` v0.43.0（`theory/pg-semver`）
- **対象行IDの位置づけ**:
  - PR `#610`（`unified-outreach-public-safe-worksheet.json`）および PR `#832`（`publicExistingWatchThreadsFromPr610`）に公開一次証拠として掲載されている既存公開スレッド4件のうち最後の未準備1件（`https://github.com/theory/pg-semver/pull/82`）を対象とします。
  - `#610` の `rowWorksheet` では `PERMISSION-01..54` のうち `priorWatchOnly=true` が6行、そのうち `publicReferenceAvailableInPrivateMaster=true` がちょうど4行（**`PERMISSION-05`, `PERMISSION-34`, `PERMISSION-43`, `PERMISSION-45`**）です。
  - したがって本件は公開証拠により `{PERMISSION-05, PERMISSION-34, PERMISSION-43, PERMISSION-45}` のいずれか1行に対応し、dot 担当の PR `#960`（`PERMISSION-31`・非ウォッチ行）および PR `#963`（`PERMISSION-47`・非ウォッチ行）、既準備の PR `#961`（`adunstan/file_text_array_fdw#6`）・PR `#962`（`EnterpriseDB/sslutils#25`）・PR `#964`（`pgroonga/pgroonga#1078`）、ならびに既存の `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）とは完全に非重複です（本PRにより `#610` 公開監視スレッド4件は 4/4 件すべて準備完了となります）。
  - **未確認事項の明示**: 4行のうち厳密にどの行番号か（1対1の行ID対応）はオーナーのローカル私的マスタのみに保持されており、本PRでは推測・捏造・転記を行わず `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` として明示します。
- **分子変化**:
  - 既オープン PR `#960`（`25/79 → 26/79`）・`#961`（`26/79 → 27/79`）・`#962`（`27/79 → 28/79`）・`#963`（`28/79 → 29/79`）・`#964`（`29/79 → 30/79`）を含めた合算: **`30/79 → 31/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/theory/pg-semver`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`, `pushed_at: 2026-11-09T16:59:51Z`）
- **対象バージョン**: `v0.43.0`（`META.json` `"name": "semver"`, `"version": "0.43.0"`, `"license": "postgresql"`、タグ `v0.43.0`、ルート `LICENSE` ファイル存在、GitHub SPDX 自動検出は `NOASSERTION`）
- **公式連絡経路**:
  - バグトラッカー: `https://github.com/theory/pg-semver/issues/`（`META.json` の `resources.bugtracker.web` に明記。個人メールアドレスは `#610` 規約に従い公開stagingへ転載しない）
  - 既存監視スレッド: `https://github.com/theory/pg-semver/pull/82`（`Add v2 textual storage format (semver2) with legacy v1 compatibility`、2026-10-30T19:49:32Z 作成、状態 `open`、`draft: false`、`locked: false`、`updated_at: 2026-12-13T17:24:43Z`、`mergeable_state: unstable`、コメント 1 件）
  - **メンテナ一次コメント（`theory`、2026-10-31T13:41:20Z）**:
    - セキュリティ修正の大半が既に本体へ取り込まれているためリベースが必要である点、および `varlena` 化が本当に必要かについて設計上の疑問を提示（`https://github.com/theory/pg-semver/pull/82#issuecomment-6544123641`）。

## 対応方針・上流確認コメント下書き（英語・未送信・承認待ち）
- **現在の姿勢**: `WATCH_UPSTREAM_PR_82_STORAGE_FORMAT_DIRECTION`
  - PR `#82` はオンディスクバイナリ表現（`semver1` / `semver2`）の変更を伴う設計議論中のため、オーナーの個別承認なしに外部コメントを送信せず経過監視を基本とする。
  - パッケージ配布基準（`v0.43.0` 継続か `semver2` 取り込み予定か）および公式リリース方針を上流へ確認する必要が生じた場合のみ、オーナー承認のうえで既存PR `#82` または新規Issue（`https://github.com/theory/pg-semver/issues/`）へ下記コメントを投稿する。
- **投稿先（案）**: 既存PR `https://github.com/theory/pg-semver/pull/82` へのコメント（または必要に応じて公式 Issues `https://github.com/theory/pg-semver/issues/`）
- **件名メモ**: `Packaging watch check-in on PR #82: semver2 storage format direction vs. v0.43.0 baseline`

```text
Hi @theory,

We maintain `pgextwin`, a catalog of pre-built Windows binaries for PostgreSQL extensions, and we are tracking `semver` (currently `v0.43.0`).

Before we finalize our packaging baseline, we wanted to check in briefly on PR #82 (`semver2` on-disk format): is `v0.43.0` (the existing `v1` storage layout) expected to remain the stable baseline for the foreseeable future, or is a storage-format revision planned for an upcoming release?

There is no rush at all—we simply want to make sure our Windows builds stay aligned with upstream's direction and avoid any on-disk compatibility surprises for users.

Thank you for maintaining `pg-semver`.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/theory/pg-semver
- https://github.com/theory/pg-semver/pull/82
- https://github.com/theory/pg-semver/pull/82#issuecomment-6544123641
- https://github.com/theory/pg-semver/issues
- https://github.com/theory/pg-semver/blob/main/META.json
- https://github.com/theory/pg-semver/blob/main/LICENSE
- https://github.com/theory/pg-semver/blob/main/semver.control
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ上の行番号確定**: オーナーのローカル私的マスタ側で `PERMISSION-05` / `PERMISSION-34` / `PERMISSION-43` / `PERMISSION-45` のいずれに該当するかを照合確認すること（公開stagingへは転記しない）。
2. **送信直前の最新スレッド確認**: 投稿前に `theory/pg-semver#82` の状態（マージ／クローズ／新規レビューコメント）および `v0.43.0` より新しいタグ・リリースの有無を再確認すること。
3. **投稿先の選択**: 既存PR `#82` へのコメントで確認するか、設計議論を妨げないよう静観を継続するかはオーナー判断とする（私的マスタ側の固有確認事項がある場合はオーナーのローカル環境でのみ補完し、公開stagingへ転記しない）。
4. **明示的承認ゲート**: オーナーの個別承認なしにコメント投稿・Issue作成・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-30-to-31-pg-semver-v1/test_pg_semver_delta.py
```
