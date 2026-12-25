# Step 3: 優先45行の次・単一枠 dispatch 5枠（`vector|16..19, wal2json|15`、通番 281..285/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#793`・`#794`（`tdigest|19`, `timescaledb|16..18`, `vector|15`）の直後に続く、`pgextwin/private-prep@5e99f553bb42f4d796d2ef8715756ea7c004b821` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[235..239]`（通番 281..285/296）**:
  - vector|16..19 (github.com/pgvector/pgvector 1.0.0 / v1.0.0 (commit 5ffa949c3f286ec8fe3b37ec4c17dd24d2522afc)) and wal2json|15 (github.com/eulerto/wal2json 2.7 / wal2json_2_7 (commit 1fd8720d0145fba505822727c30cf0c5cc96f66f))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#794`・優先45 `#686`〜`#711`・PR `#723`/`#725`/`#726`/`#697`・既存ブランチ等）と **同一レーン重複 0件**。別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）および PR `#721` とも **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 281/296 (`otherSlots[235]`) | `vector|16` | PG 16.16 | `5c180653b9dfffa5...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 282/296 (`otherSlots[236]`) | `vector|17` | PG 17.12 | `05696d5ce917a246...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 283/296 (`otherSlots[237]`) | `vector|18` | PG 18.7 | `05d0794da3d5d209...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 284/296 (`otherSlots[238]`) | `vector|19` | PG 19.0 | `bc9c2164a64ad601...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 285/296 (`otherSlots[239]`) | `wal2json|15` | PG 15.20 | `9d071322adc641b6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`5e99f553bb42f4d796d2ef8715756ea7c004b821`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-VECTOR-WAL2JSON`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-VECTOR-WAL2JSON-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-VECTOR-WAL2JSON-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-VECTOR-WAL2JSON-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-VECTOR-WAL2JSON-SOURCE-AND-SDK-AVAILABILITY` |
