<!-- v2 live-HEAD refresh superseding Draft PR #737 (prior candidate HEAD: a43b5aba5cfc5cf51f7bcb443365f74625c3172d) -->
> **v2 Live HEAD Refresh Notice**: This pack supersedes Draft PR `#737` (`rehearsal/post-45-next-5-hypopg-dispatch-inputs-v1`, prior `candidate/final-296-v1` HEAD `a43b5aba5cfc5cf51f7bcb443365f74625c3172d`) and refreshes all 5 `hypopg` slots (`hypopg|15..19`, `otherSlots[20..24]`, `seq 66–70`) to live `candidate/final-296-v1` HEAD `0d0466ff893e698530e941187f01b8a71a47b7c1` (`pgextwin-build-staging` `main` `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`, Actions `single-slot-final.yml` `50/71` success). Live `single-slot-final.yml` / `single-slot-final.py` still do not accept or wire `otherSlots` (`hypopg|15..19`, `ready 0/5`, `NO_GO_HOLD`). Duplicate check: `0` v2 duplicates, `0` overlap with `dot` `seq 37–45` or Draft PRs `#800`–`#806`.

# Step 3: 優先45行の次・単一枠 dispatch 5枠（`hypopg|15..19`、通番 66..70/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon|15..19`）・PR `#733`（`credcheck|15..19`）・PR `#734`（`duckdb_fdw|15..19`）・PR `#736`（`h3|15..19`）の直後に続く、`pgextwin/private-prep@0d0466ff893e698530e941187f01b8a71a47b7c1` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[20..24]`（通番 66..70/296）**: **`hypopg|15`, `hypopg|16`, `hypopg|17`, `hypopg|18`, `hypopg|19`**（`github.com/HypoPG/hypopg` `1.4.6` / commit `32e0f751ef2bda3fa94ad1385604bf50b968d6f0`、`knownAdditionalHOLD: null`、`state: ROUTINE_FINAL_INPUT_OUTPUT_BINDING_NOT_PRIORITY_DISPATCH`）。
- **重複確認**: 同一レーン（`post-45` 単一枠パック `#732`/`#733`/`#734`/`#736`、優先45 `#686`〜`#711`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、q3c 5 `#697`）および既存ブランチと **重複 0件**（注: `hypopg|15..19` は別目的の NOTICE 閉包レーン PR `#713` にも対象枠として含まれるが、本パックは `otherSlots[20..24]` の `single-slot-final.yml` 単一枠直接入力パックであり PR `#713`・NOTICE・dot・agy 領域には未接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 66/296 (`otherSlots[20]`) | `hypopg|15` | PG 15.20 | `cd7a847114833e73...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 67/296 (`otherSlots[21]`) | `hypopg|16` | PG 16.16 | `f19a1aed9224537e...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 68/296 (`otherSlots[22]`) | `hypopg|17` | PG 17.12 | `44010f6279aa6aa7...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 69/296 (`otherSlots[23]`) | `hypopg|18` | PG 18.7 | `30d09b9609b2c24f...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 70/296 (`otherSlots[24]`) | `hypopg|19` | PG 19.0 | `7404f4657007b90a...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`0d0466ff893e698530e941187f01b8a71a47b7c1`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-HYPOPG`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-HYPOPG-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-HYPOPG-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-HYPOPG-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-HYPOPG-SOURCE-AND-SDK-AVAILABILITY` |
