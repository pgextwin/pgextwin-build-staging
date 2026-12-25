# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pg_bigm|16..19`, `pg_cron|19`、通番 96..100/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）・`#742`（`orafce`）・`#743`（`pg_background`）の直後に続く、`pgextwin/private-prep@8b529f2d92dd2a166b5bb9468aff2584f4d83e3b` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[50..54]`（通番 96..100/296）**:
  - **`pg_bigm|16`, `pg_bigm|17`, `pg_bigm|18`, `pg_bigm|19`**（`github.com/pgbigm/pg_bigm` `1.2` / `v1.2-20261118` / commit `a372ba66e192bc2cdc9dfe6e482d167fecc9a1c2`、`pg_bigm|15` は優先45行 `actions` 側）
  - **`pg_cron|19`**（`github.com/citusdata/pg_cron` `1.6.8` / `v1.6.8` / commit `5cedfa472ccc83567aa23ec645925ed8489a7797`、`pg_cron|15..18` は優先45行 `actions` 側）
  - いずれも `knownAdditionalHOLD: null`、`state: ROUTINE_FINAL_INPUT_OUTPUT_BINDING_NOT_PRIORITY_DISPATCH`。
- **重複確認**: 同レーン既存パック（優先45 `#686`〜`#711`、post-45 単一枠 `#732`/`#733`/`#734`/`#736`/`#737`/`#738`/`#740`/`#741`/`#742`/`#743`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、q3c 5 `#697`）および既存ブランチと **同レーン重複 0件**。
- **別レーン注記**: 5枠のうち `pg_cron|19`（1枠）は別レーンである NOTICE-83 閉包 ordinary 61枠パック（PR `#713`）にも含まれますが（`pg_bigm|16..19` は非該当）、本パックは独立した post-45 `single-slot-final.yml` 単一枠 dispatch 直接入力パック（`otherSlots[50..54]`）であり、PR `#713` および NOTICE / dot / agy 領域には一切触れていません。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 96/296 (`otherSlots[50]`) | `pg_bigm|16` | PG 16.16 | `3d73a1af0f32c5c6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 97/296 (`otherSlots[51]`) | `pg_bigm|17` | PG 17.12 | `577855917d07c349...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 98/296 (`otherSlots[52]`) | `pg_bigm|18` | PG 18.7 | `1f8691ca2616e687...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 99/296 (`otherSlots[53]`) | `pg_bigm|19` | PG 19.0 | `e9804ed2d02142cd...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 100/296 (`otherSlots[54]`) | `pg_cron|19` | PG 19.0 | `b595541562b3e920...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`8b529f2d92dd2a166b5bb9468aff2584f4d83e3b`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-BIGM-PG-CRON`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-BIGM-PG-CRON-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-BIGM-PG-CRON-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-BIGM-PG-CRON-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-BIGM-PG-CRON-SOURCE-AND-SDK-AVAILABILITY` |
