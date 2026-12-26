# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `HypoPG/hypopg`（`hypopg` v1.4.6）

## 概要・分子変化
- **対象拡張**: `hypopg` v1.4.6（`HypoPG/hypopg`、Windows x64 / PostgreSQL 15–19）
- **対象行IDの位置づけ**:
  - 公開リポジトリ `pgextwin/build`（`extensions/hypopg/extension.json`）に収録されている配布対象拡張 `hypopg` v1.4.6 について、公開一次資料のみに基づき非公式 Windows x64 バイナリ再配布の事前確認・配慮連絡資料を整備したものです。
  - 本拡張は `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）、`#610` の公開監視スレッド4件（`#961`/`#962`/`#964`/`#967`）、および `#969`（`EnterpriseDB/pldebugger#44`）のいずれにも含まれていません（なお `#941` は停止済み NOTICE バッチであり上流連絡準備ではありません）。
  - **未確認事項の明示**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、あるいは79件母集団外の公開別枠（補足の上流連絡準備）として扱うかは公開一次資料のみでは特定できないため、推測・捏造・転記を行わず `exactRowIdStatus: UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（仮識別子 `UPSTREAM-PUBLIC-CATALOG-HYPOPG-1-4-6`）として明示します。
- **分子変化**:
  - 既オープン PR `#960`〜`#964`・`#966`〜`#969` を含めた合算: **`34/79 → 35/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/HypoPG/hypopg`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: REL1_STABLE`, `pushed_at: 2026-12-25T08:02:53Z`）
- **対象バージョン・最新リリース**: `1.4.6`（`Version 1.4.6`、公開日時 `2026-12-06T09:31:54Z`、`https://github.com/HypoPG/hypopg/releases/tag/1.4.6`、`pgextwin/build` 参照コミット `32e0f751ef2bda3fa94ad1385604bf50b968d6f0`）
- **公式連絡経路**: `https://github.com/HypoPG/hypopg/issues`
  - `META.json` の `resources.bugtracker.web` に公式バグトラッカーとして明記されている（個人メールアドレスは `#610` 規約に従い公開stagingへ転載しない）。
- **ライセンス・同梱方針の現状**:
  - `META.json` は `"license": "postgresql"` を宣言し、リポジトリルートに `LICENSE` ファイルが存在する（GitHub API 自動検出は `NOASSERTION`）。
  - `pgextwin/build/extensions/hypopg/extension.json` では、上流 `LICENSE`・`UPSTREAM-README.md`・`PGEXTWIN-README.md` の同梱および `This is not an official HypoPG release.` の非公式明示を定義済み。

## 上流連絡下書き（英語・未送信・承認待ち）
- **投稿先（案）**: `https://github.com/HypoPG/hypopg/issues`（新規Issue — 送信前に既存の Windows 関連Issue有無を必ず確認すること）
- **件名（案）**: `Question regarding unofficial Windows x64 binary redistribution for hypopg (v1.4.6)`

```text
Hello HypoPG maintainers,

Thank you for maintaining `hypopg` (https://github.com/HypoPG/hypopg).

We are preparing unofficial Windows x64 binaries for PostgreSQL 15–19 extensions under the `pgextwin` project (https://pgextwin.github.io/catalog/ , https://github.com/pgextwin/catalog), targeting `hypopg` v1.4.6.

Our packages include the upstream `LICENSE` file (PostgreSQL License), `UPSTREAM-README.md`, source repository and exact commit attribution, and a clear notice stating that the builds are unofficial and not released by the HypoPG project.

Before distributing any Windows binary package for `hypopg`, we wanted to check whether redistributing unofficial Windows x64 builds with full upstream license/copyright attribution and source links is acceptable to you, and whether you have any naming, disclaimer, or packaging requirements we should follow.

We will not publish or distribute builds for `hypopg` without respecting your decision.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/HypoPG/hypopg
- https://github.com/HypoPG/hypopg/releases/tag/1.4.6
- https://github.com/HypoPG/hypopg/issues
- https://github.com/HypoPG/hypopg/blob/REL1_STABLE/META.json
- https://github.com/HypoPG/hypopg/blob/REL1_STABLE/LICENSE
- https://github.com/HypoPG/hypopg/blob/REL1_STABLE/hypopg.control
- https://github.com/pgextwin/build/blob/main/extensions/hypopg/extension.json
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ照合・区分確定**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、母集団外の補足公開連絡として計上するかを確認すること（公開stagingへは私的マスタ情報を転記しない）。
2. **送信直前の重複Issue確認**: `https://github.com/HypoPG/hypopg/issues` にて既存の Windows バイナリ配布／連絡スレッドがないことを投稿直前に再確認すること。
3. **公開カタログURL確認**: 連絡文中で `https://pgextwin.github.io/catalog/` を参照する前に、正式公開・HTTP 200 応答を確認すること。
4. **明示的承認ゲート**: オーナーの個別承認なしにIssue作成・コメント投稿・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-34-to-35-hypopg-v1/test_hypopg_delta.py
```
