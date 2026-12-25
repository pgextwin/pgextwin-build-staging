<!-- v2 live-HEAD refresh superseding Draft PR #723 (prior candidate HEAD: c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e) -->
> **v2 Live HEAD Refresh Notice**: This pack supersedes Draft PR `#723` (`rehearsal/plpgsql-check-final-5-dispatch-inputs-v1`, prior `candidate/final-296-v1` HEAD `c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e`) and refreshes all 5 `plpgsql_check` slots (`plpgsql_check|15, 16, 17, 18, 19`, `otherSlots[201..205]`, `seq 247–251`) to live `candidate/final-296-v1` HEAD `e279daef4006d241b5699b9bafdac55cad26cd0f` (`pgextwin-build-staging` `main` `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`, Actions `single-slot-final.yml` `46/67` success). Live `single-slot-final.yml` / `single-slot-final.py` still do not accept or wire `plpgsql_check` (`ready 0/5`, `NO_GO_HOLD`). Duplicate check: `0` v2 duplicates, `0` overlap with `dot` `seq 37–45`, Draft PR `#800`, or Draft PR `#801`.

# Step 3 plpgsql_check Final 5 Slots — Direct Dispatch Inputs Pack (HOLD)

第3手「`plpgsql_check` 最終5枠（PG 15–19）」について、次の手動 `workflow_dispatch`（`pgextwin/private-prep` `.github/workflows/single-slot-final.yml`）および実行後の PR `#651` オフライン最終メタデータ検証（`scripts/verify-plpgsql-check-final-metadata.py` vs PR `#599` `receipt.json`）でそのまま使える直接入力を live 実測データのみで整理したパックです。未確定値はすべて `null` のまま保持し、推測・捏造は一切行っていません。

## 前提の live 実測確認結果
- **候補 branch `candidate/final-296-v1` live HEAD（`pgextwin/private-prep`）**: `e279daef4006d241b5699b9bafdac55cad26cd0f`（前提と完全一致；PR `#717` 反映済み）
  - 参考：`pgextwin/pgextwin-build-staging` `origin/main` は `33e169ccceb5b2b73b289deba6874a5f6eaa44ab`、`candidate/final-296-v1` は `3662a4af803b123688d6f912ff0ecb05a8547584`（staging は公開リポジトリであり workflow 実行先ではない）。
- **全体進捗（live 実測一致）**:
  - 診断済み: `296/296` 枠（`slot-plan.json`: `actions` `45` ＋ `otherSlots` `251`）
  - 失敗修正待ち: `0` 枠
  - 優先アクション実判定: **`5/45` 行**（`pgextwin/private-prep` `.github/workflows/single-slot-final.yml` の live Actions API で全5件 `completed/success`・以降未実行を確認済み）
    - `seq1` `pg_tle|17`: Run `51821159116` (`run_number: 12`, HEAD `903325c333a273ed59e407c27d45efd23453bb31`, `success`)
    - `seq2` `rum|16`: Run `51821829707` (`run_number: 13`, HEAD `e279daef4006d241b5699b9bafdac55cad26cd0f`, `success`)
    - `seq3` `pg_tle|19`: Run `51822115375` (`run_number: 14`, HEAD `e279daef4006d241b5699b9bafdac55cad26cd0f`, `success`)
    - `seq4` `rum|19`: Run `51822554584` (`run_number: 15`, HEAD `e279daef4006d241b5699b9bafdac55cad26cd0f`, `success`)
    - `seq5` `pg_tle|15`: Run `51822819668` (`run_number: 16`, HEAD `e279daef4006d241b5699b9bafdac55cad26cd0f`, `success`)
  - 正式結合: `0/296` 枠
  - `plpgsql_check` 最終実結合: **`0/5` 枠**
- **live HEAD 上の `plpgsql_check` マニフェスト実測**:
  - `pgextwin/private-prep` live HEAD `e279daef` の `build/extensions/plpgsql_check/extension.json` には、PR `#593`/`#599`/`#616` で確定した 1行修正（`/packaging/packageInfo/12`: `"License:             MIT (see LICENSE)"`、`2,452` bytes、SHA-256 `7fd30de7c192e622c4d68ee939c1a89c1f06a0ff0c69d07d6d8d8068e23da877`、Git blob `25d69afff3260d24c3b686c47808bbc33f3b1b13`）が **すでに反映済み**（5枠すべての `effective-recipes.json` `manifest_sha256` と一致）。
  - 一方、`pgextwin-build-staging` `origin/main` の `extensions/plpgsql_check/extension.json` は旧版（`BSD 3-Clause; see LICENSE`、`2,460` bytes）のまま。
- **対象母集団**: `5` 枠（`plpgsql_check|15`, `plpgsql_check|16`, `plpgsql_check|17`, `plpgsql_check|18`, `plpgsql_check|19`；いずれも `okbob/plpgsql_check` `v2.12.1` / `12c9e748218eac6c04a5dd57b4a6974826fbbf6d` / SQL `2.12`）
- **総合判定**: **`NO-GO / HOLD` (`ready: 0/5`)**
- **Workflow Dispatch 入力（6項目/枠 × 5枠 = 30項目）**:
  - **Fixed (`2/6` × 5 = `10`)**: `expected_commit` (`e279daef4006d241b5699b9bafdac55cad26cd0f`), `slot` (`plpgsql_check|15..19` — `slot-plan.json` `otherSlots` / `effective-recipes.json` 確定キー；ただし live `single-slot-final.py:310-318` は現時点 fail-closed 拒否)
  - **`null` (`4/6` × 5 = `20`, 未捏造)**: `mode` (`dot` — live `single-slot-final.yml` は `[build_compare, runtime_witness]` のみで `otherSlots` 向け `kind`/最終ビルド `mode` 未定義), `allow_pinned_get` (`Muse`), `sdk_preflight` (`Muse`), `private_input_envelope` (`Muse` / `dot`)
- **動的 receipt / 最終検証 `null` 項目**: `8` 項目/枠 × 5枠 = **`40`** 項目
- **dot 作業中領域との非重複**: dot が準備中の NOTICE 実比較および bridge 第一手（`seq11 pg_cron|16` → `seq20 pgfr_record|16`）、および `extensions/`, `.github/workflows/`, `scripts/` には一切触れていません。
- **重複確認**: 既存 PR `#593`, `#599`, `#616`, `#651`, `#456`/`#467`/`#457`/`#458`/`#459`, `#686`, `#713`, `#714`, `#716`, `#718`, `#720`, `#721` および全ブランチを確認し、`plpgsql_check` 最終5枠の direct dispatch 入力パックと重複する成果物は **0件**（重複なし）。

## 1. Ready判定（`ready: 0/5`）と判定基準

次の5条件をすべて満たした枠のみ `ready = true` と判定します。

1. `single-slot-final.yml` の全6入力（`expected_commit`, `slot`, `mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`）が非 `null` かつ live `pgextwin/private-prep` workflow / `single-slot-final.py` で受理されること。
2. dot が `single-slot-final.py:310-318` の `otherSlots`（`plpgsql_check|15..19`）受理、`single-slot-final.yml` / `single-slot-final.py:319-323` の最終ビルド `mode` 定義、および `same_run`（またはローカル原本）経路配線を完了し、新 `candidate/final-296-v1` HEAD へ `expected_commit` を再ピン留め済みであること。
3. live `candidate/final-296-v1` の `build/extensions/plpgsql_check/extension.json` が MIT 修正版（SHA-256 `7fd30de7c192e622c4d68ee939c1a89c1f06a0ff0c69d07d6d8d8068e23da877`）を維持していること（`e279daef` で確認済み）。
4. ビルド成果物 ZIP に対し、PR `#651` `scripts/verify-plpgsql-check-final-metadata.py`（PR `#599` `receipt.json` SHA-256 `2ceeae73a22a17051a79448658df2ce5c132ebbb25226897a04733b53c977751` 突合）および fresh Syft SPDX（`NOASSERTION` 維持）の判定が記録されていること。
5. 当該枠に未解消のブロッカーが残っていないこと（最終収録前の Owner 承認を含む）。

現時点では全5枠で live `single-slot-final.py` が `otherSlots` 未受理かつ `mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope` および実ビルド検証結果が `null` のため **`ready: 0/5`（`NO_GO_HOLD`）** です。

## 2. plpgsql_check 最終5枠 — 直接dispatch入力一覧

| # | slot | PG | `slot-plan` 区分 | live `effective_recipe_sha256` (`e279daef`) | 診断PR | 履歴supply (参照のみ) | WF Fixed/null | 動的null | Ready |
| :-: | :--- | :--- | :--- | :--- | :-: | :--- | :-: | :-: | :-: |
| 1 | `plpgsql_check|15` | PG 15.20 | `otherSlots` | `63b622346ed8d06f…3fb89e31f` | `#456` | `17425962586` (Run `50773243407`) | `2/6` / `4/6` | `8` | **NO** |
| 2 | `plpgsql_check|16` | PG 16.16 | `otherSlots` | `351a51fc34b84169…03aab24aa` | `#467` | `17424399363` (Run `50773243407`) | `2/6` / `4/6` | `8` | **NO** |
| 3 | `plpgsql_check|17` | PG 17.12 | `otherSlots` | `6e16149da2beb480…935318f90` | `#457` | `17426001895` (Run `50773243407`) | `2/6` / `4/6` | `8` | **NO** |
| 4 | `plpgsql_check|18` | PG 18.7 | `otherSlots` | `8918b62445f53f4d…a5ca3f999` | `#458` | `17425956316` (Run `50773243407`) | `2/6` / `4/6` | `8` | **NO** |
| 5 | `plpgsql_check|19` | PG 19.0 | `otherSlots` | `ddec20b7a665eda6…523248143` | `#459` | `17426345642` (Run `50773243407`) | `2/6` / `4/6` | `8` | **NO** |

## 3. 入力ファイル・前提条件・実行順序（追加調査なしで使える手順）

### 参照入力ファイル（一次資料）
- **本パック Manifest (JSON)**: `docs/plpgsql-check-final-5-dispatch-inputs-v2/plpgsql-check-final-5-dispatch-inputs.json`
- **本パック ブロッカー一覧 (JSON)**: `docs/plpgsql-check-final-5-dispatch-inputs-v2/plpgsql-check-final-5-blockers-and-owners.json`
- **live HEAD レシピ束縛**: `private-prep/metadata/final-private-prep/effective-recipes.json` & `build/extensions/plpgsql_check/extension.json`（HEAD `e279daef4006d241b5699b9bafdac55cad26cd0f`）
- **オフライン最終メタデータ検証器（最新硬化版）**: PR `#651` `scripts/verify-plpgsql-check-final-metadata.py`（HEAD `f5fdd6ea51d7fa6e341ee2dd1650fd791ae20728`）
- **ロック済みレビュー基準 receipt**: PR `#599` `docs/plpgsql-check-final-metadata-rehearsal-v1/receipt.json`（HEAD `b1430ff1be458f826c48d3262234172568b57316`、SHA-256 `2ceeae73a22a17051a79448658df2ce5c132ebbb25226897a04733b53c977751`）
- **ライセンス突合一次計画**: PR `#593` `docs/plpgsql-check-license-reconciliation-v1/evidence-and-metadata-plan.json`

### 実行順序（1枠ずつ・no matrix）
1. **事前ゲート（dot）**: `DOT-WF-SLOT-PLPGSQL-CHECK-OTHER-SLOTS`、`DOT-WF-MODE-PLPGSQL-CHECK-FINAL`、`DOT-SAME-RUN-INTAKE-PLPGSQL-CHECK` を解消し、新 `candidate/final-296-v1` HEAD を確定（`build/extensions/plpgsql_check/extension.json` はすでに MIT 修正済みのため二重変換せず維持）。
2. **手動 dispatch（Muse・PG 15 → 16 → 17 → 18 → 19 の1枠ずつ直列）**: dot 確定後の `expected_commit`・`mode` と、Muse 発行の `allow_pinned_get`・fresh `sdk_preflight`・`private_input_envelope` を投入し、5枠の最終 unsigned ZIP を取得。
3. **オフライン最終メタデータ検証・fresh Syft SPDX（Muse）**: 各枠の実際の最終 ZIP に対し PR `#651` `scripts/verify-plpgsql-check-final-metadata.py`（PR `#599` `receipt.json` 突合）を実行し、`CHANGED_REVIEW_EXISTING_RETEST_RULE` が出た場合は既存 retest ルールへ回付。あわせて fresh Syft SPDX（`NOASSERTION` 維持）と通常 metadata/checksum 検証を実施。
4. **最終収録承認（Owner）**: 5枠すべての検証完了後に `OWNER-FINAL-ADMISSION-SIGNOFF-PLPGSQL-CHECK` を判断。

### 手動 dispatch テンプレート（`null` 項目は dot / Muse 確定後に置換）
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 \
  -f expected_commit=<REPINNED_LIVE_CANDIDATE_HEAD_AFTER_DOT_WIRING> \
  -f slot='<plpgsql_check|15..19>' \
  -f mode=<DOT_DEFINED_PLPGSQL_CHECK_FINAL_MODE> \
  -f allow_pinned_get=<MUSE_CONFIRMED_BOOLEAN> \
  -f sdk_preflight='v1:<SCOPE>:<ACTUAL_HEAD>:<MUSE_EPOCH>:<MUSE_RAW_APPROVAL_SHA256>:<SDK_SHA256>' \
  -f private_input_envelope='<MUSE_ASSEMBLED_BOUNDED_ENVELOPE_JSON>'
```

### オフライン最終メタデータ検証コマンドテンプレート（PR `#651` 硬化版・読取専用）
```bash
python3 scripts/verify-plpgsql-check-final-metadata.py \
  --pg <15|16|17|18|19> \
  --review-receipt docs/plpgsql-check-final-metadata-rehearsal-v1/receipt.json \
  --zip '<ACTUAL_NEW_FINAL_ZIP>' \
  --zip-bytes <ACTUAL_BYTES> \
  --zip-sha256 <ACTUAL_SHA256> \
  --packaging-repository <ACTUAL_OWNER/REPO> \
  --packaging-commit <ACTUAL_PACKAGING_COMMIT> \
  --build-repository <ACTUAL_OWNER/REPO> \
  --build-commit <ACTUAL_BUILD_COMMIT> \
  --tested-version <15.20|16.16|17.12|18.7|19.0> \
  --run <ACTUAL_RUN_ID> \
  --attempt <ACTUAL_ATTEMPT>
```

## 4. ブロッカー担当別一覧（引き継ぎ入力のみ・他担当作業未実施）

| 担当 | Blocker ID | 内容 | 対象枠 | 状態 |
| :--- | :--- | :--- | :--- | :--- |
| Claude/Gemini側で解消可能 | — | 該当なし（0件） | — | `NONE` |
| dot担当 | `DOT-WF-SLOT-PLPGSQL-CHECK-OTHER-SLOTS` | `single-slot-final.py:310-318` の優先45+`q3c`限定を拡張し `plpgsql_check|15..19`（`otherSlots`）を受理 | 全5枠 | `BLOCKED` |
| dot担当 | `DOT-WF-MODE-PLPGSQL-CHECK-FINAL` | `single-slot-final.yml` / `single-slot-final.py:319-323` に `plpgsql_check` 最終ビルド用 `mode` / `kind` を定義 | 全5枠 | `BLOCKED` |
| dot担当 | `DOT-SAME-RUN-INTAKE-PLPGSQL-CHECK` | `single-slot-final.py:92-94,324-337` に `plpgsql_check` same-run（またはローカル原本）経路を配線し新 HEAD を確定 | 全5枠 | `BLOCKED` |
| agy担当 | — | 該当なし（0件） | — | `NONE` |
| 手動dispatch担当 (Muse) | `MUSE-1-ALLOW-PINNED-GET` | per-Run `allow_pinned_get` 明示承認 | 全5枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-2-SDK-PREFLIGHT` | 15分窓内 fresh `sdk_preflight` カプセル発行 | 全5枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-3-PRIVATE-INPUT-ENVELOPE` | per-Run bounded `private_input_envelope` 生成・投入（dot配線後） | 全5枠 | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-4-OFFLINE-VERIFY-PLPGSQL-CHECK-651` | 最終出力 ZIP に対する PR `#651` 検証器実行および変更時の既存 retest ルール回付 | 全5枠 | `PENDING_MUSE_OFFLINE_VERIFY` |
| 手動dispatch担当 (Muse) | `MUSE-5-FRESH-SYFT-SPDX-AND-ORDINARY-CHECKS` | 最終出力 ZIP に対する fresh Syft SPDX 生成（`NOASSERTION` 維持）および通常 metadata/checksum 検証 | 全5枠 | `PENDING_MUSE_SBOM_AND_METADATA` |
| オーナー担当 | `OWNER-FINAL-ADMISSION-SIGNOFF-PLPGSQL-CHECK` | 5枠検証完了後の最終収録・公開承認 | 全5枠 | `HOLD_PENDING_OWNER` |
| 上流・外部要因 | `UPSTREAM-EXTERNAL-PINNED-GET-AVAILABILITY` | `okbob/plpgsql_check` `v2.12.1` (`12c9e748…`) および EDB PG 15–19 SDK の pinned GET 可用性・SHA 不変性 | 全5枠 | `EXTERNAL_DEPENDENCY` |

## 5. Fixed / `null` 内訳サマリー
- **Workflow Dispatch 入力（6項目 × 5枠 = 30項目）**:
  - **Fixed (`10`項目 = `2/6`/枠)**: `expected_commit` (`e279daef4006d241b5699b9bafdac55cad26cd0f`, 5枠), `slot` (`plpgsql_check|15..19`, 5枠)
  - **`null` (`20`項目 = `4/6`/枠)**: `mode` (5枠, dot), `allow_pinned_get` (5枠, Muse), `sdk_preflight` (5枠, Muse), `private_input_envelope` (5枠, Muse/dot)
- **動的 receipt / 最終メタデータ検証 `null` 項目（8項目 × 5枠 = `40`項目）**:
  - 全5枠共通 (`8`/枠): `actual_source_archive_or_checkout_receipt_sha256`, `actual_notice_input_roster_sha256`, `approved_isolation_preflight_sha256`, `actual_final_runtime_recipe_sha256`, `actual_final_unsigned_inner_zip_sha256`, `actual_final_unsigned_inner_zip_bytes`, `actual_final_metadata_verifier_verdict`, `fresh_syft_spdx_sha256`
