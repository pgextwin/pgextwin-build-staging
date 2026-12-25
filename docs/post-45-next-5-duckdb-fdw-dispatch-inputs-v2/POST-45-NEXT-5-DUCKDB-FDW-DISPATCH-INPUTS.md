<!-- v2 live-HEAD refresh superseding Draft PR #734 (prior candidate HEAD: a7a9b2f94b92dbc5682e54308cb51ff25897b4c6) -->
> **v2 Live HEAD Refresh Notice**: This pack supersedes Draft PR `#734` (`rehearsal/post-45-next-5-duckdb-fdw-dispatch-inputs-v1`, prior `candidate/final-296-v1` HEAD `a7a9b2f94b92dbc5682e54308cb51ff25897b4c6`) and refreshes all 5 `duckdb_fdw` slots (`duckdb_fdw|15..19`, `otherSlots[10..14]`, `seq 56–60`) to live `candidate/final-296-v1` HEAD `0d0466ff893e698530e941187f01b8a71a47b7c1` (`pgextwin-build-staging` `main` `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`, Actions `single-slot-final.yml` `50/70` success). Live `single-slot-final.yml` / `single-slot-final.py` still do not accept or wire `otherSlots` (`duckdb_fdw|15..19`, `ready 0/5`, `NO_GO_HOLD`). Duplicate check: `0` v2 duplicates, `0` overlap with `dot` `seq 37–45` or Draft PRs `#800`–`#804`.

# Step 3: 優先45行の次・単一枠 dispatch 5枠（`duckdb_fdw|15..19`、通番 56..60/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`otherSlots[0..4]` = `anon|15..19`）・PR `#733`（`otherSlots[5..9]` = `credcheck|15..19`）の直後に続く、`pgextwin/private-prep@0d0466ff893e698530e941187f01b8a71a47b7c1` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[10..14]`（通番 56..60/296）**: **`duckdb_fdw|15`, `duckdb_fdw|16`, `duckdb_fdw|17`, `duckdb_fdw|18`, `duckdb_fdw|19`**（`github.com/alitrack/duckdb_fdw` `v2.0.2` / commit `4c444d19f80eace50bc09fa3ec766e8ca2cf667d`、`knownAdditionalHOLD: null`、`state: ROUTINE_FINAL_INPUT_OUTPUT_BINDING_NOT_PRIORITY_DISPATCH`）。
- **重複確認**: 優先45（`#686`〜`#711`）、NOTICE ordinary 61（`#713`）、bridge/NOTICE consumer 12（`#714`/`#718`/`#720`）、非収録補完6（`#716`）、生成差分29（`#721`）、plpgsql_check 5（`#723`）、roaringbitmap 5（`#725`）、HTTP 4版（`#726`）、anon 5（`#732`）、credcheck 5（`#733`）、q3c 5（`#697`）および既存ブランチと **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 56/296 (`otherSlots[10]`) | `duckdb_fdw|15` | PG 15.20 | `cb7033f7cfbc30c3...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 57/296 (`otherSlots[11]`) | `duckdb_fdw|16` | PG 16.16 | `3318e1c0cc7186f6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 58/296 (`otherSlots[12]`) | `duckdb_fdw|17` | PG 17.12 | `a05fd312d0c0596c...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 59/296 (`otherSlots[13]`) | `duckdb_fdw|18` | PG 18.7 | `1fdded5edd61f8b9...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 60/296 (`otherSlots[14]`) | `duckdb_fdw|19` | PG 19.0 | `949fdad43b10c7a6...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`0d0466ff893e698530e941187f01b8a71a47b7c1`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-DUCKDB-FDW`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-DUCKDB-FDW-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-DUCKDB-FDW-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-DUCKDB-FDW-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-DUCKDB-FDW-SOURCE-LIBDUCKDB-AND-SDK-AVAILABILITY` |
