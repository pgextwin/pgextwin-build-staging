# Step 3: 優先45行の次・単一枠 dispatch 5枠（`credcheck|15..19`、通番 51..55/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`otherSlots[0..4]` = `anon|15..19`、通番 46..50/296）の直後に続く、`pgextwin/private-prep@78ea2a3bb14d02b5716848bf089a1f1bf3a8144a` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[5..9]`（通番 51..55/296）**: **`credcheck|15`, `credcheck|16`, `credcheck|17`, `credcheck|18`, `credcheck|19`**（`github.com/HexaCluster/credcheck` `v6.0` / commit `ac9127dfe0892579a42bd2255638f9948074a151`、`knownAdditionalHOLD: null`、`state: ROUTINE_FINAL_INPUT_OUTPUT_BINDING_NOT_PRIORITY_DISPATCH`）。
- **重複確認**: 優先45（`#686`〜`#711`）、NOTICE ordinary 61（`#713`）、bridge/NOTICE consumer 12（`#714`/`#718`/`#720`）、非収録補完6（`#716`）、生成差分29（`#721`）、plpgsql_check 5（`#723`）、roaringbitmap 5（`#725`）、HTTP 4版（`#726`）、anon 5（`#732`）、q3c 5（`#697`）および既存ブランチと **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 51/296 (`otherSlots[5]`) | `credcheck|15` | PG 15.20 | `e3b0967e4595a935...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 52/296 (`otherSlots[6]`) | `credcheck|16` | PG 16.16 | `13f59f2e95d29c85...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 53/296 (`otherSlots[7]`) | `credcheck|17` | PG 17.12 | `0de6903950ece5d6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 54/296 (`otherSlots[8]`) | `credcheck|18` | PG 18.7 | `bebf694995a0f0b6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 55/296 (`otherSlots[9]`) | `credcheck|19` | PG 19.0 | `9f87278828454bb3...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`78ea2a3bb14d02b5716848bf089a1f1bf3a8144a`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-CREDCHECK`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-CREDCHECK-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-CREDCHECK-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-CREDCHECK-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-GITHUB-HEXACLUSTER-CREDCHECK-V6-0-AND-SDK-AVAILABILITY` |
