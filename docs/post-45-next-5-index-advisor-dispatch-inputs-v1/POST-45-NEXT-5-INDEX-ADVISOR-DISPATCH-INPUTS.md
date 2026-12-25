# Step 3: 優先45行の次・単一枠 dispatch 5枠（`index_advisor|15..19`、通番 71..75/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon|15..19`）・PR `#733`（`credcheck|15..19`）・PR `#734`（`duckdb_fdw|15..19`）・PR `#736`（`h3|15..19`）・PR `#737`（`hypopg|15..19`）の直後に続く、`pgextwin/private-prep@a43b5aba5cfc5cf51f7bcb443365f74625c3172d` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[25..29]`（通番 71..75/296）**: **`index_advisor|15`, `index_advisor|16`, `index_advisor|17`, `index_advisor|18`, `index_advisor|19`**（`github.com/supabase/index_advisor` `v0.2.1` / commit `b41d1f5f42f8909091edd6752d1f5006d6535db3`、`knownAdditionalHOLD: null`、`state: ROUTINE_FINAL_INPUT_OUTPUT_BINDING_NOT_PRIORITY_DISPATCH`）。
- **重複確認**: 既存全パック（優先45 `#686`〜`#711`、NOTICE ordinary 61 `#713`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、post-45 単一枠 `#732`/`#733`/`#734`/`#736`/`#737`、q3c 5 `#697`）および既存ブランチと **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 71/296 (`otherSlots[25]`) | `index_advisor|15` | PG 15.20 | `215967c3d1e2a333...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 72/296 (`otherSlots[26]`) | `index_advisor|16` | PG 16.16 | `e48ed9b195a4576b...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 73/296 (`otherSlots[27]`) | `index_advisor|17` | PG 17.12 | `18751ff51d0b33c6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 74/296 (`otherSlots[28]`) | `index_advisor|18` | PG 18.7 | `65bb78ee54d775c7...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 75/296 (`otherSlots[29]`) | `index_advisor|19` | PG 19.0 | `b5f90826b248f04a...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`a43b5aba5cfc5cf51f7bcb443365f74625c3172d`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-INDEX-ADVISOR`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-INDEX-ADVISOR-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-INDEX-ADVISOR-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-INDEX-ADVISOR-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-INDEX-ADVISOR-SOURCE-AND-SDK-AVAILABILITY` |
