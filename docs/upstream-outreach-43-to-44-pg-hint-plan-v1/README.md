# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `ossc-db/pg_hint_plan`（`pg_hint_plan` 1.5.4 / 1.6.3 / 1.7.2 / 1.8.1 / 1.9.0）

## 概要・分子変化
- **対象拡張**: `pg_hint_plan`（`ossc-db/pg_hint_plan`、Windows x64 / PostgreSQL 15–19、PG版別バージョン: PG15 `1.5.4`・PG16 `1.6.3`・PG17 `1.7.2`・PG18 `1.8.1`・PG19 `1.9.0`）
- **対象行IDの位置づけ**:
  - 公開リポジトリ `pgextwin/build`（`extensions/pg_hint_plan/extension.json`）に収録されている配布対象拡張 `pg_hint_plan` について、公開一次資料のみに基づき非公式 Windows x64 バイナリ再配布の事前確認・配慮連絡資料を整備したものです。
  - 本拡張は `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`、なお `CONTRIBUTION-13` は別リポジトリ `ossc-db/pg_store_plans`）、`#610` の公開監視スレッド4件（`#961`/`#962`/`#964`/`#967`）、および `#969`・`#971`・`#972`・`#973`・`#975`・`#977` のいずれにも含まれていません。
  - **未確認事項の明示**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、あるいは79件母集団外の公開別枠（補足の上流連絡準備）として扱うかは公開一次資料のみでは特定できないため、推測・捏造・転記を行わず `exactRowIdStatus: UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（仮識別子 `UPSTREAM-PUBLIC-CATALOG-PG-HINT-PLAN-PG15-19`）として明示します。
- **分子変化**:
  - 既オープン PR `#960`〜`#964`・`#966`〜`#977` および並行オープンの dot 担当 `#978`（`PERMISSION-10`）を含めた合算: **`43/79 → 44/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/ossc-db/pg_hint_plan`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: master`, `pushed_at: 2026-12-24T04:18:25Z`）
- **対象バージョン・最新リリース**:
  - PG15: `1.5.4`（tag `REL15_1_5_4`、commit `f31082502dee329228f227fd20fc492d259ff41e`）
  - PG16: `1.6.3`（tag `REL16_1_6_3`、commit `6b3c57fe2ac12e5f6f1fb3cbb4873e28125248ae`）
  - PG17: `1.7.2`（tag `REL17_1_7_2`、commit `05d080bf80d7b97bf5401a865d9fefd15b7b4c16`）
  - PG18: `1.8.1`（tag `REL18_1_8_1`、commit `9a3f851e1993d6728a9707956dabfcf22cc35b38`）
  - PG19: `1.9.0`（tag `REL19_1_9_0`、commit `4d3e9164dc2dc1b10dfe0c5e7a3cfe7983a8688d`、最新リリース `https://github.com/ossc-db/pg_hint_plan/releases/tag/REL19_1_9_0`、2026-10-15 公開）
- **公式連絡経路**: `https://github.com/ossc-db/pg_hint_plan/issues`（`has_issues: true`、個人メールアドレスは公開stagingへ転載しない）
- **ライセンス・同梱方針の現状**:
  - リポジトリルートに `COPYRIGHT` および `COPYRIGHT.postgresql` が存在する（GitHub API 自動検出は `NOASSERTION`）。
  - `pgextwin/build/extensions/pg_hint_plan/extension.json` では、PG版別の `COPYRIGHT`・`COPYRIGHT.postgresql`・`UPSTREAM-README.md` の同梱、および `This is an unofficial pgextwin Windows package built from the official pg_hint_plan source.` の非公式明示を定義済み。

## 上流連絡下書き（英語・未送信・承認待ち）
- **投稿先（案）**: `https://github.com/ossc-db/pg_hint_plan/issues`（新規Issue — 送信前に既存の Windows バイナリ関連Issue有無を必ず確認すること）
- **件名（案）**: `Question regarding unofficial Windows x64 binary redistribution for pg_hint_plan (PG15–19)`

```text
Hello pg_hint_plan maintainers,

Thank you for maintaining `pg_hint_plan` (https://github.com/ossc-db/pg_hint_plan).

We are preparing unofficial Windows x64 binaries for PostgreSQL 15–19 extensions under the `pgextwin` project (https://pgextwin.github.io/catalog/ , https://github.com/pgextwin/catalog), targeting `pg_hint_plan` releases `1.5.4` (PG15), `1.6.3` (PG16), `1.7.2` (PG17), `1.8.1` (PG18), and `1.9.0` (PG19).

Our packages include the upstream `COPYRIGHT` and `COPYRIGHT.postgresql` files, `UPSTREAM-README.md`, source repository and exact commit attribution, and a clear notice stating that the builds are unofficial third-party Windows packages built from the official pg_hint_plan source.

Before distributing any Windows binary package for `pg_hint_plan`, we wanted to check whether redistributing unofficial Windows x64 builds with full upstream copyright/license attribution and source links is acceptable to you, and whether you have any naming, disclaimer, or packaging requirements we should follow.

We will not publish or distribute builds for `pg_hint_plan` without respecting your decision.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/ossc-db/pg_hint_plan
- https://github.com/ossc-db/pg_hint_plan/releases/tag/REL19_1_9_0
- https://github.com/ossc-db/pg_hint_plan/issues
- https://github.com/ossc-db/pg_hint_plan/blob/master/COPYRIGHT
- https://github.com/ossc-db/pg_hint_plan/blob/master/COPYRIGHT.postgresql
- https://github.com/ossc-db/pg_hint_plan/blob/master/META.json
- https://github.com/ossc-db/pg_hint_plan/blob/master/pg_hint_plan.control
- https://github.com/pgextwin/build/blob/main/extensions/pg_hint_plan/extension.json
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ照合・区分確定**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、母集団外の補足公開連絡として計上するかを確認すること（公開stagingへは私的マスタ情報を転記しない）。
2. **送信直前の重複Issue確認**: `https://github.com/ossc-db/pg_hint_plan/issues` にて既存の Windows バイナリ配布／連絡スレッドがないことを投稿直前に再確認すること。
3. **公開カタログURL確認**: 連絡文中で `https://pgextwin.github.io/catalog/` を参照する前に、正式公開・HTTP 200 応答を確認すること。
4. **明示的承認ゲート**: オーナーの個別承認なしにIssue作成・コメント投稿・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-43-to-44-pg-hint-plan-v1/test_pg_hint_plan_delta.py
```
