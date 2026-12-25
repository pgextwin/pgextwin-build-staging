# Step 3: 優先45行の次・単一枠 dispatch 5枠（`powa|19, safeupdate|15..18`、通番 256..260/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#786`・`#788`（`pldebugger|19`, `powa|15..18`）の直後に続く、`pgextwin/private-prep@1e463549701e7383b897917df7cb06de1bf41673` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[210..214]`（通番 256..260/296）**:
  - powa|19 (github.com/powa-team/powa-archivist 5.3.0 / REL_5_3_0 (commit 1b30dc3a839eec10336f87f4251add7d80836f9b)) and safeupdate|15..18 (github.com/eradman/pg-safeupdate 1.7 / 1.7 (commit 37dbc9c4acf5e2504adf2b218e9c6b41751022f3))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#788`・優先45 `#686`〜`#711`・PR `#723`/`#725`/`#726`/`#697`・既存ブランチ等）と **同一レーン重複 0件**。別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）および PR `#721` とも **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 256/296 (`otherSlots[210]`) | `powa|19` | PG 19.0 | `bf19cc021b9ca56a...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 257/296 (`otherSlots[211]`) | `safeupdate|15` | PG 15.20 | `3f60e1ebea8582d9...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 258/296 (`otherSlots[212]`) | `safeupdate|16` | PG 16.16 | `2073ca243ef6facb...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 259/296 (`otherSlots[213]`) | `safeupdate|17` | PG 17.12 | `e0451a82e6613c18...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 260/296 (`otherSlots[214]`) | `safeupdate|18` | PG 18.7 | `6821ef5041cc1387...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`1e463549701e7383b897917df7cb06de1bf41673`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-POWA-SAFEUPDATE`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-POWA-SAFEUPDATE-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-POWA-SAFEUPDATE-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-POWA-SAFEUPDATE-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-POWA-SAFEUPDATE-SOURCE-AND-SDK-AVAILABILITY` |
