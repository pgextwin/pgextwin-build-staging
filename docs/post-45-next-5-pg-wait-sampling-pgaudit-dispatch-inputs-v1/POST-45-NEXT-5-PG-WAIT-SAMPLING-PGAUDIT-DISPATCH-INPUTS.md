# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pg_wait_sampling|18..19`, `pgaudit|15..17`、通番 186..190/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）・`#742`（`orafce`）・`#743`（`pg_background`）・`#744`（`pg_bigm|16..19`, `pg_cron|19`）・`#745`（`pg_dbms_metadata`）・`#746`（`pg_failover_slots|15..18`, `pg_hint_plan|15`）・`#748`（`pg_hint_plan|16`, `pg_incremental|15..18`）・`#749`（`pg_incremental|19`, `pg_ivm|15..18`）・`#750`（`pg_ivm|19`, `pg_jobmon|15..18`）・`#751`（`pg_jobmon|19`, `pg_permissions|15..18`）・`#753`（`pg_permissions|19`, `pg_profile|15..18`）・`#755`（`pg_profile|19`, `pg_qualstats|15..18`）・`#756`（`pg_qualstats|19`, `pg_repack|15..18`）・`#757`（`pg_repack|19`, `pg_show_plans|15..18`）・`#758`（`pg_show_plans|19`, `pg_squeeze|15..18`）・`#759`（`pg_squeeze|19`, `pg_stat_monitor|15..18`）・`#761`（`pg_stat_monitor|19`, `pg_statviz|15..18`）・`#762`（`pg_statviz|19`, `pg_store_plans|15..18`）・`#763`（`pg_textsearch|17..19`, `pg_track_settings|15..16`）・`#765`（`pg_track_settings|17..19`, `pg_variables|15..16`）・`#766`（`pg_variables|17..18`, `pg_wait_sampling|15..17`）の直後に続く、`pgextwin/private-prep@04b13ecb42f53553b28d17a40f151ffd62c8b048` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[140..144]`（通番 186..190/296）**:
  - **`pg_wait_sampling|18`, `pg_wait_sampling|19`**（`github.com/postgrespro/pg_wait_sampling` `1.1.11` / `v1.1.11` / commit `7e3a5fc937393596c0a51c5881dd63d7208408d1`、`knownAdditionalHOLD: null`）
  - **`pgaudit|15`, `pgaudit|16`, `pgaudit|17`**（`github.com/pgaudit/pgaudit` PG15=`1.7.2` / `aa1b7f37869564fb3a51d281ebd5666da940dcd5`、PG16=`16.2` / `25c56a8c778e63f320bb0ff813197dbb7a0eb8fa`、PG17=`17.2` / `0ba8e31123ee511850c78ab678de7f7706ba79dd`、`knownAdditionalHOLD: null`）
- **重複確認**: 既存全パック（優先45 `#686`〜`#711`、NOTICE ordinary 61 `#713`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、post-45 単一枠 `#732`〜`#766`、q3c 5 `#697`）および既存ブランチと **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 186/296 (`otherSlots[140]`) | `pg_wait_sampling|18` | PG 18.7 | `8643bd510272d822...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 187/296 (`otherSlots[141]`) | `pg_wait_sampling|19` | PG 19.0 | `19fe7a58cc474709...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 188/296 (`otherSlots[142]`) | `pgaudit|15` | PG 15.20 | `100a096a362acbac...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 189/296 (`otherSlots[143]`) | `pgaudit|16` | PG 16.16 | `918e8c569f42c2aa...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 190/296 (`otherSlots[144]`) | `pgaudit|17` | PG 17.12 | `0249322c2a42a079...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`04b13ecb42f53553b28d17a40f151ffd62c8b048`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-WAIT-SAMPLING-PGAUDIT`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-WAIT-SAMPLING-PGAUDIT-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-WAIT-SAMPLING-PGAUDIT-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-WAIT-SAMPLING-PGAUDIT-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-WAIT-SAMPLING-PGAUDIT-SOURCE-AND-SDK-AVAILABILITY` |
