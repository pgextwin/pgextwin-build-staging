# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pg_hint_plan|16`, `pg_incremental|15..18`、通番 111..115/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）・`#742`（`orafce`）・`#743`（`pg_background`）・`#744`（`pg_bigm|16..19`, `pg_cron|19`）・`#745`（`pg_dbms_metadata`）・`#746`（`pg_failover_slots|15..18`, `pg_hint_plan|15`）の直後に続く、`pgextwin/private-prep@8b529f2d92dd2a166b5bb9468aff2584f4d83e3b` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[65..69]`（通番 111..115/296）**:
  - **`pg_hint_plan|16`**（`github.com/ossc-db/pg_hint_plan` `1.6.3` / `REL16_1_6_3` / commit `6b3c57fe2ac12e5f6f1fb3cbb4873e28125248ae`、**`knownAdditionalHOLD: POSTGRESQL_CORE_SOURCE_LOCAL_INTAKE_REQUIRED`**、`pg_hint_plan|17..19` は優先45行 `actions` 側）
  - **`pg_incremental|15`, `pg_incremental|16`, `pg_incremental|17`, `pg_incremental|18`**（`github.com/CrunchyData/pg_incremental` `1.6.1` / `v1.6.1` / commit `dfb798d20fe7472a2e3b85fb596d2487ec739ba0`、`knownAdditionalHOLD: null`）
- **重複確認**: 既存全パック（優先45 `#686`〜`#711`、NOTICE ordinary 61 `#713`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、post-45 単一枠 `#732`/`#733`/`#734`/`#736`/`#737`/`#738`/`#740`/`#741`/`#742`/`#743`/`#744`/`#745`/`#746`、q3c 5 `#697`）および既存ブランチと **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 111/296 (`otherSlots[65]`) | `pg_hint_plan|16` | PG 16.16 | `6298159eff2d3fee...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` (`POSTGRESQL_CORE_SOURCE_LOCAL_INTAKE_REQUIRED`) |
| 112/296 (`otherSlots[66]`) | `pg_incremental|15` | PG 15.20 | `50d7b820a861f4cd...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 113/296 (`otherSlots[67]`) | `pg_incremental|16` | PG 16.16 | `81192191bf088115...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 114/296 (`otherSlots[68]`) | `pg_incremental|17` | PG 17.12 | `6471d91d5d6a61a3...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 115/296 (`otherSlots[69]`) | `pg_incremental|18` | PG 18.7 | `764af47b78de29e6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`8b529f2d92dd2a166b5bb9468aff2584f4d83e3b`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 9件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-HINT-PLAN-PG-INCREMENTAL`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-HINT-PLAN-PG-INCREMENTAL-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 5 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-HINT-PLAN-PG-INCREMENTAL-5-SLOTS-DISPATCH`, `MUSE-5-PG-HINT-PLAN-PG16-CORE-SOURCE-LOCAL-INTAKE` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-HINT-PLAN-PG-INCREMENTAL-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-HINT-PLAN-PG-INCREMENTAL-SOURCE-AND-SDK-AVAILABILITY` |
