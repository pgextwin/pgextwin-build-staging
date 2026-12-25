# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pguint|18..19, plan_filter|15..17`、通番 236..240/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#779`・`#781`（`pgtt|18..19`, `pguint|15..17`）の直後に続く、`pgextwin/private-prep@fe964464cff097b039bc685c1ef8e5b5ac9949d0` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[190..194]`（通番 236..240/296）**:
  - pguint|18..19 (github.com/petere/pguint 1.20260630 / 1.20260630 (commit 409259655a66ab51a4de76164ff27607b306361a)) and plan_filter|15..17 (github.com/pgexperts/pg_plan_filter 1.0.0 / v1.0.0 (commit c1afc73dacae8688456bdeef72ed6a3030c500ba))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#781`・優先45 `#686`〜`#711`・既存ブランチ等）と **同一レーン重複 0件**。別レーン PR `#713`・`#721` を含め **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 236/296 (`otherSlots[190]`) | `pguint|18` | PG 18.7 | `bfc09e2b69b1a8f3...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 237/296 (`otherSlots[191]`) | `pguint|19` | PG 19.0 | `11cc6f25638a431f...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 238/296 (`otherSlots[192]`) | `plan_filter|15` | PG 15.20 | `3260ed86ade82e4b...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 239/296 (`otherSlots[193]`) | `plan_filter|16` | PG 16.16 | `d6d917d67ec5e295...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 240/296 (`otherSlots[194]`) | `plan_filter|17` | PG 17.12 | `72dd501a1c5e762c...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`fe964464cff097b039bc685c1ef8e5b5ac9949d0`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PGUINT-PLAN-FILTER`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PGUINT-PLAN-FILTER-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PGUINT-PLAN-FILTER-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PGUINT-PLAN-FILTER-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PGUINT-PLAN-FILTER-SOURCE-AND-SDK-AVAILABILITY` |
