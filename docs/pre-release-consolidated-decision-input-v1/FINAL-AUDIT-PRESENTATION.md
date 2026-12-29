# 公開直前一括判断提示 最終監査レポート（第5手1〜5＋据え置き5件）

- **監査日時**: `2026-12-29 12:49 JST`
- **対象ドラフトPR**: `pgextwin/pgextwin-build-staging#1889`（branch `rehearsal/pre-release-consolidated-decision-input-v1`、監査基準 HEAD `e5f1ea11c125f12cb4ab8df689116b979441c351`）
- **照合元 dot 最新証拠**: `pgextwin/pgextwin-build-staging#1895`（HEAD `21ae4e0576073b174900e5a8982be7d93603e0de` / blob `136f4737e4d070244274fbcb59b2468f7a0deab8` / `readbackJst: 2026-12-29T12:36:10+09:00` / 検収証拠 `19` 件）
- **進捗**: **内部監査 `0/1 → 1/1`**（正式収録・公開・署名・マージ・上流送信・`workflow_dispatch` は未実施）
- **親分子を動かせる証拠の有無**: **なし（0件）**。全技術 receipt は `candidateOnly=true`・`formalInclusion=false`・`signature=false`・`formalPackageReady=false` であり、オーナー正式収録判断・公開・Website 反映・上流実送信の一次証拠が存在しないため、**親分子はすべて不変**（`pg_statsinfo` `0/1`・グループC1 `0/3`・グループB `14/26`［B4 `0/5`］・グループA `0/3`・`odbc_fdw` `0/1`・非収録ページ分類 `0/1`・対応中一覧 `0/1`・上流承認 `24/79`／実送信 `24/79`）。

## 1. `#1889` と `#1895`（`21ae4e05`）の突き合わせ監査要点

- **整合結果**: `#1889`（`b48019b` 同期済み＋`e5f1ea11`）と `#1895` HEAD `21ae4e0576073b174900e5a8982be7d93603e0de` の間で**矛盾 0 件**。
- **B4 候補スコープの分離確認**: 候補接続準備 `4/4`・候補中央パッケージ実測 `3/4`（`pg_graphql`, `pg_jsonschema`, `vectorscale`）・診断のみ実測 `1/4`（`wrappers`）・恒久集約 NOTICE 未提供 `4/4`・`formalPackageReady=false` が正確に分離されており、正式収録分子への混入なし。
- **`vectorscale` Run `52439587391` の境界確認**: `#1895` `21ae4e05` へ直接中央候補結果として反映済みだが、`commonCredentialFreeBoundaryMeasured=false`・`formalPackageReady=false`・`persistentAggregateSupplied=false`・`aggregateNoticeMatchesPriorObservation=false`（旧 `25755fd2...` vs `ff938758...`）・`actualOldBinaryUpgradeMeasured=false` のため `counted_in_parent_numerator=false` を維持。
- **最新進行中 Run の観測**: `wrappers` PR `#1897` 最新 HEAD `277054c391c7b43d349dd630ceb0df82c449f4a5` に対して新 Run **`52443758740`**（`2026-12-29T03:48:08Z` 開始、`in_progress`）が実行中（未確定・成功非計上；直近完了 Run `52436587459` at `0b2930e0` は診断のみ・`completeCentralPackageVerified=false` のまま未達成維持）。

## 2. 公開直前一括判断提示（第5手1〜5＋据え置き5件）監査マトリクス

| 区分 | 判断ID | 親分子（不変） | `#1895` `21ae4e05` 整合 | 親分子更新根拠 | 主な未確認事項（推測で計上しない） |
|---|---|---|---|---|---|
| **第5手1: `pg_statsinfo`** | D1 | `0/1` | 整合 | なし | dot `#1857`（HEAD `ad9393f7`）Catalog/CLI Windows ネイティブ実測 `0/1`（`NOT_RUN`）、オーナー正式判断 |
| **第5手2: グループC1 3件** | D2 | `0/3` | 整合 | なし | `pg_tokenizer` `centralCandidatePackageMeasured=null`・`fullTransitiveNoticeClosure=false`・PG19 非対応、オーナー正式判断 |
| **第5手3: グループB（既完了14・B3・B4）** | D3/D4 | `14/26`（B4 `0/5`） | 整合 | なし | `wrappers` `#1897`（最新 HEAD `277054c3` 未実行・直近 Run 診断のみ）、`vectorscale` 共通ドライバ境界/恒久集約NOTICE/旧バイナリアップグレード未検証、`pg_graphql`/`pg_jsonschema` `formalPackageReady=false`、`pg_parquet` 閉包NOTICE承認、オーナー正式判断 |
| **第5手4: グループA 3件** | D6 | `0/3` | 整合（新規準備なし） | なし | `pg_uuidv7` MPL-2.0 ソース確認、オーナー正式判断 |
| **第5手5: `odbc_fdw` 1件** | D7 | `0/1` | 整合（新規準備なし） | なし | 正式署名・レジストリ更新承認 |
| **据え置き 5件** | D5 | `zombodb`/`pg_mooncake` 各 `0/1` | 整合（新規準備なし） | なし | 5件（`zombodb`・`pg_mooncake`・`citus`・`documentdb`・`pg_net`）のオーナー据え置き確定判断 |

## 3. 安全ガード・制約遵守確認

- グループA・`odbc_fdw`・据え置き5件の新規準備なし、parquet系の深追いなし。
- 正式収録・公開・署名・マージ・上流送信・`workflow_dispatch` は一切未実施。

## 4. `#1895` 最新 HEAD 差分再照合・鮮度最終確定（`0/1 → 1/1` / `2026-12-29 12:53 JST`）

- **`#1895` 最新 HEAD 実測**: `21ae4e0576073b174900e5a8982be7d93603e0de`（`21ae4e05` 以降の新規コミット **0 件**）。
- **未反映だった陳腐化表記の是正**: `OWNER-DECISION-SUMMARY.md`（L5・L16・L74・L76・L80）に残っていた旧 `#1895` HEAD `0dac7ad3` および `vectorscale` Run `52439587391` の「`#1895` 反映前／未反映」表記を `#1895` `21ae4e05` 反映済みへ同期し、`wrappers` 新 Run `52443758740`（`in_progress` 未確定）を追記しました。
- **項目別 反映済み証拠（ファイル・行・Run 番号）**:
  - `pg_jsonschema` Run `52438320423`: `OWNER-DECISION-SUMMARY.md` L5/16/74/80・`b4-decision-evidence-delta.json` L87/1040・`owner-decision-summary-integrated.json` L18/19/161
  - `vectorscale` Run `52439587391`（`#1895` `21ae4e05` 反映済・`counted_in_parent_numerator=false`）: `OWNER-DECISION-SUMMARY.md` L5/16/76/80・`b4-decision-evidence-delta.json` L169/1040・`owner-decision-summary-integrated.json` L18/20/243
  - `pg_graphql` Run `52436396402`: `OWNER-DECISION-SUMMARY.md` L16/73/80・`b4-decision-evidence-delta.json` L142・`owner-decision-summary-integrated.json` L216
  - `wrappers` Run `52436587459`（診断のみ）＋新 Run `52443758740`（`in_progress` 未確定）: `OWNER-DECISION-SUMMARY.md` L16/75/80・`b4-decision-evidence-delta.json` L345/365・`owner-decision-summary-integrated.json` L419/439
  - `pg_statsinfo`（Run `52392486265`）・C1 3件・B3 `pg_parquet`（Run `52419530924`）・A 3件・`odbc_fdw`・据え置き 5件: `OWNER-DECISION-SUMMARY.md` L13–19
- **公開直前一括判断提示の鮮度確定**: **`0/1 → 1/1`**（親分子はすべて据え置き）。
