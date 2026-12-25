# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pg_background|15..19`、通番 91..95/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）・`#742`（`orafce`）の直後に続く、`pgextwin/private-prep@8b529f2d92dd2a166b5bb9468aff2584f4d83e3b` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[45..49]`（通番 91..95/296）**: **`pg_background|15`, `pg_background|16`, `pg_background|17`, `pg_background|18`, `pg_background|19`**（`github.com/vibhorkum/pg_background` `2.0.5` / `v2.0.5` / commit `989b0b453a7c8d98ed07f6bc7baf95bc96bbee93`、`knownAdditionalHOLD: null`、`state: ROUTINE_FINAL_INPUT_OUTPUT_BINDING_NOT_PRIORITY_DISPATCH`）。
- **重複確認**: 既存全パック（優先45 `#686`〜`#711`、NOTICE ordinary 61 `#713`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、post-45 単一枠 `#732`/`#733`/`#734`/`#736`/`#737`/`#738`/`#740`/`#741`/`#742`、q3c 5 `#697`）および既存ブランチと **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 91/296 (`otherSlots[45]`) | `pg_background|15` | PG 15.20 | `dd28eee4cd20a63b...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 92/296 (`otherSlots[46]`) | `pg_background|16` | PG 16.16 | `9a59d51786ed65b6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 93/296 (`otherSlots[47]`) | `pg_background|17` | PG 17.12 | `d02542b9d225c480...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 94/296 (`otherSlots[48]`) | `pg_background|18` | PG 18.7 | `f53da027ff77ac6e...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 95/296 (`otherSlots[49]`) | `pg_background|19` | PG 19.0 | `1b9b2f391e0f0571...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`8b529f2d92dd2a166b5bb9468aff2584f4d83e3b`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-BACKGROUND`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-BACKGROUND-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-BACKGROUND-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-BACKGROUND-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-BACKGROUND-SOURCE-AND-SDK-AVAILABILITY` |
