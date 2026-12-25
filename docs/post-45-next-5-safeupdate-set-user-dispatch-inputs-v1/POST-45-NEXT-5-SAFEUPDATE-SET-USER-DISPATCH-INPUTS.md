# Step 3: 優先45行の次・単一枠 dispatch 5枠（`safeupdate|19, set_user|15..18`、通番 261..265/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#788`・`#789`（`powa|19`, `safeupdate|15..18`）の直後に続く、`pgextwin/private-prep@082a8c40e66114c6e66d4b5021c5f600db5232d8` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[215..219]`（通番 261..265/296）**:
  - safeupdate|19 (github.com/eradman/pg-safeupdate 1.7 / 1.7 (commit 37dbc9c4acf5e2504adf2b218e9c6b41751022f3)) and set_user|15..18 (github.com/pgaudit/set_user 4.3.0 / REL4_3_0 (commit 45fc481de6874c2afc5199d7efbd2e32c66d702e))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#789`・優先45 `#686`〜`#711`・PR `#723`/`#725`/`#726`/`#697`・既存ブランチ等）と **同一レーン重複 0件**。なお別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）に `set_user|15, set_user|16, set_user|17, set_user|18` が含まれるが別レーン扱い（PR `#713` / NOTICEレーン非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 261/296 (`otherSlots[215]`) | `safeupdate|19` | PG 19.0 | `35516dfb95742ea4...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 262/296 (`otherSlots[216]`) | `set_user|15` | PG 15.20 | `f0ed138d0517ee46...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 263/296 (`otherSlots[217]`) | `set_user|16` | PG 16.16 | `12ebf9b9ad9d5881...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 264/296 (`otherSlots[218]`) | `set_user|17` | PG 17.12 | `1c8db1f0a71900a4...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 265/296 (`otherSlots[219]`) | `set_user|18` | PG 18.7 | `79c90fde0e8e9f1f...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`082a8c40e66114c6e66d4b5021c5f600db5232d8`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-SAFEUPDATE-SET-USER`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-SAFEUPDATE-SET-USER-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-SAFEUPDATE-SET-USER-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-SAFEUPDATE-SET-USER-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-SAFEUPDATE-SET-USER-SOURCE-AND-SDK-AVAILABILITY` |
