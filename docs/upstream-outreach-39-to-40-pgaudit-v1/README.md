# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `pgaudit/pgaudit`（`pgaudit` 1.7.2 / 16.2 / 17.2 / 18.1 / 19.0）

## 概要・分子変化
- **対象拡張**: `pgaudit`（`pgaudit/pgaudit`、Windows x64 / PostgreSQL 15–19、PG版別バージョン: PG15 `1.7.2`・PG16 `16.2`・PG17 `17.2`・PG18 `18.1`・PG19 `19.0`）
- **対象行IDの位置づけ**:
  - 公開リポジトリ `pgextwin/build`（`extensions/pgaudit/extension.json`）に収録されている配布対象拡張 `pgaudit` について、公開一次資料のみに基づき非公式 Windows x64 バイナリ再配布の事前確認・配慮連絡資料を整備したものです。
  - 本拡張は `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）、`#610` の公開監視スレッド4件（`#961`/`#962`/`#964`/`#967`）、および `#969`・`#971`・`#972`・`#973` のいずれにも含まれていません（なお `CONTRIBUTION-16` は別拡張 `pgaudit/set_user` であり、`pgaudit/pgaudit` とは別リポジトリです）。
  - **未確認事項の明示**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、あるいは79件母集団外の公開別枠（補足の上流連絡準備）として扱うかは公開一次資料のみでは特定できないため、推測・捏造・転記を行わず `exactRowIdStatus: UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（仮識別子 `UPSTREAM-PUBLIC-CATALOG-PGAUDIT-PG15-19`）として明示します。
- **分子変化**:
  - 既オープン PR `#960`〜`#964`・`#966`〜`#973` および並行オープンの dot 担当 `#974`（`PERMISSION-25`）を含めた合算: **`39/79 → 40/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/pgaudit/pgaudit`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: main`, `pushed_at: 2026-12-11T16:23:14Z`）
- **対象バージョン・最新リリース**:
  - PG15: `1.7.2`（commit `aa1b7f37869564fb3a51d281ebd5666da940dcd5`）
  - PG16: `16.2`（commit `25c56a8c778e63f320bb0ff813197dbb7a0eb8fa`）
  - PG17: `17.2`（commit `0ba8e31123ee511850c78ab678de7f7706ba79dd`）
  - PG18: `18.1`（commit `91b7db030d44c1b5585f851de1923eeec1b2d625`）
  - PG19: `19.0`（commit `ee057ae20ec67997746aa10771d696c6406d7270`、最新リリース `https://github.com/pgaudit/pgaudit/releases/tag/19.0`、2026-11-17 公開）
- **公式連絡経路**: `https://github.com/pgaudit/pgaudit/issues`（`has_issues: true`、個人メールアドレスは公開stagingへ転載しない）
- **ライセンス・同梱方針の現状**:
  - リポジトリルートに `LICENSE` ファイル（PostgreSQL License）が存在する（GitHub API 自動検出は `NOASSERTION`）。
  - `pgextwin/build/extensions/pgaudit/extension.json` では、上流 `LICENSE`・`UPSTREAM-README.md` の同梱および `This is an unofficial pgextwin Windows package built from the official pgAudit source.` の非公式明示を定義済み。

## 上流連絡下書き（英語・未送信・承認待ち）
- **投稿先（案）**: `https://github.com/pgaudit/pgaudit/issues`（新規Issue — 送信前に既存の Windows バイナリ関連Issue有無を必ず確認すること）
- **件名（案）**: `Question regarding unofficial Windows x64 binary redistribution for pgAudit (1.7.2 / 16.2 / 17.2 / 18.1 / 19.0)`

```text
Hello pgAudit maintainers,

Thank you for maintaining `pgAudit` (https://github.com/pgaudit/pgaudit).

We are preparing unofficial Windows x64 binaries for PostgreSQL 15–19 extensions under the `pgextwin` project (https://pgextwin.github.io/catalog/ , https://github.com/pgextwin/catalog), targeting `pgAudit` releases `1.7.2` (PG15), `16.2` (PG16), `17.2` (PG17), `18.1` (PG18), and `19.0` (PG19).

Our packages include the upstream `LICENSE` file (PostgreSQL License), `UPSTREAM-README.md`, source repository and exact commit attribution, and a clear notice stating that the builds are unofficial third-party Windows packages built from official pgAudit source and not official pgAudit releases.

Before distributing any Windows binary package for `pgAudit`, we wanted to check whether redistributing unofficial Windows x64 builds with full upstream license/copyright attribution and source links is acceptable to you, and whether you have any naming, disclaimer, or packaging requirements we should follow.

We will not publish or distribute builds for `pgAudit` without respecting your decision.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/pgaudit/pgaudit
- https://github.com/pgaudit/pgaudit/releases/tag/19.0
- https://github.com/pgaudit/pgaudit/issues
- https://github.com/pgaudit/pgaudit/blob/main/LICENSE
- https://github.com/pgaudit/pgaudit/blob/main/README.md
- https://github.com/pgaudit/pgaudit/blob/main/pgaudit.control
- https://github.com/pgextwin/build/blob/main/extensions/pgaudit/extension.json
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ照合・区分確定**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、母集団外の補足公開連絡として計上するかを確認すること（公開stagingへは私的マスタ情報を転記しない）。
2. **送信直前の重複Issue確認**: `https://github.com/pgaudit/pgaudit/issues` にて既存の Windows バイナリ配布／連絡スレッドがないことを投稿直前に再確認すること。
3. **公開カタログURL確認**: 連絡文中で `https://pgextwin.github.io/catalog/` を参照する前に、正式公開・HTTP 200 応答を確認すること。
4. **明示的承認ゲート**: オーナーの個別承認なしにIssue作成・コメント投稿・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-39-to-40-pgaudit-v1/test_pgaudit_delta.py
```
