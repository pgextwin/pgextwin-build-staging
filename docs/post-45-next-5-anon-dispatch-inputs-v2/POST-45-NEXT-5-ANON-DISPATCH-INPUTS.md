<!-- v2 live-HEAD refresh superseding Draft PR #732 (prior candidate HEAD: 751667b3af54c39c1b8a8a5ba7e0cb0c4e99f1ff) -->
> **v2 Live HEAD Refresh Notice**: This pack supersedes Draft PR `#732` (`rehearsal/post-45-next-5-anon-dispatch-inputs-v1`, prior `candidate/final-296-v1` HEAD `751667b3af54c39c1b8a8a5ba7e0cb0c4e99f1ff`) and refreshes all 5 `anon` slots (`anon|15..19`, `otherSlots[0..4]`, `seq 46–50`) to live `candidate/final-296-v1` HEAD `e279daef4006d241b5699b9bafdac55cad26cd0f` (`pgextwin-build-staging` `main` `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`, Actions `single-slot-final.yml` `46/67` success). Live `single-slot-final.yml` / `single-slot-final.py` still do not accept or wire `otherSlots` (`anon|15..19`, `ready 0/5`, `NO_GO_HOLD`). Duplicate check: `0` v2 duplicates, `0` overlap with `dot` `seq 37–45`, Draft PR `#800`, Draft PR `#801`, or Draft PR `#802`.

# Step 3: 優先45行の次・単一枠 dispatch 5枠（`anon|15..19`）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **固定優先順の終端確認**: PR `#592` および `pgextwin/private-prep@e279daef4006d241b5699b9bafdac55cad26cd0f` `metadata/final-private-prep/slot-plan.json` の `actions[]` は **45行**（`seq 1` `pg_tle|17` 〜 `seq 45` `timeseries|18`）で終了し、全45行とも既存の固定入力パック（`#686`/`#688`/`#690`/`#692`〜`#696`/`#698`〜`#711`）で網羅済み。
- **次5枠の選定出典**: `slot-plan.json` の残り251枠 `otherSlots[0..250]` の先頭5枠（通番 `46..50/296`）である **`anon|15`, `anon|16`, `anon|17`, `anon|18`, `anon|19`**（`dalibo/postgresql_anonymizer` `3.4.0` / commit `af44448668924dbe4c9b952ef7cc4ccf8b7091b3`、`knownAdditionalHOLD: null`）。
- **既存パックとの重複確認**: 優先45（`#686`〜`#711`）、NOTICE ordinary 61（`#713`）、bridge/NOTICE consumer 12（`#714`/`#718`/`#720`）、非収録補完6（`#716`）、生成差分29（`#721`）、plpgsql_check 5（`#723`）、roaringbitmap 5（`#725`）、HTTP 4版（`#726`）、q3c 5（`#697`）のいずれとも **重複 0件**。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 46/296 (`otherSlots[0]`) | `anon|15` | PG 15.20 | `cec3a547b5fc5f26...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 47/296 (`otherSlots[1]`) | `anon|16` | PG 16.16 | `ed21764fd5626513...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 48/296 (`otherSlots[2]`) | `anon|17` | PG 17.12 | `a70091e33f986ccd...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 49/296 (`otherSlots[3]`) | `anon|18` | PG 18.7 | `0127862a89d7d72c...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 50/296 (`otherSlots[4]`) | `anon|19` | PG 19.0 | `b355709275379256...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`e279daef4006d241b5699b9bafdac55cad26cd0f`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
  - `mode` が `null` の理由（実測）: `scripts/final-private-prep/single-slot-final.py:326` が `plan["actions"]`（優先45枠）のみを参照し、`otherSlots` を受理しないため（PR `#716` の `otherSlots` 判定と同型）。
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-ANON`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-ANON-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-ANON-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-ANON-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-GITLAB-DALIBO-ANON-3-4-0-AND-SDK-AVAILABILITY` |
