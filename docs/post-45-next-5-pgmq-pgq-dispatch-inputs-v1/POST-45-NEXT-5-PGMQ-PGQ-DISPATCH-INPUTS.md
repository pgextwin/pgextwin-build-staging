# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pgmq|18..19`, `pgq|15..17`、通番 211..215/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#772`・`#774`（`pglogical|18..19`, `pgmq|15..17`）の直後に続く、`pgextwin/private-prep@1efc4b76ca84379e17223ad7cf1bdc207282ba1f` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[165..169]`（通番 211..215/296）**:
  - **`pgmq|18`, `pgmq|19`**（`github.com/pgmq/pgmq` `1.13.2` / `v1.13.2` / commit `51468f6ba2afeb4a4a9a67e9a532f37b590a0929`、`knownAdditionalHOLD: null`）
  - **`pgq|15`, `pgq|16`, `pgq|17`**（`github.com/pgq/pgq` `3.5.3` / `v3.5.3` / commit `77055f8267b86f0443e4257425d52bf1c3595a5c`、`knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#774`・優先45 `#686`〜`#711`・bridge/NOTICE consumer 12 `#714`/`#718`/`#720`・非収録補完6 `#716`・生成差分29 `#721`・plpgsql_check 5 `#723`・roaringbitmap 5 `#725`・HTTP 4版 `#726`・q3c 5 `#697`）および既存ブランチと **同一レーン重複 0件**。なお別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）に `pgmq|18..19`, `pgq|15..17` の5枠が含まれるが別レーン扱い（PR `#744`/`#757`〜`#761`/`#772`/`#774` 慣例に準拠し PR `#713` / NOTICEレーン非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 211/296 (`otherSlots[165]`) | `pgmq|18` | PG 18.7 | `9da22c42567292f5...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 212/296 (`otherSlots[166]`) | `pgmq|19` | PG 19.0 | `fe44456d73491f3f...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 213/296 (`otherSlots[167]`) | `pgq|15` | PG 15.20 | `0adb4a79d9795b55...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 214/296 (`otherSlots[168]`) | `pgq|16` | PG 16.16 | `c83c1814610e9c0c...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 215/296 (`otherSlots[169]`) | `pgq|17` | PG 17.12 | `5ebb189c4337bbbf...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`1efc4b76ca84379e17223ad7cf1bdc207282ba1f`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PGMQ-PGQ`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PGMQ-PGQ-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PGMQ-PGQ-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PGMQ-PGQ-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PGMQ-PGQ-SOURCE-AND-SDK-AVAILABILITY` |
