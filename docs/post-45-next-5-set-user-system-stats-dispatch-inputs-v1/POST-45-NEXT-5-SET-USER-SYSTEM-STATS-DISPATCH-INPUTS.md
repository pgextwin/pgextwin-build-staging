# Step 3: 優先45行の次・単一枠 dispatch 5枠（`set_user|19, system_stats|15..18`、通番 266..270/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#789`・`#790`（`safeupdate|19`, `set_user|15..18`）の直後に続く、`pgextwin/private-prep@082a8c40e66114c6e66d4b5021c5f600db5232d8` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[220..224]`（通番 266..270/296）**:
  - set_user|19 (github.com/pgaudit/set_user 4.3.0 / REL4_3_0 (commit 45fc481de6874c2afc5199d7efbd2e32c66d702e)) and system_stats|15..18 (github.com/EnterpriseDB/system_stats 4.1 / v4.1 (commit 30be419e34f88e55b70b47aadeed619828450710))（いずれも `knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#790`・優先45 `#686`〜`#711`・PR `#723`/`#725`/`#726`/`#697`・既存ブランチ等）と **同一レーン重複 0件**。なお別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）に `set_user|19` が含まれるが別レーン扱い（PR `#713` / NOTICEレーン非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 266/296 (`otherSlots[220]`) | `set_user|19` | PG 19.0 | `9daf450c2d26d358...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 267/296 (`otherSlots[221]`) | `system_stats|15` | PG 15.20 | `c15df058e4e6446d...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 268/296 (`otherSlots[222]`) | `system_stats|16` | PG 16.16 | `79694673bc00b405...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 269/296 (`otherSlots[223]`) | `system_stats|17` | PG 17.12 | `abd081402a754d56...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 270/296 (`otherSlots[224]`) | `system_stats|18` | PG 18.7 | `7873eb63d8aa75f5...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`082a8c40e66114c6e66d4b5021c5f600db5232d8`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-SET-USER-SYSTEM-STATS`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-SET-USER-SYSTEM-STATS-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-SET-USER-SYSTEM-STATS-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-SET-USER-SYSTEM-STATS-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-SET-USER-SYSTEM-STATS-SOURCE-AND-SDK-AVAILABILITY` |
