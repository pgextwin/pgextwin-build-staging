# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `citusdata/pg_cron`（`pg_cron` v1.6.8）

## 概要・分子変化
- **対象拡張**: `pg_cron` v1.6.8（SQL `default_version = 1.6`、`citusdata/pg_cron`、Windows x64 / PostgreSQL 15–19）
- **対象行IDの位置づけ**:
  - 公開リポジトリ `pgextwin/build`（`extensions/pg_cron/extension.json`）に収録されている配布対象拡張 `pg_cron` v1.6.8 について、公開一次資料のみに基づき非公式 Windows x64 バイナリ再配布の事前確認・配慮連絡資料を整備したものです。
  - 本拡張は `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）、`#610` の公開監視スレッド4件（`#961`/`#962`/`#964`/`#967`）、および `#969`（`pldebugger#44`）・`#971`（`hypopg` v1.4.6）のいずれにも含まれていません（なお `#938` は停止済み HOLD-LIVE-01 NOTICE バッチであり上流連絡準備ではありません）。
  - **未確認事項の明示**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、あるいは79件母集団外の公開別枠（補足の上流連絡準備）として扱うかは公開一次資料のみでは特定できないため、推測・捏造・転記を行わず `exactRowIdStatus: UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（仮識別子 `UPSTREAM-PUBLIC-CATALOG-PG-CRON-1-6-8`）として明示します。
- **分子変化**:
  - 既オープン PR `#960`〜`#964`・`#966`〜`#971` を含めた合算: **`36/79 → 37/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/citusdata/pg_cron`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`, `pushed_at: 2026-09-08T14:39:13Z`）
- **対象バージョン・最新リリース**: `v1.6.8`（公開日時 `2026-09-08T14:39:42Z`、`https://github.com/citusdata/pg_cron/releases/tag/v1.6.8`、`pgextwin/build` 参照コミット `5cedfa472ccc83567aa23ec645925ed8489a7797`）
- **公式連絡経路**: `https://github.com/citusdata/pg_cron/issues`（`has_issues: true`、個人メールアドレスは公開stagingへ転載しない）
- **ライセンス・同梱方針の現状**:
  - リポジトリルートに `LICENSE` ファイルが存在し、GitHub API の SPDX 自動検出は **`PostgreSQL`**。
  - `pgextwin/build/extensions/pg_cron/extension.json` では、上流 `LICENSE`・`UPSTREAM-README.md` の同梱、および上流リポジトリ・リファレンス・コミット表記を定義済み。

## 上流連絡下書き（英語・未送信・承認待ち）
- **投稿先（案）**: `https://github.com/citusdata/pg_cron/issues`（新規Issue — 送信前に既存の Windows バイナリ関連Issue有無を必ず確認すること）
- **件名（案）**: `Question regarding unofficial Windows x64 binary redistribution for pg_cron (v1.6.8)`

```text
Hello pg_cron maintainers,

Thank you for maintaining `pg_cron` (https://github.com/citusdata/pg_cron).

We are preparing unofficial Windows x64 binaries for PostgreSQL 15–19 extensions under the `pgextwin` project (https://pgextwin.github.io/catalog/ , https://github.com/pgextwin/catalog), targeting `pg_cron` v1.6.8.

Our packages include the upstream `LICENSE` file (PostgreSQL License), `UPSTREAM-README.md`, source repository and exact commit attribution, and a clear notice stating that the builds are unofficial third-party Windows packages and not official Citus / pg_cron releases.

Before distributing any Windows binary package for `pg_cron`, we wanted to check whether redistributing unofficial Windows x64 builds with full upstream license/copyright attribution and source links is acceptable to you, and whether you have any naming, trademark, disclaimer, or packaging requirements we should follow.

We will not publish or distribute builds for `pg_cron` without respecting your decision.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/citusdata/pg_cron
- https://github.com/citusdata/pg_cron/releases/tag/v1.6.8
- https://github.com/citusdata/pg_cron/issues
- https://github.com/citusdata/pg_cron/blob/main/LICENSE
- https://github.com/citusdata/pg_cron/blob/main/META.json
- https://github.com/citusdata/pg_cron/blob/main/pg_cron.control
- https://github.com/pgextwin/build/blob/main/extensions/pg_cron/extension.json
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ照合・区分確定**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、母集団外の補足公開連絡として計上するかを確認すること（公開stagingへは私的マスタ情報を転記しない）。
2. **送信直前の重複Issue確認**: `https://github.com/citusdata/pg_cron/issues` にて既存の Windows バイナリ配布／連絡スレッドがないことを投稿直前に再確認すること。
3. **公開カタログURL確認**: 連絡文中で `https://pgextwin.github.io/catalog/` を参照する前に、正式公開・HTTP 200 応答を確認すること。
4. **明示的承認ゲート**: オーナーの個別承認なしにIssue作成・コメント投稿・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-36-to-37-pg-cron-v1/test_pg_cron_delta.py
```
