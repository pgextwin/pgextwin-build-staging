# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pg_jobmon|19`, `pg_permissions|15..18`、通番 126..130/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）・`#742`（`orafce`）・`#743`（`pg_background`）・`#744`（`pg_bigm|16..19`, `pg_cron|19`）・`#745`（`pg_dbms_metadata`）・`#746`（`pg_failover_slots|15..18`, `pg_hint_plan|15`）・`#748`（`pg_hint_plan|16`, `pg_incremental|15..18`）・`#749`（`pg_incremental|19`, `pg_ivm|15..18`）・`#750`（`pg_ivm|19`, `pg_jobmon|15..18`）の直後に続く、`pgextwin/private-prep@8b529f2d92dd2a166b5bb9468aff2584f4d83e3b` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[80..84]`（通番 126..130/296）**:
  - **`pg_jobmon|19`**（`github.com/omniti-labs/pg_jobmon` `1.4.1` / `v1.4.1` / commit `1fcf19de54fa7a0293b83c02044f7766fae80416`、`knownAdditionalHOLD: null`）
  - **`pg_permissions|15`, `pg_permissions|16`, `pg_permissions|17`, `pg_permissions|18`**（`github.com/cybertec-postgresql/pg_permissions` `1.6` / `REL_1_6` / commit `bb0746ffc841e99396e912553be9e016b80ae264`、`knownAdditionalHOLD: null`）
- **重複確認**: 既存全パック（優先45 `#686`〜`#711`、NOTICE ordinary 61 `#713`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、post-45 単一枠 `#732`/`#733`/`#734`/`#736`/`#737`/`#738`/`#740`/`#741`/`#742`/`#743`/`#744`/`#745`/`#746`/`#748`/`#749`/`#750`、q3c 5 `#697`）および既存ブランチと **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 126/296 (`otherSlots[80]`) | `pg_jobmon|19` | PG 19.0 | `7024eae38a298341...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 127/296 (`otherSlots[81]`) | `pg_permissions|15` | PG 15.20 | `0736d5994780bc51...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 128/296 (`otherSlots[82]`) | `pg_permissions|16` | PG 16.16 | `7e258cab9a9c1028...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 129/296 (`otherSlots[83]`) | `pg_permissions|17` | PG 17.12 | `9193f2026d0ccf0a...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 130/296 (`otherSlots[84]`) | `pg_permissions|18` | PG 18.7 | `0a9bb79739cf26b2...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`8b529f2d92dd2a166b5bb9468aff2584f4d83e3b`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-JOBMON-PG-PERMISSIONS`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-JOBMON-PG-PERMISSIONS-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-JOBMON-PG-PERMISSIONS-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-JOBMON-PG-PERMISSIONS-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-JOBMON-PG-PERMISSIONS-SOURCE-AND-SDK-AVAILABILITY` |
