# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `pgpartman/pg_partman`（`pg_partman` v5.5.1）

## 概要・分子変化
- **対象拡張**: `pg_partman` v5.5.1（`pgpartman/pg_partman`、Windows x64 / PostgreSQL 15–19、SQL + オプション BGW `pg_partman_bgw.dll`）
- **対象行IDの位置づけ**:
  - 公開リポジトリ `pgextwin/build`（`extensions/pg_partman/extension.json`）に収録されている配布対象拡張 `pg_partman` v5.5.1 について、公開一次資料のみに基づき非公式 Windows x64 パッケージ（SQL + オプション BGW DLL）再配布の事前確認・配慮連絡資料を整備したものです。
  - 本拡張は `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）、`#610` の公開監視スレッド4件（`#961`/`#962`/`#964`/`#967`）、および `#969`（`pldebugger#44`）・`#971`（`hypopg` v1.4.6）・`#972`（`pg_cron` v1.6.8）のいずれにも含まれていません。
  - **未確認事項の明示**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、あるいは79件母集団外の公開別枠（補足の上流連絡準備）として扱うかは公開一次資料のみでは特定できないため、推測・捏造・転記を行わず `exactRowIdStatus: UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（仮識別子 `UPSTREAM-PUBLIC-CATALOG-PG-PARTMAN-5-5-1`）として明示します。
- **分子変化**:
  - 既オープン PR `#960`〜`#964`・`#966`〜`#972` を含めた合算: **`37/79 → 38/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/pgpartman/pg_partman`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: true`, `default_branch: development`, `pushed_at: 2026-11-17T22:03:56Z`）
- **対象バージョン・最新リリース**: `v5.5.1`（公開日時 `2026-11-17T22:03:56Z`、`https://github.com/pgpartman/pg_partman/releases/tag/v5.5.1`、`pgextwin/build` 参照コミット `e0a6c384a6c77846d2560f9251089339c9637814`）
- **公式連絡経路**:
  - 第一候補（質問・事前相談向け）: `https://github.com/pgpartman/pg_partman/discussions`（`has_discussions: true`）
  - 代替経路: `https://github.com/pgpartman/pg_partman/issues`（`has_issues: true`）
  - 個人メールアドレスは公開stagingへ転載しない。
- **ライセンス・同梱方針の現状**:
  - リポジトリルートに `LICENSE.txt`（PostgreSQL License）が存在する（GitHub API 自動検出は `NOASSERTION`）。
  - `pgextwin/build/extensions/pg_partman/extension.json` では、上流 `LICENSE.txt`（パッケージ内 `LICENSE`）・`UPSTREAM-README.md`・`PGEXTWIN-README.md` の同梱、および上流リポジトリ・リファレンス・コミット表記を定義済み。

## 上流連絡下書き（英語・未送信・承認待ち）
- **投稿先（案）**: `https://github.com/pgpartman/pg_partman/discussions`（新規Discussion — 送信前に既存の Windows バイナリ関連スレッド有無を必ず確認すること）
- **件名（案）**: `Question regarding unofficial Windows x64 package redistribution for pg_partman (v5.5.1)`

```text
Hello pg_partman maintainers,

Thank you for maintaining `pg_partman` (https://github.com/pgpartman/pg_partman).

We are preparing unofficial Windows x64 packages for PostgreSQL 15–19 extensions under the `pgextwin` project (https://pgextwin.github.io/catalog/ , https://github.com/pgextwin/catalog), targeting `pg_partman` v5.5.1 (SQL extension files plus the optional MSVC-built `pg_partman_bgw.dll` background worker).

Our packages include the upstream `LICENSE.txt` (PostgreSQL License), `UPSTREAM-README.md`, source repository and exact commit attribution, and a clear notice stating that the packages are unofficial third-party Windows builds and not official pg_partman releases.

Before distributing any Windows package for `pg_partman`, we wanted to check whether redistributing unofficial Windows x64 builds with full upstream license/copyright attribution and source links is acceptable to you, and whether you have any naming, disclaimer, or packaging requirements we should follow.

We will not publish or distribute builds for `pg_partman` without respecting your decision.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/pgpartman/pg_partman
- https://github.com/pgpartman/pg_partman/releases/tag/v5.5.1
- https://github.com/pgpartman/pg_partman/discussions
- https://github.com/pgpartman/pg_partman/issues
- https://github.com/pgpartman/pg_partman/blob/development/LICENSE.txt
- https://github.com/pgpartman/pg_partman/blob/development/META.json
- https://github.com/pgpartman/pg_partman/blob/development/pg_partman.control
- https://github.com/pgextwin/build/blob/main/extensions/pg_partman/extension.json
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ照合・区分確定**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、母集団外の補足公開連絡として計上するかを確認すること（公開stagingへは私的マスタ情報を転記しない）。
2. **送信直前の重複スレッド確認**: `https://github.com/pgpartman/pg_partman/discussions` および `issues` にて既存の Windows パッケージ配布／連絡スレッドがないことを投稿直前に再確認すること。
3. **公開カタログURL確認**: 連絡文中で `https://pgextwin.github.io/catalog/` を参照する前に、正式公開・HTTP 200 応答を確認すること。
4. **明示的承認ゲート**: オーナーの個別承認なしにDiscussion投稿・Issue作成・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-37-to-38-pg-partman-v1/test_pg_partman_delta.py
```
