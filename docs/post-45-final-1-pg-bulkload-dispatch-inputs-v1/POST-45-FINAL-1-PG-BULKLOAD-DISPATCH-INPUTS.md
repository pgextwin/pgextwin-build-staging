# Step 3: 優先45行の次・単一枠 dispatch 最終1枠（`pg_bulkload|18`、通番 296/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#796`・`#798`（`wal2json|16..19`, `pllua|16`；`otherSlots[244..248]` `q3c|15..19` は既存ドラフトPR `#697` 収録済みのため除外）に続く、`pgextwin/private-prep@5e99f553bb42f4d796d2ef8715756ea7c004b821` `metadata/final-private-prep/slot-plan.json` の残余最終1枠 **`otherSlots[250]`（通番 296/296）**:
  - pg_bulkload|18 (github.com/ossc-db/pg_bulkload 3.1.23 / VERSION3_1_23 (commit 7e12cbee7afabf3a0fbdf12d62d6989e294d160e))（`knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#798`・PR `#697`・PR `#723`・優先45 `#686`〜`#711`・既存ブランチ等）と **同一レーン重複 0件**。別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）および PR `#721` とも **重複 0件**。

## 対象1枠と ready 判定（**ready 0/1 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 296/296 (`otherSlots[250]`) | `pg_bulkload|18` | PG 18.7 | `fd65977e3c7d7969...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 1枠 = 6項目）**: Fixed **2項目**（`expected_commit`=`5e99f553bb42f4d796d2ef8715756ea7c004b821`, `slot`=`pg_bulkload|18`） / Null **4項目**（`mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **8項目**（`actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PG-BULKLOAD`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PG-BULKLOAD-1` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PG-BULKLOAD-1-SLOT-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PG-BULKLOAD-1` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PG-BULKLOAD-SOURCE-AND-SDK-AVAILABILITY` |
