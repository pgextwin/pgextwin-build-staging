# Step 3: 優先45行の次・単一枠 dispatch 5枠（`orafce|15..19`、通番 86..90/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon`）・`#733`（`credcheck`）・`#734`（`duckdb_fdw`）・`#736`（`h3`）・`#737`（`hypopg`）・`#738`（`index_advisor`）・`#740`（`ip4r`）・`#741`（`odbc_fdw`）の直後に続く、`pgextwin/private-prep@8b529f2d92dd2a166b5bb9468aff2584f4d83e3b` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[40..44]`（通番 86..90/296）**: **`orafce|15`, `orafce|16`, `orafce|17`, `orafce|18`, `orafce|19`**（`github.com/orafce/orafce` `4.17.3` / `VERSION_4_17_3` / commit `c03eefe5fcfe59c4a5b564676be3ffb33e191e5d`、`knownAdditionalHOLD: null`、`state: ROUTINE_FINAL_INPUT_OUTPUT_BINDING_NOT_PRIORITY_DISPATCH`）。
- **重複確認**: 同レーン既存パック（優先45 `#686`〜`#711`、post-45 単一枠 `#732`/`#733`/`#734`/`#736`/`#737`/`#738`/`#740`/`#741`、bridge/NOTICE consumer 12 `#714`/`#718`/`#720`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、q3c 5 `#697`）および既存ブランチと **同レーン重複 0件**。
- **別レーン注記**: `orafce|15..19` は別レーンである NOTICE-83 閉包 ordinary 61枠パック（PR `#713`）にも含まれますが、本パックは独立した post-45 `single-slot-final.yml` 単一枠 dispatch 直接入力パック（`otherSlots[40..44]`）であり、PR `#713` および NOTICE / dot / agy 領域には一切触れていません。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 86/296 (`otherSlots[40]`) | `orafce|15` | PG 15.20 | `c579dfd1469c2eba...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 87/296 (`otherSlots[41]`) | `orafce|16` | PG 16.16 | `9aa04918192bd062...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 88/296 (`otherSlots[42]`) | `orafce|17` | PG 17.12 | `d07c940d1d37fb74...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 89/296 (`otherSlots[43]`) | `orafce|18` | PG 18.7 | `6b54c97af3a7ab93...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 90/296 (`otherSlots[44]`) | `orafce|19` | PG 19.0 | `d291efcc12986ad1...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`8b529f2d92dd2a166b5bb9468aff2584f4d83e3b`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-ORAFCE`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-ORAFCE-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-ORAFCE-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-ORAFCE-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-ORAFCE-SOURCE-AND-SDK-AVAILABILITY` |
