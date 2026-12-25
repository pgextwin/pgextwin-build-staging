# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pg_squeeze|19`, `pg_stat_monitor|15..18`、通番 156..160/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）・`#742`（`orafce`）・`#743`（`pg_background`）・`#744`（`pg_bigm|16..19`, `pg_cron|19`）・`#745`（`pg_dbms_metadata`）・`#746`（`pg_failover_slots|15..18`, `pg_hint_plan|15`）・`#748`（`pg_hint_plan|16`, `pg_incremental|15..18`）・`#749`（`pg_incremental|19`, `pg_ivm|15..18`）・`#750`（`pg_ivm|19`, `pg_jobmon|15..18`）・`#751`（`pg_jobmon|19`, `pg_permissions|15..18`）・`#753`（`pg_permissions|19`, `pg_profile|15..18`）・`#755`（`pg_profile|19`, `pg_qualstats|15..18`）・`#756`（`pg_qualstats|19`, `pg_repack|15..18`）・`#757`（`pg_repack|19`, `pg_show_plans|15..18`）・`#758`（`pg_show_plans|19`, `pg_squeeze|15..18`）の直後に続く、`pgextwin/private-prep@b68d08897ecb2b1001cb6b2fd115fec22e796001` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[110..114]`（通番 156..160/296）**:
  - **`pg_squeeze|19`**（`github.com/Cybertec-PostgreSQL/pg_squeeze` `1.9.6` / `REL1_9_6` / commit `778d170749988bdb00c1170d2dc5954540368e8b`、`knownAdditionalHOLD: null`）
  - **`pg_stat_monitor|15`, `pg_stat_monitor|16`, `pg_stat_monitor|17`, `pg_stat_monitor|18`**（`github.com/percona/pg_stat_monitor` `2.4.1` / `2.4.1` / commit `33eeadf2a4b7bfe9797fbd867d506a4c0cb176db`、`knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（優先45 `#686`〜`#711`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、post-45 単一枠 `#732`〜`#758`、q3c 5 `#697`）および既存ブランチと **重複 0件**。なお対象5枠（`pg_squeeze|19`, `pg_stat_monitor|15..18`）はいずれも別レーンの PR `#713`（NOTICE closure 61 ordinary slots pack）にも NOTICE-83 閉鎖対象として登場するが、本パックは独立した post-45 単一枠 `single-slot-final.yml` 直接入力パックであり、PR `#713` / NOTICE レーンには触れない。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 156/296 (`otherSlots[110]`) | `pg_squeeze|19` | PG 19.0 | `31fcc609e5840992...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 157/296 (`otherSlots[111]`) | `pg_stat_monitor|15` | PG 15.20 | `ee712f154e5a80ee...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 158/296 (`otherSlots[112]`) | `pg_stat_monitor|16` | PG 16.16 | `8a34aba84f11ad1f...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 159/296 (`otherSlots[113]`) | `pg_stat_monitor|17` | PG 17.12 | `5c3488f6ba2c68c4...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 160/296 (`otherSlots[114]`) | `pg_stat_monitor|18` | PG 18.7 | `ca050a367c2ff772...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`b68d08897ecb2b1001cb6b2fd115fec22e796001`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-SQUEEZE-PG-STAT-MONITOR`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-SQUEEZE-PG-STAT-MONITOR-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-SQUEEZE-PG-STAT-MONITOR-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-SQUEEZE-PG-STAT-MONITOR-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-SQUEEZE-PG-STAT-MONITOR-SOURCE-AND-SDK-AVAILABILITY` |
