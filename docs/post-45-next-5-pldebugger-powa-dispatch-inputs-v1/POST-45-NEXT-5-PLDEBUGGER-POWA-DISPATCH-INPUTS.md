# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pldebugger|19, powa|15..18`、通番 246・252..255/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#784`・`#786`（`plan_filter|18`, `pldebugger|15..18`）の直後に続く、`pgextwin/private-prep@1e463549701e7383b897917df7cb06de1bf41673` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[200]`（通番 246/296）および `otherSlots[206..209]`（通番 252..255/296）**（`otherSlots[201..205]` `plpgsql_check|15..19` は既存ドラフトPR `#723` HEAD `a43b9254a14d2b733b4056f7ac856ce2b81a4336` に収録済みのため除外）:
  - pldebugger|19 (github.com/EnterpriseDB/pldebugger 1.11 / v1.11 (commit 03e01d79e2e96972f543a3209f75ee5aca66957e)) and powa|15..18 (github.com/powa-team/powa-archivist 5.3.0 / REL_5_3_0 (commit 1b30dc3a839eec10336f87f4251add7d80836f9b))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#786`・PR `#723` `plpgsql_check|15..19`・優先45 `#686`〜`#711`・既存ブランチ等）と **同一レーン重複 0件**（`otherSlots[201..205]` `plpgsql_check|15..19` は PR `#723` 既収録のためスキップ）。なお別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）に `pldebugger|19` が含まれるが別レーン扱い（PR `#713` / NOTICEレーン非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 246/296 (`otherSlots[200]`) | `pldebugger|19` | PG 19.0 | `0e3025418c6e3524...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 252/296 (`otherSlots[206]`) | `powa|15` | PG 15.20 | `6539ca8269e0a709...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 253/296 (`otherSlots[207]`) | `powa|16` | PG 16.16 | `9329b07eff57a262...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 254/296 (`otherSlots[208]`) | `powa|17` | PG 17.12 | `c967b09ca860d806...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 255/296 (`otherSlots[209]`) | `powa|18` | PG 18.7 | `871cbb286d1b2ea0...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`1e463549701e7383b897917df7cb06de1bf41673`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PLDEBUGGER-POWA`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PLDEBUGGER-POWA-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PLDEBUGGER-POWA-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PLDEBUGGER-POWA-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PLDEBUGGER-POWA-SOURCE-AND-SDK-AVAILABILITY` |
