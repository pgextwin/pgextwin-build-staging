# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pg_stat_monitor|19`, `pg_statviz|15..18`、通番 161..165/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）・`#742`（`orafce`）・`#743`（`pg_background`）・`#744`（`pg_bigm|16..19`, `pg_cron|19`）・`#745`（`pg_dbms_metadata`）・`#746`（`pg_failover_slots|15..18`, `pg_hint_plan|15`）・`#748`（`pg_hint_plan|16`, `pg_incremental|15..18`）・`#749`（`pg_incremental|19`, `pg_ivm|15..18`）・`#750`（`pg_ivm|19`, `pg_jobmon|15..18`）・`#751`（`pg_jobmon|19`, `pg_permissions|15..18`）・`#753`（`pg_permissions|19`, `pg_profile|15..18`）・`#755`（`pg_profile|19`, `pg_qualstats|15..18`）・`#756`（`pg_qualstats|19`, `pg_repack|15..18`）・`#757`（`pg_repack|19`, `pg_show_plans|15..18`）・`#758`（`pg_show_plans|19`, `pg_squeeze|15..18`）・`#759`（`pg_squeeze|19`, `pg_stat_monitor|15..18`）の直後に続く、`pgextwin/private-prep@b68d08897ecb2b1001cb6b2fd115fec22e796001` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[115..119]`（通番 161..165/296）**:
  - **`pg_stat_monitor|19`**（`github.com/percona/pg_stat_monitor` `2.4.1` / `2.4.1` / commit `33eeadf2a4b7bfe9797fbd867d506a4c0cb176db`、`knownAdditionalHOLD: null`）
  - **`pg_statviz|15`, `pg_statviz|16`, `pg_statviz|17`, `pg_statviz|18`**（`github.com/vyruss/pg_statviz` `1.3` / `v1.3` / commit `aae44a83701558d4edb2c8033150fbb873587af6`、`knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（優先45 `#686`〜`#711`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、post-45 単一枠 `#732`〜`#759`、q3c 5 `#697`）および既存ブランチと **重複 0件**。なお `pg_stat_monitor|19`（1/5枠）は別レーンの PR `#713`（NOTICE closure 61 ordinary slots pack）にも NOTICE-83 閉鎖対象として登場するが、`pg_statviz|15..18` は非掲載であり、本パックは独立した post-45 単一枠 `single-slot-final.yml` 直接入力パックであり、PR `#713` / NOTICE レーンには触れない。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 161/296 (`otherSlots[115]`) | `pg_stat_monitor|19` | PG 19.0 | `447a5873d6e209b6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 162/296 (`otherSlots[116]`) | `pg_statviz|15` | PG 15.20 | `615bd76bb8c7095c...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 163/296 (`otherSlots[117]`) | `pg_statviz|16` | PG 16.16 | `9febdbc5afadc40f...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 164/296 (`otherSlots[118]`) | `pg_statviz|17` | PG 17.12 | `8d74900feab9369e...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 165/296 (`otherSlots[119]`) | `pg_statviz|18` | PG 18.7 | `6970fd80fd7e7b7b...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`b68d08897ecb2b1001cb6b2fd115fec22e796001`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-STAT-MONITOR-PG-STATVIZ`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-STAT-MONITOR-PG-STATVIZ-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-STAT-MONITOR-PG-STATVIZ-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-STAT-MONITOR-PG-STATVIZ-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-STAT-MONITOR-PG-STATVIZ-SOURCE-AND-SDK-AVAILABILITY` |
