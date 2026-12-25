# Step 3: 優先45行の次・単一枠 dispatch 5枠（`plan_filter|18, pldebugger|15..18`、通番 241..245/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#781`・`#784`（`pguint|18..19`, `plan_filter|15..17`）の直後に続く、`pgextwin/private-prep@1e463549701e7383b897917df7cb06de1bf41673` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[195..199]`（通番 241..245/296）**:
  - plan_filter|18 (github.com/pgexperts/pg_plan_filter 1.0.0 / v1.0.0 (commit c1afc73dacae8688456bdeef72ed6a3030c500ba)) and pldebugger|15..18 (github.com/EnterpriseDB/pldebugger 1.11 / v1.11 (commit 03e01d79e2e96972f543a3209f75ee5aca66957e))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#784`・優先45 `#686`〜`#711`・既存ブランチ等）と **同一レーン重複 0件**。なお別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）に `pldebugger|15, pldebugger|16, pldebugger|17, pldebugger|18` が含まれるが別レーン扱い（PR `#713` / NOTICEレーン非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 241/296 (`otherSlots[195]`) | `plan_filter|18` | PG 18.7 | `76206a1283d29891...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 242/296 (`otherSlots[196]`) | `pldebugger|15` | PG 15.20 | `31d8b876b4dedfa6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 243/296 (`otherSlots[197]`) | `pldebugger|16` | PG 16.16 | `05aa60f7756a3ac4...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 244/296 (`otherSlots[198]`) | `pldebugger|17` | PG 17.12 | `8225b336287e7772...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 245/296 (`otherSlots[199]`) | `pldebugger|18` | PG 18.7 | `9935d3cf1f8f2b31...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`1e463549701e7383b897917df7cb06de1bf41673`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PLAN-FILTER-PLDEBUGGER`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PLAN-FILTER-PLDEBUGGER-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PLAN-FILTER-PLDEBUGGER-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PLAN-FILTER-PLDEBUGGER-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PLAN-FILTER-PLDEBUGGER-SOURCE-AND-SDK-AVAILABILITY` |
