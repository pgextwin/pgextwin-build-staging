# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pgtap|18..19, pgtt|15..17`、通番 226..230/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#776`・`#778`（`pgsentinel|18..19`, `pgtap|15..17`）の直後に続く、`pgextwin/private-prep@2290f72994d859375876081bc0966bd17f7724f6` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[180..184]`（通番 226..230/296）**:
  - pgtap|18..19 (github.com/theory/pgtap 1.3.4 / v1.3.4 (commit 968eb53a33114e83042b3bdb0c664b5b80cf8bdf)) and pgtt|15..17 (github.com/darold/pgtt 4.6 / v4.6 (commit c8730243ca993de96122641452a138f284ef0437))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#778`・優先45 `#686`〜`#711`・既存ブランチ等）と **同一レーン重複 0件**。別レーン PR `#713`・`#721` を含め **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 226/296 (`otherSlots[180]`) | `pgtap|18` | PG 18.7 | `9257078f3ca22d31...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 227/296 (`otherSlots[181]`) | `pgtap|19` | PG 19.0 | `68d355547e791387...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 228/296 (`otherSlots[182]`) | `pgtt|15` | PG 15.20 | `364983df44aacdf2...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 229/296 (`otherSlots[183]`) | `pgtt|16` | PG 16.16 | `a89f1f7cdd8cdd04...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 230/296 (`otherSlots[184]`) | `pgtt|17` | PG 17.12 | `ff38455e30daee57...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`2290f72994d859375876081bc0966bd17f7724f6`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PGTAP-PGTT`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PGTAP-PGTT-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PGTAP-PGTT-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PGTAP-PGTT-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PGTAP-PGTT-SOURCE-AND-SDK-AVAILABILITY` |
