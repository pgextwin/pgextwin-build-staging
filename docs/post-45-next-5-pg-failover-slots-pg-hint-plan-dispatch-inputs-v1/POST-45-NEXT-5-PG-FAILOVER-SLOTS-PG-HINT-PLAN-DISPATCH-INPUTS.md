# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pg_failover_slots|15..18`, `pg_hint_plan|15`、通番 106..110/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）・`#742`（`orafce`）・`#743`（`pg_background`）・`#744`（`pg_bigm|16..19`, `pg_cron|19`）・`#745`（`pg_dbms_metadata`）の直後に続く、`pgextwin/private-prep@8b529f2d92dd2a166b5bb9468aff2584f4d83e3b` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[60..64]`（通番 106..110/296）**:
  - **`pg_failover_slots|15`, `pg_failover_slots|16`, `pg_failover_slots|17`, `pg_failover_slots|18`**（`github.com/EnterpriseDB/pg_failover_slots` `1.2.1` / `v1.2.1` / commit `27b1ef236ddd8488be6707196517fb4f9aa90140`、`knownAdditionalHOLD: null`）
  - **`pg_hint_plan|15`**（`github.com/ossc-db/pg_hint_plan` `1.5.4` / `REL15_1_5_4` / commit `f31082502dee329228f227fd20fc492d259ff41e`、**`knownAdditionalHOLD: POSTGRESQL_CORE_SOURCE_LOCAL_INTAKE_REQUIRED`**、`pg_hint_plan|17..19` は優先45行 `actions` 側）
- **重複確認**: 既存全パック（優先45 `#686`〜`#711`、NOTICE ordinary 61 `#713`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、post-45 単一枠 `#732`/`#733`/`#734`/`#736`/`#737`/`#738`/`#740`/`#741`/`#742`/`#743`/`#744`/`#745`、q3c 5 `#697`）および既存ブランチと **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 106/296 (`otherSlots[60]`) | `pg_failover_slots|15` | PG 15.20 | `4525dea41ae10d19...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 107/296 (`otherSlots[61]`) | `pg_failover_slots|16` | PG 16.16 | `2c5b6220bc23d065...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 108/296 (`otherSlots[62]`) | `pg_failover_slots|17` | PG 17.12 | `99330e79b95d9305...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 109/296 (`otherSlots[63]`) | `pg_failover_slots|18` | PG 18.7 | `78427e8820e82953...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 110/296 (`otherSlots[64]`) | `pg_hint_plan|15` | PG 15.20 | `458c5ec3d221bfeb...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` (`POSTGRESQL_CORE_SOURCE_LOCAL_INTAKE_REQUIRED`) |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`8b529f2d92dd2a166b5bb9468aff2584f4d83e3b`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 9件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-FAILOVER-SLOTS-PG-HINT-PLAN`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-FAILOVER-SLOTS-PG-HINT-PLAN-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 5 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-FAILOVER-SLOTS-PG-HINT-PLAN-5-SLOTS-DISPATCH`, `MUSE-5-PG-HINT-PLAN-PG15-CORE-SOURCE-LOCAL-INTAKE` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-FAILOVER-SLOTS-PG-HINT-PLAN-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-FAILOVER-SLOTS-PG-HINT-PLAN-SOURCE-AND-SDK-AVAILABILITY` |
