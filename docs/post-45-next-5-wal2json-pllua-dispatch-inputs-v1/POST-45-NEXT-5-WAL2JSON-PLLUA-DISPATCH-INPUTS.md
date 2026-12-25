# Step 3: 優先45行の次・単一枠 dispatch 5枠（`wal2json|16..19, pllua|16`、通番 286..289・295/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#794`・`#796`（`vector|16..19`, `wal2json|15`）の直後に続く、`pgextwin/private-prep@5e99f553bb42f4d796d2ef8715756ea7c004b821` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[240..243]`（通番 286..289/296）および `otherSlots[249]`（通番 295/296）**（`otherSlots[244..248]` `q3c|15..19` は既存ドラフトPR `#697` HEAD `cfbfb7785742de2b9e5004a675e8940f5eb9a0cb` に収録済みかつ `knownAdditionalHOLD=Q3C_CORRESPONDING_SOURCE_OWNER_DECISION_SEPARATE` のため除外）:
  - wal2json|16..19 (github.com/eulerto/wal2json 2.7 / wal2json_2_7 (commit 1fd8720d0145fba505822727c30cf0c5cc96f66f)) and pllua|16 (github.com/pllua/pllua 2.0.12 / REL_2_0_12 (commit 92fe71f07a1ce82e0b75d61167f22b502e758cce))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#796`・PR `#697` `q3c|15..19`・PR `#723` `plpgsql_check|15..19`・優先45 `#686`〜`#711`・既存ブランチ等）と **同一レーン重複 0件**（`otherSlots[244..248]` `q3c|15..19` は PR `#697` 既収録のためスキップ）。別レーン PR `#713` および PR `#721` とも **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 286/296 (`otherSlots[240]`) | `wal2json|16` | PG 16.16 | `e97731e2d6b08df8...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 287/296 (`otherSlots[241]`) | `wal2json|17` | PG 17.12 | `79d61b740b8dd402...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 288/296 (`otherSlots[242]`) | `wal2json|18` | PG 18.7 | `2d921b753728d45d...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 289/296 (`otherSlots[243]`) | `wal2json|19` | PG 19.0 | `ea6d3085950f8ee4...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 295/296 (`otherSlots[249]`) | `pllua|16` | PG 16.16 | `79c08380491b805e...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`5e99f553bb42f4d796d2ef8715756ea7c004b821`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-WAL2JSON-PLLUA`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-WAL2JSON-PLLUA-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-WAL2JSON-PLLUA-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-WAL2JSON-PLLUA-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-WAL2JSON-PLLUA-SOURCE-AND-SDK-AVAILABILITY` |
