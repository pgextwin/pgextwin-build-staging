# 第6手 即時適用入力の最終照合（`pgextwin/catalog` `#32` / `#33`）

- **照合日**: `2026-12-29`
- **位置づけ**: 第6手即時適用入力の最終照合 **`0/1 → 1/1`**（親の「非収録ページ分類 `0/1`」「対応中一覧 `0/1`」は正式収録確定まで不変。新規分母・新規ゲート・新規未完了項目は追加しない）
- **ステータス**: ドラフト（**未マージ・未公開・未正式収録・未署名・上流未送信・未 dispatch**）
- **照合結果サマリー**: `pgextwin/catalog` `#32 → #33` の順で競合 **0件**、`validate` 相当および単体テスト **全件 PASS**。非収録30件4分類（`10 / 7 / 5 / 8`）および対応中一覧10件と現在の候補状況（グループB / C1 / `pg_statsinfo` / グループA / `odbc_fdw` はすべて正式収録判断待ち）に**矛盾 0件**のため、`#33` branch への修正 push は不要。

## 1. `#32` / `#33` の現在 HEAD・競合状態・`validate` 実測結果

| 対象 | Branch | HEAD | 状態 | `mergeable` / `mergeStateStatus` | GitHub Actions `validate` |
|---|---|---|---|---|---|
| `pgextwin/catalog` `main` | `main` | `fa893aa1814d6ca5f1d779fccaecd7abc76b4ace` | PR `#34` マージ済み | — | — |
| `pgextwin/catalog#32` | `feat/catalog-summaries-categories-119-v1` | `cbfd729ddde26f28519a395092b076c4dea29903` | OPEN (Draft) | `MERGEABLE` / `BEHIND`（`#34` 分のみ） | `pass`（Run `52351756167`, job `161920923329`） |
| `pgextwin/catalog#33` | `feat/in-progress-list-page-candidate-v1` | `5343284d8fe2379ce7a172a24da6fd3e92e2069f` | OPEN (Draft) | `MERGEABLE` / `BEHIND`（`#34` 分のみ） | `pass`（Run `52355633942`, job `161934248235`） |

### 1-1. `main` → `#32` → `#33` 順次統合の競合・検証実測
- `git merge-tree --write-tree` による2段階実測（`origin/main` + `#32` → + `#33`）: **終了コード `0`（Git 競合 0件**、統合ツリー `f29b88122a9a1c7b310d8ae48cda9b3ba5ac7979`）。
- 重複変更ファイルは `tools/site/build_site.py` の1ファイルのみで、変更ハンクは非重複。
- 統合ツリーに対する `validate.yml` 相当チェックおよび単体テスト実測結果（全件 PASS）:
  - `python3 tools/registry-v1/test_contract.py`: **19/19 PASS**
  - `python3 tools/registry-v1/test_inventory_consistency.py --root .`: **PASS**（`centralExtensions=63`, `centralSlots=296`, `nonIncluded=30`, `noticeSlots=83`, `productionAuthorization=false`）
  - `python3 tools/registry-v1/test_materialize_current_registry.py`: **21/21 PASS**
  - `python3 tools/registry-v1/test_build_registry_candidate.py`: **PASS**
  - `python3 tools/registry-v1/test_optional_parity_candidate.py`: **3/3 PASS**
  - `python3 tools/site/build_site.py --check`: **PASS**（`site=check PASS files=53`）
  - `python3 tools/site/test_catalog_summaries_v2.py`（`#32`、`catalog-summaries.json` 119件）: **5/5 PASS**
  - `python3 tools/site/test_in_progress_candidate.py`（`#33`）: **3/3 PASS**
  - `python3 tools/site/test_not_included_classification.py`（`#33`）: **4/4 PASS**

## 2. 非収録30件4分類（10/7/5/8）・対応中一覧10件と現在候補状況の照合

- **収録済みカタログ（`central-preview.json` 63件）との重複**: **0件**（`odbc_fdw` は収録済み63件に含まれており、非収録30件外）。
- **`site/data/not-included.json`（`in-progress` 10件）と `site/data/in-progress-candidate.json`（`inProgressIds` 10件）の一致**: **順序・集合とも完全一致**（`sourceStatus=verified`, `expectedCount=10`, `actualCount=10`）。

| 区分 | 件数 | 対象拡張（`#33` 実測） | 現在候補状況との照合結果 |
|---|---|---|---|
| **対応中 (`in-progress`)** | 10 | `pgagent`, `pg_uuidv7`, `hll`, `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `pg_statsinfo`, `pg_similarity`, `pgsodium` | **矛盾なし**: `pg_uuidv7` / `pg_similarity`（グループA）、`hll` / `sqlite_fdw` / `icu_ext` / `pg_hashids` / `pgsodium`（グループB既完了5件）、`pg_jsonschema`（グループB4）、`pg_statsinfo` はすべて正式収録判断待ちで未収録（`central=False`）。`pgagent` の適用時再確認事項は下記参照。 |
| **対応予定 (`planned`)** | 7 | `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `semver`, `sslutils`, `file_textarray_fdw`, `pldotnet` | **矛盾なし**: いずれも未収録（`central=False`）。 |
| **条件により収録不可 (`ineligible-by-terms`)** | 5 | `edb_language_pack`, `asp_bluefin`, `timescaledb_toolkit`, `plpgsql_sec`, `citus` | **矛盾なし**: 据え置き判断待ちの `citus` を含め全5件が未収録（`central=False`）。 |
| **対象外 (`out-of-scope`)** | 8 | `postgresql_minor_updates`, `edb_commercial_tools`, `periods`, `documentdb`, `pg_mooncake`, `vectors`, `pg_net`, `zombodb` | **矛盾なし**: 据え置き判断待ちの `documentdb`・`pg_mooncake`・`pg_net`・`zombodb` を含め全8件が未収録（`central=False`）。 |
| **非収録30件外の判断待ち候補** | — | C1 3件（`pg_jieba`, `pg_tokenizer`, `zhparser`）、B3 3件（`pg_parquet`, `parquet_fdw`, `parquet_s3_fdw`）、B4残り3件（`pg_graphql`, `vectorscale`, `wrappers`）、グループA `pg_stat_kcache` | **矛盾なし**: いずれも収録済み63件にも非収録30件にも含まれておらず、正式収録判断確定まで整合。 |

### 2-1. 適用時の既存確認事項（`pgagent`）
- `#33` の `site/data/not-included.json` / `site/data/in-progress-candidate.json` は `2026-12-28 23:14 JST` 承認4分類ベースライン（`10 / 7 / 5 / 8`、対応中10件）を保持している。
- `#33` 内 `site/data/in-progress-candidate.json` の `reviewNotes.pgagent` および staging `#1850`（HEAD `0d9e08cbf4e2d126a78c21e7b871da6518aa2bcd`）に記録済みの通り、`pgagent` は `2026-12-29 00:11 JST` 正式収録見送り確定に伴い、正式収録確定後の一括反映時に `in-progress` → `out-of-scope`（`9 / 7 / 5 / 9` ベースラインから収録確定 $k$ 件を控除し `9-k / 7 / 5 / 9`）へ移すかどうかを最終確認して適用する。正式収録判断前の現時点では承認済み `10 / 7 / 5 / 8` を維持し、`#33` への先取り改変は行わない。

## 3. 安全ガード・親分子不変確認
- 正式収録・公開・署名・マージ・上流送信・`workflow_dispatch` はいずれも未実施。
- 親分子は不変: 非収録ページ分類 `0/1`、対応中一覧 `0/1`（あわせて `pg_statsinfo` `0/1`、C1 `0/3`、グループB `14/26`、グループA `0/3`、`odbc_fdw` `0/1` も不変）。
