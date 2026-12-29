# 公開反映の直接入力（非収録ページ分類・対応中一覧 最新件数整合）

- **位置づけ**: 残工程【公開反映】6. 非収録ページ分類（`0/1`）および 7. 対応中一覧の公開・Website反映（`0/1`）について、正式収録判断の確定直後に `pgextwin/catalog#33` へ即適用できる件数遷移表と最小差分計画。
- **進捗**: 内訳「最新件数整合の直接入力」 **`0/1 → 1/1`**。親分子（6. 非収録ページ分類 `0/1`・7. 対応中一覧 `0/1`、および収録準備1〜5の親分子）は判断・公開適用まで不変。
- **参照した既存証拠（読み取りのみ・変更なし）**:
  - `staging#1921`（HEAD `74b23059fe0661e0874543285d813b5f8495c93a`、判断提示24件、`pg_hashids` Run `52461206009` PASS（`#1913`・`#1919`）・`plv8` Run `52452008897` `in_progress`・`wrappers` オーナー2A維持）
  - `pgextwin/catalog#33`（HEAD `030f20ae684f092b06c08577edd87559c50dc949`、対応中10件・非収録4分類 `10/7/5/9 = 31` 件）
  - `pgextwin/catalog#29`（HEAD `c6035a437fe7316b12c7d37e86566eb76a8513f1`）・`pgextwin/build#8`（HEAD `aa66f61f317ef48188881d60a72516d572be0f1d`）

## 1. `catalog#33`（31件）と `#1921`（24件）の突合結果

### `catalog#33` ベースライン（`10 / 7 / 5 / 9 = 31` 件）
- **対応中 (`in-progress`: 10件)**: `pg_uuidv7`, `hll`, `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `pg_statsinfo`, `pg_similarity`, `pgsodium`, `wrappers`
- **対応予定 (`planned`: 7件)**: `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `semver`, `sslutils`, `file_textarray_fdw`, `pldotnet`
- **条件により収録不可 (`ineligible-by-terms`: 5件)**: `edb_language_pack`, `asp_bluefin`, `timescaledb_toolkit`, `plpgsql_sec`, `citus`
- **対象外 (`out-of-scope`: 9件)**: `pgagent`, `postgresql_minor_updates`, `edb_commercial_tools`, `periods`, `documentdb`, `pg_mooncake`, `vectors`, `pg_net`, `zombodb`

### `#1921` 全24項目の `catalog#33` 帰属内訳（9 + 1 + 4 + 10 = 24件）
- **`in-progress` 該当（9件）**:
  - 推奨「収録」（8件）: `pg_statsinfo`, `pg_jsonschema`, `icu_ext`, `hll`, `pg_hashids`（Run `52461206009` PASS）, `sqlite_fdw`, `pg_uuidv7`, `pg_similarity` → 収録確定時に `in-progress` から控除し正式カタログへ移動。
  - 保留・failure（0件）: なし（`pg_hashids` 解消済み）。
  - 見送り・オーナー2A（1件）: `wrappers` → `in-progress` 残留。
  - ※ `in-progress` 10件目の `pgsodium` は Group B 既完了14内数（`#1901` Run `52448239649` PASS、`#1921` 24項目外）。同時採用時は控除、別枠時は残留。
- **`ineligible-by-terms` 該当（1件）**: `citus`（D6 据え置き） → 現状維持（`ineligible-by-terms` のまま）。
- **`out-of-scope` 該当（4件）**: `documentdb`, `pg_mooncake`, `pg_net`, `zombodb`（D6 据え置き） → 現状維持（`out-of-scope` のまま）。
- **`catalog#33` 31件外（10件）**: `pg_jieba`, `pg_tokenizer`, `zhparser`, `pg_graphql`, `vectorscale`, `pg_parquet`, `pg_stat_kcache`（収録/条件付き収録7件）、`odbc_fdw`（既収録63枠更新1件）、`parquet_fdw`, `parquet_s3_fdw`（D6 据え置き2件）。※ `plv8`（Run `52452008897` `in_progress`）も `catalog#33` 外のため `not-included.json` 件数への影響は 0。

## 2. 判断結果パターン別 件数遷移表

| パターン | 概要 | `in-progress` | `planned` | `ineligible-by-terms` | `out-of-scope` | 合計 | 移動・控除の内訳 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **ベースライン** | `catalog#33` 現状（`030f20ae68`） | 10 | 7 | 5 | 9 | **31** | — |
| **パターン1** | `#1921` 推奨どおり採用（`pg_hashids` PASS含む・`plv8` 除外、`wrappers`・据え置き7件維持、`pgsodium` 別枠残留） | **2** (`-8`) | 7 (`0`) | 5 (`0`) | 9 (`0`) | **23** (`-8`) | `in-progress` から8件（`pg_statsinfo`, `pg_jsonschema`, `icu_ext`, `hll`, `pg_hashids`, `sqlite_fdw`, `pg_uuidv7`, `pg_similarity`）を正式カタログへ移動。残留2件: `wrappers`, `pgsodium`。 |
| **パターン2** | `#1921` 推奨どおり＋Group B既完了枠 `pgsodium` 同時採用（`pg_hashids` PASS含む・`plv8` 除外、`wrappers`・据え置き7件維持） | **1** (`-9`) | 7 (`0`) | 5 (`0`) | 9 (`0`) | **22** (`-9`) | パターン1の8件＋`pgsodium` の計9件を `in-progress` から正式カタログへ移動。残留1件: `wrappers`。 |
| **パターン3** | 据え置き7件現状維持・新規収録0件ベースライン確認 | **10** (`0`) | 7 (`0`) | 5 (`0`) | 9 (`0`) | **31** (`0`) | 増減0。据え置き7件のうち `citus`（`ineligible-by-terms`）・`documentdb`/`pg_mooncake`/`pg_net`/`zombodb`（`out-of-scope`）・`parquet_fdw`/`parquet_s3_fdw`（`catalog#33`外）の位置不変を確認。 |

- **個別トグル差分（機械計算用）**: `vectorscale` 見送り時は `not-included.json` 増減 `0`（`catalog#33` 外）。`pg_hashids` を仮に見送りとした場合は `in-progress` `+1`・合計 `+1`（`2/7/5/9=23` または `1/7/5/9=22`）。`plv8` 除外/採用はいずれも `not-included.json` 増減 `0`（`catalog#33` 外）。

## 3. 判断確定後に `catalog#33` へ適用する最小差分計画（EN/JA 両対応）

※ 今回 `pgextwin/catalog`・`pgextwin/build` へは一切書き込まない。正式収録判断の確定後にのみ、以下を適用する（`catalog#33` は既存例外ドラフトとして完了時に整理・解消）。

| 対象ファイル（`pgextwin/catalog`） | 区分 | 最小変更内容 |
| --- | --- | --- |
| `site/data/not-included.json` | EN/JA 正本データ | 確定パターンで正式収録となった `in-progress` 項目（パターン1: 8件 / パターン2: 9件）を削除。`planned`(7)・`ineligible-by-terms`(5)・`out-of-scope`(9) は変更なし。 |
| `site/data/in-progress-candidate.json` | EN/JA 正本データ | `inProgressIds` を残存集合（パターン1: 2件 / パターン2: 1件）へ更新し、`expectedCount`・`actualCount` を一致させる（`sourceStatus: "verified"` 維持）。 |
| `docs/website/in-progress-candidate/en/in-progress.html` | EN 生成HTML | `python3 tools/site/render_in_progress_candidate.py` で再生成（残存2件または1件、`missingSource` フォールバック文言0件）。 |
| `docs/website/in-progress-candidate/ja/in-progress.html` | JA 生成HTML | `python3 tools/site/render_in_progress_candidate.py` で再生成（残存2件または1件、`missingSource` フォールバック文言0件）。 |
| `site/en/not-included.html` | EN 生成HTML | `python3 tools/site/build_site.py` で再生成（`2/7/5/9=23` または `1/7/5/9=22`）。 |
| `site/ja/not-included.html` | JA 生成HTML | `python3 tools/site/build_site.py` で再生成（`2/7/5/9=23` または `1/7/5/9=22`）。 |
| `tools/site/test_in_progress_candidate.py` | 静的テスト | 期待する対応中件数（`10 → 2` または `1`）と ID 集合を確定パターンへ更新。 |
| `tools/site/test_not_included_classification.py` | 静的テスト | 期待する4分類件数（`10/7/5/9=31 → 2/7/5/9=23` または `1/7/5/9=22`）を確定パターンへ更新。 |

### 適用後の検証コマンド（`pgextwin/catalog` 側・確定後のみ実行）
```sh
python3 tools/site/render_in_progress_candidate.py
python3 tools/site/build_site.py --check
python3 -m unittest tools/site/test_in_progress_candidate.py tools/site/test_not_included_classification.py
```

## 4. 非実施・制約確認
- `pgextwin/catalog`・`pgextwin/build` への書き込み、正式収録・公開・署名・マージ・上流送信・workflow dispatch は未実施。
- 新規の分母・ゲート・未完了項目の追加、`pg_statsinfo` Catalog/CLI 再確認、`parquet` 系再probe、据え置き対象の新規準備は未実施。

## 5. パターン1 即適用 EN/JA 表示文面の通読整合結果（2026-12-29 15:18 JST オーナー一括承認後）
- **対象ファイル**: `docs/public-apply-not-included-count-reconciliation-v1/public-apply-en-ja-copy-pattern1.json`（`catalog#33` 適用直前にそのまま流し込める EN/JA 文面正本）。
- **確認範囲**: 非収録ページ4分類の見出し・説明（EN/JA 4組）、対応中一覧の見出し・導入文・UIラベル（EN/JA 1式）、残留23件（`in-progress 2`・`planned 7`・`ineligible-by-terms 5`・`out-of-scope 9`）すべての `displayName`・`reason`・`officialUrl`。
- **検出した不整合・最小修正（反映済み）**:
  1. `site/data/in-progress-candidate.json`: `expectedCount`/`actualCount` を `10 → 2`、`inProgressIds` を `["pgsodium", "wrappers"]` へ整合し、導入文（EN/JA）へ件数（`2 items` / `2件`）を反映。
  2. `site/data/in-progress-candidate.json` の旧フォールバック文言（`missingSource`・`missingHeading`・`missingHowToApply`）に「非収録30件・対応中10件・対象外8件」の旧件数が残存しているため、公開適用時の削除/置換対象として明示。
  3. `site/data/not-included.json` の `pgsodium`（EN/JA 理由文）について、旧日付（`2026-12-21`）・旧「未確認」表現を、内部保留詳細や staging 番号を出さない公開安全な表現（「標準 Windows 向けのパッケージ化および収録確認を進めています」等、`lastReviewedOn: 2026-12-29`）へ最小修正。
- **`planned`（7件）・`ineligible-by-terms`（5件）・`out-of-scope`（9件）および `wrappers`**: EN/JA 対訳・意味・事実の整合を確認済み（追加修正なし）。
- **`plv8` 扱い**: Run `52452008897`（`in_progress`）は引き続き成功計上せず、`catalog#33` 外のため件数影響 `0`。

## 6. 非収録23件・対応中2件 公開ページ文面 EN/JA 最終確認（`#1925` 連携）
- **連携元**: `staging#1925`（HEAD `88ffe17aecc05cc26be5c993c52dca16287455ea`、承認済み16件 catalog/site 紹介文最終確認）。
- **カバー範囲**:
  - **非収録ページ（23件）**: 4分類見出し・説明（EN/JA 4組）＋ `in-progress` 2件・`planned` 7件・`ineligible-by-terms` 5件・`out-of-scope` 9件（計23件）。
  - **対応中一覧ページ（2件）**: `pgsodium`・`wrappers`（EN/JA 見出し・導入文・UIラベル・各理由文）。
  - **据え置き7件の正確な配置確認**: `zombodb`/`pg_mooncake`/`documentdb`/`pg_net` → `out-of-scope`、`citus` → `ineligible-by-terms`、`parquet_fdw`/`parquet_s3_fdw` → `catalog#33` 31/23 ベースライン外（新規文面なし）。
- **公開済み誤認防止**: EN/JA 全文で「公開済み / is now published / already published」表現 **0件**。非収録ページ導入ヘッダーにも公開適用前ドラフトであることを明示。
