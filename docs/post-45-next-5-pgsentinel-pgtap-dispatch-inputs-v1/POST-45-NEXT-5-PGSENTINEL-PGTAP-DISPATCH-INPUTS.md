# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pgsentinel|18..19, pgtap|15..17`、通番 221..225/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#775`・`#776`（`pgq|18..19`, `pgsentinel|15..17`）の直後に続く、`pgextwin/private-prep@2290f72994d859375876081bc0966bd17f7724f6` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[175..179]`（通番 221..225/296）**:
  - pgsentinel|18..19 (github.com/pgsentinel/pgsentinel 1.5.2 / v1.5.2 (commit 145e73f738821b1fe36575c728635dd7aba26a6a)) and pgtap|15..17 (github.com/theory/pgtap 1.3.4 / v1.3.4 (commit 968eb53a33114e83042b3bdb0c664b5b80cf8bdf))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#776`・優先45 `#686`〜`#711`・既存ブランチ等）と **同一レーン重複 0件**。別レーン PR `#713`・`#721` を含め **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 221/296 (`otherSlots[175]`) | `pgsentinel|18` | PG 18.7 | `aab99f759a701235...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 222/296 (`otherSlots[176]`) | `pgsentinel|19` | PG 19.0 | `34f6475b6ea81d53...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 223/296 (`otherSlots[177]`) | `pgtap|15` | PG 15.20 | `be2cc4c3022b9511...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 224/296 (`otherSlots[178]`) | `pgtap|16` | PG 16.16 | `1d5a19ce133f4e0d...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 225/296 (`otherSlots[179]`) | `pgtap|17` | PG 17.12 | `f5efc48aeab82b10...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`2290f72994d859375876081bc0966bd17f7724f6`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PGSENTINEL-PGTAP`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PGSENTINEL-PGTAP-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PGSENTINEL-PGTAP-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PGSENTINEL-PGTAP-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PGSENTINEL-PGTAP-SOURCE-AND-SDK-AVAILABILITY` |
