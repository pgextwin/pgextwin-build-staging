# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pglogical|18..19`, `pgmq|15..17`、通番 206..210/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#771`・`#772`（`pgfaceting|18..19`, `pglogical|15..17`）の直後に続く、`pgextwin/private-prep@1efc4b76ca84379e17223ad7cf1bdc207282ba1f` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[160..164]`（通番 206..210/296）**:
  - **`pglogical|18`, `pglogical|19`**（`github.com/2ndQuadrant/pglogical` `2.4.8` / `REL2_4_8` / commit `9a0e182745885ad0152ea387988c95a483396a81`、`knownAdditionalHOLD: null`）
  - **`pgmq|15`, `pgmq|16`, `pgmq|17`**（`github.com/pgmq/pgmq` `1.13.2` / `v1.13.2` / commit `51468f6ba2afeb4a4a9a67e9a532f37b590a0929`、`knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#772`・優先45 `#686`〜`#711`・bridge/NOTICE consumer 12 `#714`/`#718`/`#720`・非収録補完6 `#716`・生成差分29 `#721`・plpgsql_check 5 `#723`・roaringbitmap 5 `#725`・HTTP 4版 `#726`・q3c 5 `#697`）および既存ブランチと **同一レーン重複 0件**。なお別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）に `pglogical|18..19`, `pgmq|15..17` の5枠が含まれるが別レーン扱い（PR `#744`/`#757`〜`#761`/`#772` 慣例に準拠し PR `#713` / NOTICEレーン非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 206/296 (`otherSlots[160]`) | `pglogical|18` | PG 18.7 | `8273fb24d32ded92...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 207/296 (`otherSlots[161]`) | `pglogical|19` | PG 19.0 | `0199f3bfe8b98426...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 208/296 (`otherSlots[162]`) | `pgmq|15` | PG 15.20 | `3e542721c9dc740e...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 209/296 (`otherSlots[163]`) | `pgmq|16` | PG 16.16 | `7528bebe9676b7c7...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 210/296 (`otherSlots[164]`) | `pgmq|17` | PG 17.12 | `df2dbc48f6d82719...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`1efc4b76ca84379e17223ad7cf1bdc207282ba1f`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PGLOGICAL-PGMQ`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PGLOGICAL-PGMQ-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PGLOGICAL-PGMQ-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PGLOGICAL-PGMQ-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PGLOGICAL-PGMQ-SOURCE-AND-SDK-AVAILABILITY` |
