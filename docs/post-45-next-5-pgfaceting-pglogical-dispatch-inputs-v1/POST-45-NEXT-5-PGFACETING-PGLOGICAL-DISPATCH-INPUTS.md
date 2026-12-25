# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pgfaceting|18..19`, `pglogical|15..17`、通番 201..205/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#769`・`#771`（`pgbouncer_fdw|18..19`, `pgfaceting|15..17`）の直後に続く、`pgextwin/private-prep@1efc4b76ca84379e17223ad7cf1bdc207282ba1f` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[155..159]`（通番 201..205/296）**:
  - **`pgfaceting|18`, `pgfaceting|19`**（`github.com/cybertec-postgresql/pgfaceting` `0.2.0` / `v0.2.0` / commit `753be8ee758c775af4c64e7794f8083a5d3960a5`、`knownAdditionalHOLD: null`）
  - **`pglogical|15`, `pglogical|16`, `pglogical|17`**（`github.com/2ndQuadrant/pglogical` `2.4.8` / `REL2_4_8` / commit `9a0e182745885ad0152ea387988c95a483396a81`、`knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#771`・優先45 `#686`〜`#711`・bridge/NOTICE consumer 12 `#714`/`#718`/`#720`・非収録補完6 `#716`・生成差分29 `#721`・plpgsql_check 5 `#723`・roaringbitmap 5 `#725`・HTTP 4版 `#726`・q3c 5 `#697`）および既存ブランチと **同一レーン重複 0件**。なお別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）に `pglogical|15..17` が含まれるが別レーン扱い（PR `#744`/`#757`〜`#761` 慣例に準拠し PR `#713` / NOTICEレーン非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 201/296 (`otherSlots[155]`) | `pgfaceting|18` | PG 18.7 | `e1e5d91be7de9547...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 202/296 (`otherSlots[156]`) | `pgfaceting|19` | PG 19.0 | `87e9ac0cef201f12...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 203/296 (`otherSlots[157]`) | `pglogical|15` | PG 15.20 | `57c66de684576bf9...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 204/296 (`otherSlots[158]`) | `pglogical|16` | PG 16.16 | `4d83140024cf63b4...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 205/296 (`otherSlots[159]`) | `pglogical|17` | PG 17.12 | `2d34e49419c2f21d...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`1efc4b76ca84379e17223ad7cf1bdc207282ba1f`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PGFACETING-PGLOGICAL`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PGFACETING-PGLOGICAL-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PGFACETING-PGLOGICAL-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PGFACETING-PGLOGICAL-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PGFACETING-PGLOGICAL-SOURCE-AND-SDK-AVAILABILITY` |
