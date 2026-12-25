<!-- v2 live-HEAD refresh superseding Draft PR #736 (prior candidate HEAD: a7a9b2f94b92dbc5682e54308cb51ff25897b4c6) -->
> **v2 Live HEAD Refresh Notice**: This pack supersedes Draft PR `#736` (`rehearsal/post-45-next-5-h3-dispatch-inputs-v1`, prior `candidate/final-296-v1` HEAD `a7a9b2f94b92dbc5682e54308cb51ff25897b4c6`) and refreshes all 5 `h3` slots (`h3|15..19`, `otherSlots[15..19]`, `seq 61–65`) to live `candidate/final-296-v1` HEAD `0d0466ff893e698530e941187f01b8a71a47b7c1` (`pgextwin-build-staging` `main` `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`, Actions `single-slot-final.yml` `50/70` success). Live `single-slot-final.yml` / `single-slot-final.py` still do not accept or wire `otherSlots` (`h3|15..19`, `ready 0/5`, `NO_GO_HOLD`). Duplicate check: `0` v2 duplicates, `0` overlap with `dot` `seq 37–45` or Draft PRs `#800`–`#805`.

# Step 3: 優先45行の次・単一枠 dispatch 5枠（`h3|15..19`、通番 61..65/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`（`anon|15..19`）・PR `#733`（`credcheck|15..19`）・PR `#734`（`duckdb_fdw|15..19`）の直後に続く、`pgextwin/private-prep@0d0466ff893e698530e941187f01b8a71a47b7c1` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[15..19]`（通番 61..65/296）**: **`h3|15`, `h3|16`, `h3|17`, `h3|18`, `h3|19`**（`github.com/zachasme/h3-pg` `04227cb62a7338eb2a655fff875b125de2f043f4` / commit `04227cb62a7338eb2a655fff875b125de2f043f4`、`knownAdditionalHOLD: null`、`state: ROUTINE_FINAL_INPUT_OUTPUT_BINDING_NOT_PRIORITY_DISPATCH`）。
- **重複確認**: 同一レーン（`post-45` 単一枠パック `#732`/`#733`/`#734`、優先45 `#686`〜`#711`、非収録補完6 `#716`、生成差分29 `#721`、plpgsql_check 5 `#723`、roaringbitmap 5 `#725`、HTTP 4版 `#726`、q3c 5 `#697`）および既存ブランチと **重複 0件**（注: `h3|15..19` は別目的の NOTICE 閉包レーン PR `#713` にも対象枠として含まれるが、本パックは `otherSlots[15..19]` の `single-slot-final.yml` 単一枠直接入力パックであり PR `#713`・NOTICE・dot・agy 領域には未接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 61/296 (`otherSlots[15]`) | `h3|15` | PG 15.20 | `4e44a84a5e866841...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 62/296 (`otherSlots[16]`) | `h3|16` | PG 16.16 | `7612a916f8126355...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 63/296 (`otherSlots[17]`) | `h3|17` | PG 17.12 | `9e5199eb12d7a1e0...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 64/296 (`otherSlots[18]`) | `h3|18` | PG 18.7 | `449f8032697ead80...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 65/296 (`otherSlots[19]`) | `h3|19` | PG 19.0 | `c6834e63f0da726b...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`0d0466ff893e698530e941187f01b8a71a47b7c1`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-H3`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-H3-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-H3-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-H3-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-H3-PG-SOURCE-AND-SDK-AVAILABILITY` |
