# Step 3 roaringbitmap Actual Loaded-DLL Witness — 5 Slots Direct Dispatch Inputs Pack v2 (Live HEAD `f84d8728a100` Refresh, HOLD)

PR `#725`（v1、旧HEAD `ddd12e633a0e1d19a044a8fa193f823a13da3688`）の **5枠（`seq 24–28`: `roaringbitmap|16, 15, 17, 18, 19`、`mode=runtime_witness` / `BOUNDED_RUNTIME_WITNESS`）** を、最新 live `pgextwin/private-prep` `candidate/final-296-v1` HEAD **`f84d8728a100ebd0836a56b957f2184d2e438bc6`** の実測値へ追従更新した v2 直接入力パックです。`dot` 担当中の優先 `seq 37–45`（`pg_bigm|15`, `pgfr_analyze`, `timeseries`）とは完全に非重複です。

## ライブ実測差分（v1 `#725` → v2）
- **live `candidate/final-296-v1` HEAD 更新**: `ddd12e633a0e1d19a044a8fa193f823a13da3688` → **`f84d8728a100ebd0836a56b957f2184d2e438bc6`**（全5枠の `expected_commit` および `effective_recipe_sha256` をライブ実測値へ更新）
- **先行 `BUILD_COMPARE` 経路のライブ確認**: `single-slot-final.py:104,228,360` にて `roaringbitmap|16,15,17,18,19` の `BUILD_COMPARE` `fixed_same_run` 配線が反映済みであることを確認（PR `#760` 由来）。
- **`runtime_witness` 側の実測状態**: `build/scripts/invoke-final-private-diagnostic.ps1:32` は依然 `Need ($Mode -ceq 'BUILD_COMPARE') 'HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE'` のため、`mode=runtime_witness` は **`ready: 0/5`（`NO_GO_HOLD`）** を維持。
- **重複確認**: `roaringbitmap-dll-witness-5-dispatch-inputs` の v2/追従PR・ブランチは既存 **0件**（v1 PR `#725` の最新HEAD追従版として作成、`dot` の `seq 37–45` 領域非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| seq | Slot | PG | live `effective_recipe_sha256` (`f84d8728`) | WF Fixed | WF Null | 動的Null | 判定 |
| :-: | :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| 24 | `roaringbitmap|16` | PG 16.16 | `bc7891ca99809b91...` | `3/6` (`expected_commit`, `slot`, `mode=runtime_witness`) | `3/6` (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `10` | `NO_GO_HOLD` |
| 25 | `roaringbitmap|15` | PG 15.20 | `9294a5d12e46c1ca...` | `3/6` (`expected_commit`, `slot`, `mode=runtime_witness`) | `3/6` (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `10` | `NO_GO_HOLD` |
| 26 | `roaringbitmap|17` | PG 17.12 | `481823675e75530c...` | `3/6` (`expected_commit`, `slot`, `mode=runtime_witness`) | `3/6` (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `10` | `NO_GO_HOLD` |
| 27 | `roaringbitmap|18` | PG 18.7 | `6eae115c18d28a68...` | `3/6` (`expected_commit`, `slot`, `mode=runtime_witness`) | `3/6` (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `10` | `NO_GO_HOLD` |
| 28 | `roaringbitmap|19` | PG 19.0 | `01b2938c532a702b...` | `3/6` (`expected_commit`, `slot`, `mode=runtime_witness`) | `3/6` (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `10` | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **15項目**（各枠3項目: `expected_commit`=`f84d8728a100ebd0836a56b957f2184d2e438bc6`, `slot`, `mode=runtime_witness`） / Null **15項目**（各枠3項目: `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`）
- **動的 receipt / 実DLL証跡 `null` 項目**: **50項目**（各枠10項目 × 5枠）

## 担当別ブロッカー（計 9 件）

| 担当 | 件数 |
| :--- | ---: |
| `claude_or_gemini_resolvable` | 0 |
| `dot` | 2 |
| `agy` | 0 |
| `manual_dispatch_muse` | 5 |
| `owner` | 1 |
| `upstream_external` | 1 |
