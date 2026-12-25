# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pgtt|18..19, pguint|15..17`、通番 231..235/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#778`・`#779`（`pgtap|18..19`, `pgtt|15..17`）の直後に続く、`pgextwin/private-prep@fe964464cff097b039bc685c1ef8e5b5ac9949d0` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[185..189]`（通番 231..235/296）**:
  - pgtt|18..19 (github.com/darold/pgtt 4.6 / v4.6 (commit c8730243ca993de96122641452a138f284ef0437)) and pguint|15..17 (github.com/petere/pguint 1.20260630 / 1.20260630 (commit 409259655a66ab51a4de76164ff27607b306361a))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#779`・優先45 `#686`〜`#711`・既存ブランチ等）と **同一レーン重複 0件**。別レーン PR `#713`・`#721` を含め **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 231/296 (`otherSlots[185]`) | `pgtt|18` | PG 18.7 | `cd495560595139e7...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 232/296 (`otherSlots[186]`) | `pgtt|19` | PG 19.0 | `c8ab889695b15f1d...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 233/296 (`otherSlots[187]`) | `pguint|15` | PG 15.20 | `2ec8a7e81adca7af...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 234/296 (`otherSlots[188]`) | `pguint|16` | PG 16.16 | `ea7c4b2c985c8d06...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 235/296 (`otherSlots[189]`) | `pguint|17` | PG 17.12 | `ede64851a4981a38...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`fe964464cff097b039bc685c1ef8e5b5ac9949d0`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PGTT-PGUINT`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PGTT-PGUINT-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PGTT-PGUINT-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PGTT-PGUINT-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PGTT-PGUINT-SOURCE-AND-SDK-AVAILABILITY` |
