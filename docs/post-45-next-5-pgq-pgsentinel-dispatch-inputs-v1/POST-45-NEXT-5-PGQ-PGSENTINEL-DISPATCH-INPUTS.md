# Step 3: 優先45行の次・単一枠 dispatch 5枠（`pgq|18..19`, `pgsentinel|15..17`、通番 216..220/296）直接入力パック（HOLD）

## 選定根拠（一次記録）
- **出典**: PR `#732`〜`#774`・`#775`（`pgmq|18..19`, `pgq|15..17`）の直後に続く、`pgextwin/private-prep@6ed43d85b3cb002c6cdf2c15b3664ff4763a3100` `metadata/final-private-prep/slot-plan.json` の **`otherSlots[170..174]`（通番 216..220/296）**:
  - **`pgq|18`, `pgq|19`**（`github.com/pgq/pgq` `3.5.3` / `v3.5.3` / commit `77055f8267b86f0443e4257425d52bf1c3595a5c`、`knownAdditionalHOLD: null`）
  - **`pgsentinel|15`, `pgsentinel|16`, `pgsentinel|17`**（`github.com/pgsentinel/pgsentinel` `1.5.2` / `v1.5.2` / commit `145e73f738821b1fe36575c728635dd7aba26a6a`、`knownAdditionalHOLD: null`）
- **重複確認**: 同一レーン（post-45 単一枠 `#732`〜`#775`・優先45 `#686`〜`#711`・bridge/NOTICE consumer 12 `#714`/`#718`/`#720`・非収録補完6 `#716`・生成差分29 `#721`・plpgsql_check 5 `#723`・roaringbitmap 5 `#725`・HTTP 4版 `#726`・q3c 5 `#697`）および既存ブランチと **同一レーン重複 0件**。なお別レーン PR `#713`（NOTICE-83 closure 61 ordinary slots）に `pgq|18`, `pgq|19` の2枠が含まれるが別レーン扱い（PR `#744`/`#757`〜`#761`/`#772`/`#774`/`#775` 慣例に準拠し PR `#713` / NOTICEレーン非接触）。

## 対象5枠と ready 判定（**ready 0/5 / `NO_GO_HOLD`**）

| 通番 | Slot | PG | `effective_recipe_sha256` | Fixed入力 | Null入力 | 判定 |
|---|---|---|---|---|---|---|
| 216/296 (`otherSlots[170]`) | `pgq|18` | PG 18.7 | `277e5d6ac4270aa0...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 217/296 (`otherSlots[171]`) | `pgq|19` | PG 19.0 | `dd25c1bf70a12760...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 218/296 (`otherSlots[172]`) | `pgsentinel|15` | PG 15.20 | `2e4e79fc7a1de088...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 219/296 (`otherSlots[173]`) | `pgsentinel|16` | PG 16.16 | `2c19abb5c8a236bb...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |
| 220/296 (`otherSlots[174]`) | `pgsentinel|17` | PG 17.12 | `d0ee7a4d975dccd3...` | 2/6 (`expected_commit`, `slot`) | 4/6 (`mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`) | `NO_GO_HOLD` |

- **workflow `workflow_dispatch` 入力（6項目 × 5枠 = 30項目）**: Fixed **10項目**（各枠2項目: `expected_commit`=`6ed43d85b3cb002c6cdf2c15b3664ff4763a3100`, `slot`） / Null **20項目**（各枠4項目: `mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [dot/Muse]）
- **動的 receipt 項目（`null`）**: **40項目**（各枠8項目: `actual_final_package_*` 4ハッシュ + `actual_candidate_recipe_sha256` + `actual_sdk_bound_sha256` + `actual_workflow_run_id` + `actual_approval_sha256`）

## 担当別ブロッカー（計 8件）

| 担当 | 件数 | Blocker ID |
|---|---:|---|
| `claude_or_gemini_resolvable` | 0 | なし |
| `dot` | 2 | `DOT-1-SINGLE-SLOT-FINAL-ACCEPT-OTHER-SLOTS-PGQ-PGSENTINEL`, `DOT-2-SAME-RUN-OR-LOCAL-INTAKE-ROUTE-PGQ-PGSENTINEL-5` |
| `agy` | 0 | なし |
| `Muse手動dispatch` (`manual_dispatch_muse`) | 4 | `MUSE-1-ALLOW-PINNED-GET`, `MUSE-2-SDK-PREFLIGHT`, `MUSE-3-PRIVATE-INPUT-ENVELOPE`, `MUSE-4-EXECUTE-PGQ-PGSENTINEL-5-SLOTS-DISPATCH` |
| `オーナー` (`owner`) | 1 | `OWNER-1-FINAL-ADMISSION-SIGNOFF-PGQ-PGSENTINEL-5` |
| `上流外部` (`upstream_external`) | 1 | `UPSTREAM-1-PGQ-PGSENTINEL-SOURCE-AND-SDK-AVAILABILITY` |
