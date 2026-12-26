# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `orafce/orafce`（`orafce` v4.17.3 / 上流最新 4.17.4）

## 概要・分子変化
- **対象拡張**: `orafce` v4.17.3（SQL `default_version = 4.17`、`orafce/orafce`、Windows x64 / PostgreSQL 15–19；なお上流最新リリースは 2026-12-26 公開の `VERSION_4_17_4` / `4.17.4`）
- **対象行IDの位置づけ**:
  - 公開リポジトリ `pgextwin/build`（`extensions/orafce/extension.json`）に収録されている配布対象拡張 `orafce` v4.17.3 について、公開一次資料のみに基づき非公式 Windows x64 バイナリ再配布の事前確認・配慮連絡資料を整備したものです。
  - 本拡張は `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）、`#610` の公開監視スレッド4件（`#961`/`#962`/`#964`/`#967`）、および `#969`・`#971`・`#972`・`#973`・`#975` のいずれにも含まれていません（なお `#954` は停止済み NOTICE バッチであり上流連絡準備ではありません）。
  - **未確認事項の明示**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、あるいは79件母集団外の公開別枠（補足の上流連絡準備）として扱うかは公開一次資料のみでは特定できないため、推測・捏造・転記を行わず `exactRowIdStatus: UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（仮識別子 `UPSTREAM-PUBLIC-CATALOG-ORAFCE-4-17-3`）として明示します。
- **分子変化**:
  - 既オープン PR `#960`〜`#964`・`#966`〜`#975` および並行オープンの dot 担当 `#976`（`PERMISSION-35`）を含めた合算: **`41/79 → 42/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/orafce/orafce`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: master`, `pushed_at: 2026-12-26T11:08:19Z`）
- **対象バージョン・最新リリース**:
  - `pgextwin/build` 参照版: `4.17.3`（tag `VERSION_4_17_3`、commit `c03eefe5fcfe59c4a5b564676be3ffb33e191e5d`）
  - 上流最新リリース: `4.17.4`（tag `VERSION_4_17_4`、公開日時 `2026-12-26T11:08:48Z`、`https://github.com/orafce/orafce/releases/tag/VERSION_4_17_4`）
- **公式連絡経路**: `https://github.com/orafce/orafce/issues`（`has_issues: true`、個人メールアドレスは公開stagingへ転載しない）
- **ライセンス・同梱方針の現状**:
  - リポジトリルートに `LICENSE`（Zero-Clause BSD）・`COPYRIGHT.orafce`・`README.asciidoc`・`README.msvc`・`README.meson_msvc` が存在する（GitHub API SPDX 自動検出は `NOASSERTION`）。
  - `pgextwin/build/extensions/orafce/extension.json` では、上流 `LICENSE`・`UPSTREAM-README.asciidoc` の同梱、および上流リポジトリ・リファレンス・コミット表記を定義済み。

## 上流連絡下書き（英語・未送信・承認待ち）
- **投稿先（案）**: `https://github.com/orafce/orafce/issues`（新規Issue — 送信前に既存の Windows バイナリ関連Issue有無を必ず確認すること）
- **件名（案）**: `Question regarding unofficial Windows x64 binary redistribution for orafce (v4.17.3 / v4.17.4)`

```text
Hello orafce maintainers,

Thank you for maintaining `orafce` (https://github.com/orafce/orafce).

We are preparing unofficial Windows x64 binaries for PostgreSQL 15–19 extensions under the `pgextwin` project (https://pgextwin.github.io/catalog/ , https://github.com/pgextwin/catalog), currently packaging `orafce` v4.17.3 (and tracking the newly released v4.17.4).

Our packages include the upstream `LICENSE` file (Zero-Clause BSD), `UPSTREAM-README.asciidoc`, source repository and exact commit attribution, and a clear notice stating that the builds are unofficial third-party Windows packages and not official orafce releases.

Before distributing any Windows binary package for `orafce`, we wanted to check whether redistributing unofficial Windows x64 builds with full upstream license/copyright attribution and source links is acceptable to you, and whether you have any naming, disclaimer, or packaging requirements (including `COPYRIGHT.orafce` notice handling) we should follow.

We will not publish or distribute builds for `orafce` without respecting your decision.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/orafce/orafce
- https://github.com/orafce/orafce/releases/tag/VERSION_4_17_4
- https://github.com/orafce/orafce/issues
- https://github.com/orafce/orafce/blob/master/LICENSE
- https://github.com/orafce/orafce/blob/master/COPYRIGHT.orafce
- https://github.com/orafce/orafce/blob/master/META.json
- https://github.com/orafce/orafce/blob/master/orafce.control
- https://github.com/pgextwin/build/blob/main/extensions/orafce/extension.json
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ照合・区分確定**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、母集団外の補足公開連絡として計上するかを確認すること（公開stagingへは私的マスタ情報を転記しない）。
2. **対象バージョンの確認**: 送信時点で配布対象が `4.17.3` のままか最新 `4.17.4` へ更新済みかを確認し、本文バージョン表記を整合させること。
3. **送信直前の重複Issue確認**: `https://github.com/orafce/orafce/issues` にて既存の Windows バイナリ配布／連絡スレッドがないことを投稿直前に再確認すること。
4. **明示的承認ゲート**: オーナーの個別承認なしにIssue作成・コメント投稿・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-41-to-42-orafce-v1/test_orafce_delta.py
```
