# 上流連絡 残り55件 再統合・直接入力（`#1921`・`#1922` 突合）

- **位置づけ**: 残工程【上流連絡】9. 上流連絡の承認（`24/79`）→ 10. 実送信（`24/79`）のうち未承認・未送信の残り **55件**（`defer 1`・`watch 6`・`hold 48`）について、正式収録判断（`#1921`）と公開反映件数遷移（`#1922`）確定後に即再統合できる直接入力。
- **進捗**: 内訳「上流再統合の直接入力」 **`0/1 → 1/1`**。親分子（9. 承認 `24/79`・10. 実送信 `24/79`、内訳 `defer 0/1`・`watch 0/6`・`hold 0/48`）はオーナー承認・実送信まで不変。
- **既存79件正本の出典（staging内・読み取り参照のみ）**:
  - `staging#1092`（HEAD `277b1be364247637476dc243ad9f0679f4c21434`、`docs/upstream-outreach-79-unified-approval-pack-v1/upstream-outreach-79-approval-pack.jsonl`）: 79件正本行（`CONTRIBUTION_OR_REPORT` 25件＋`PERMISSION_REQUEST` 54件）。
  - `staging#1675`（HEAD `3d471b3dd1e4a16d04db7058232dd2de6c532a47`、`docs/upstream-79-owner-approval-plain-ja-summary-v1/upstream-79-owner-approval-plain-ja-summary.json`）: `ready 24`（既送信）・`defer 1`・`watch 6`・`hold 48` の排他分類および `hold48` 非開示方針（`COUNT_AND_CATEGORY_ONLY_NO_DESTINATIONS_OR_BODIES`）。
  - 突合入力: `staging#1921`（HEAD `74b23059fe0661e0874543285d813b5f8495c93a`、判断提示24件）・`staging#1922`（HEAD `a452293a4bbc4b9e6a6fe410cbd428aea2fdcf07`、パターン1: 非収録 `31→23`・対応中 `10→2`）・先行ルール `staging#1915`（HEAD `6157bb2502e149ea38da845dd8615a1a969d764d`）。

## 1. 残り55件の完全分割サマリー（パターン1採用／`pg_hashids`・`plv8` 除外）

| バケット | 件数 | 個別前提が変わる件数 | 個別前提が変わらない件数 | パターン1／`pg_hashids`・`plv8` 除外での差分 |
| --- | --- | --- | --- | --- |
| **`defer`** | 1 | **1** | 0 | 同一（`CONTRIBUTION-04` `odbc_fdw` のフォーク切替に伴う宛先・前提変更） |
| **`watch`** | 6 | 0 | **6** | 同一（公開4件は `catalog#33` `planned` 維持、非公開2件は `#1921`/`#1922` 対象外） |
| **`hold`** | 48 | 0 | **48** | 同一（`#1092` 照合で `#1921` 24件・`catalog#33` 31件・`pg_hashids`/`plv8` との重複 **0/48**） |
| **合計（残り未送信）** | **55** | **1** | **54** | 既送信 `ready 24` と合わせて **79/79 完全分割** |

- **`pg_hashids` PASS反映・`plv8` 除外の影響**: 両拡張とも残り55件の宛先リストに含まれないため、個別宛先・前提への影響は **0件**（1件変更・54件不変のまま不変）。公開ページ確定後に引用する全体件数スロットのみパターン1最新値（非収録 `31→23`・対応中 `10→2`）へ整合。

## 2. 変わる件（1件：`defer 1/1`）と差し替え箇所の特定

※ 英文の新規起草・清書は本作業では行わず、差し替え箇所のみを特定する。

| Row ID | バケット | 対象・旧宛先 | 前提が変わる根拠（`#1921`） | 公開確定後に差し替える箇所（スロットのみ） |
| --- | --- | --- | --- | --- |
| `CONTRIBUTION-04` | `defer` | `odbc_fdw`（`CartoDB/odbc_fdw`、archived） | `#1921` D5 により取得元をアーカイブ済み `CartoDB/odbc_fdw`（`dfb157dbf7`）から自前フォーク `ShutenOishi/odbc_fdw`（`626e73e9fa`、`build#8`＋`catalog#29`）へ切替推奨。 | 1. `destinationUrl`（自前フォーク切替により外部送信終了とするか、後継先があるか確定）<br>2. `upstream_source_ref`（`CartoDB/odbc_fdw` → `ShutenOishi/odbc_fdw` `626e73e9fa`）<br>3. `adopted_version_and_pg_majors`（`0.5.2.3` / SQL `0.5.2` / PG15–19）<br>4. `catalog_public_url`（公開確定後の `odbc_fdw` カタログURL） |

## 3. 変わらない件（54件：`watch 6`＋`hold 48`）と根拠

### 3.1 `watch`（6件：個別前提不変 6/6）

| Row ID | 公開区分 | 対象 | 既存宛先（`#1675` 基準） | 変わらない根拠 | 公開確定後の共通スロット確認 |
| --- | --- | --- | --- | --- | --- |
| `PERMISSION-02` | 公開 watch #1 | `sslutils` | `EnterpriseDB/sslutils#25` | `#1921` 24件外、`catalog#33` `planned`（7→7 不変）維持。 | 非収録ページURL・件数（`31→23`）引用時のみ突合 |
| `PERMISSION-01` | 公開 watch #2 | `file_textarray_fdw` | `adunstan/file_text_array_fdw#6` | `#1921` 24件外、`catalog#33` `planned`（7→7 不変）維持。 | 同上 |
| `PERMISSION-03` | 公開 watch #3 | `pgroonga` | `pgroonga/pgroonga#1078` | `#1921` 24件外、`catalog#33` `planned`（7→7 不変）維持。 | 同上 |
| `PERMISSION-04` | 公開 watch #4 | `semver` | `theory/pg-semver#82` | `#1921` 24件外、`catalog#33` `planned`（7→7 不変）維持。 | 同上 |
| `PERMISSION-20` | 非公開 watch | （`#1675` 準拠匿名） | `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}` | `#1921` 24件外・`catalog#33` 31件外。 | カタログURL引用時のみ突合 |
| `PERMISSION-24` | 非公開 watch | （`#1675` 準拠匿名） | `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}` | `#1921` 24件外・`catalog#33` 31件外。 | 同上 |

### 3.2 `hold`（48件：個別前提不変 48/48・件数と区分のみ記載）
- **非開示方針遵守**: `#1675` の `COUNT_AND_CATEGORY_ONLY_NO_DESTINATIONS_OR_BODIES` に従い、宛先・本文・個別保留詳細は記載しない（正本参照先: `pgextwin/private-prep#1` および `#1092`）。
- **変わらない根拠**: `#1092` 正本79行との突合により、`hold` 48件は `#1921` 24件・`catalog#33` 31件・`pg_hashids`・`plv8` のいずれとも **0/48 重複** であることを確認済み。個別宛先・前提は不変であり、保留継続の解除はオーナー承認にのみ依存する。
- **公開確定後の共通差し替え確認スロット（本文に全体数値・URL引用がある場合のみ）**: 収録総数（63＋今回新規確定数）、非収録件数（パターン1: `31→23`・対応中 `10→2`）、公開カタログURL。

## 4. 非実施・制約確認
- 英文の新規起草・清書、正式収録・公開・署名・マージ・上流送信・dispatch、`catalog`/`build` への書き込みはいずれも未実施。
- 新規分母・ゲート・未完了項目の追加、据え置き新規準備、`parquet` 深追い、`pg_statsinfo` Catalog/CLI 再確認はいずれも未実施。
- `hold` 48件の個別詳細は公開側へ出力していない（staging 内・件数と区分のみ）。

## 5. 正式収録承認16件の上流向け最終英文・日本語訳（実送信なし）
- **収録ファイル**: `docs/upstream-outreach-55-reintegration-direct-input-v1/upstream-outreach-approved-16-final-en-ja-copy.json`
- **対象件数内訳**: 承認16件（通常公開後送信 **13件**＋条件完了後のみ送信 **3件**: `vectorscale`［恒久集約NOTICE公開前完成］・`pg_parquet`［再配布NOTICE公開前完成］・`pg_uuidv7`［MPL-2.0対応ソースZIP配置完了］）。
- **新規文面を作成しない対象（8件）**: `wrappers`（対応中維持・見送り）および据え置き7件（`zombodb`, `parquet_fdw`, `parquet_s3_fdw`, `pg_mooncake`, `citus`, `documentdb`, `pg_net`）。
- **公開安全性**: 上流向け本文（`bodyEn`）・件名（`subjectEn`）には、内部保留詳細・staging PR番号・未公開の内部事情を含めていない。
