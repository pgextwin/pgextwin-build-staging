# Step 4 NOTICE Closure — Consumer 12 Slots Direct Dispatch Inputs Pack (HOLD)

第4手 NOTICE 閉包に向けて、PR `#718`（consumer 12 slots runtime witness 直接dispatch実行パック、`HEAD: 3bd161bf456f702c1e8bce36cf478fb656975df7`）の **12 consumer slots**（`pgfr_record|15..18`、`pgfr_analyze|15..18`、`timeseries|15..18`）を母集団とし、consumer runtime witness 前提の **NOTICE 生成・閉包直接 dispatch 入力** を実データのみで整理したパックです。未確定値はすべて `null` のまま保持し、推測・捏造は一切行っていません。

- **Measured Live `candidate/final-296-v1` HEAD**: `c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e`
- **Source Consumer Runtime Witness Pack**: PR `#718` (`rehearsal/consumer-12-runtime-witness-direct-dispatch-pack-v1`, HEAD `3bd161bf456f702c1e8bce36cf478fb656975df7`, PR `#718` 作成時 `expected_commit`: `7e112b843c8ef1b687d2e09d35c2e07aef3ed049` — その後 `candidate/final-296-v1` は PR `#719` 反映で `c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e` へ進行済み)
- **Target Population**: `12` consumer slots（`pgfr_record|15..18`, `pgfr_analyze|15..18`, `timeseries|15..18` — bridge 28辺: 中央 provider 20 ＋ selected SDK 8）
- **Overall Verdict**: **`NO-GO / HOLD` (`ready: 0/12`)**
- **Workflow Dispatch Inputs per Slot (`6` fields)**: **Fixed `2/6`** (`expected_commit`, `slot`) / **`null` `4/6`** (`mode` [dot], `allow_pinned_get` [Muse], `sdk_preflight` [Muse], `private_input_envelope` [Muse/dot])
- **NOTICE Dynamic / Receipt Inputs per Slot**: `6` null fields（`selectedSdkEdge=true` の8枠は host-only EDB bundled lib notices を含め `7` null fields；合計 `80` null fields）
- **Duplicate Check**: 既存 PR `#713`（通常61枠）・`#714`（bridge 28辺）・`#716`（非収録補完6件）・`#718`（consumer 12枠 runtime witness）・`#684`（静的21拡張+4 SDK台帳）・`#687`（host-intake後差分）と重複なし（0/12重複）。
- **Governance**: 正式収録・公開・署名・マージ・`workflow_dispatch` 実行・ドラフトPRのready化・dot/agy担当領域の変更・検証器硬化・cross-review・メタ集計は一切未実施。

## 1. Ready判定（`ready: 0/12`）と判定基準

次の5条件をすべて満たした枠のみ `ready = true` と判定します。

1. `single-slot-final.yml` の全6入力（`expected_commit`, `slot`, `mode`, `allow_pinned_get`, `sdk_preflight`, `private_input_envelope`）が非 `null` かつ live workflow / `single-slot-final.py` で受理されること。
2. 前提となる PR `#718` consumer runtime witness（`mode=runtime_witness`）が実測完了し、上流 provider（`pg_cron|15..18`, `pg_partman|15..18`, `pgfr_record|15..18`）の最終出力・`producer_normal_cleanup=True` が揃っていること。
3. `actual_notice_input_roster_sha256`（`single-slot-final.py:111`）が private receipt から確定し、dot担当の `extensions/<ext>/extension.json` `spdx` および `pg_cron` NOTICE-83 delta 3ファイルが candidate HEAD に統合されていること。
4. 当該枠に未解消のブロッカーが残っていないこと。
5. Owner K4 source/rights sign-off（上流 provider `pg_cron|15..18` NOTICE-83 閉包を含む）が記録されていること。

現時点では 12枠すべてが条件 1〜5 を未充足のため **`ready: 0/12`（`NO_GO_HOLD`）** です。

## 2. 12 Consumer Slots — NOTICE閉包 直接dispatch入力一覧

| # | seq | slot | version | SPDX (PR `#684`) | NOTICE要件 | 対象自身のNOTICE-83 | 上流provider (NOTICE依存) | selected SDK | WF Fixed / null | Ready |
| :-: | :-: | :--- | :--- | :--- | :--- | :-: | :--- | :-: | :-: | :-: |
| 1 | 20 | `pgfr_record|16` | `2.32.1` | `Apache-2.0` | `REQUIRED_BASE_NOTICE_FILE` | No | `pg_cron|16` (NOTICE-83) | `sdk:16` (host-only) | `2/6` / `4/6` | **NO** |
| 2 | 21 | `pgfr_record|15` | `2.32.1` | `Apache-2.0` | `REQUIRED_BASE_NOTICE_FILE` | No | `pg_cron|15` (NOTICE-83) | `sdk:15` (host-only) | `2/6` / `4/6` | **NO** |
| 3 | 22 | `pgfr_record|17` | `2.32.1` | `Apache-2.0` | `REQUIRED_BASE_NOTICE_FILE` | No | `pg_cron|17` (NOTICE-83) | `sdk:17` (host-only) | `2/6` / `4/6` | **NO** |
| 4 | 23 | `pgfr_record|18` | `2.32.1` | `Apache-2.0` | `REQUIRED_BASE_NOTICE_FILE` | No | `pg_cron|18` (NOTICE-83) | `sdk:18` (host-only) | `2/6` / `4/6` | **NO** |
| 5 | 38 | `pgfr_analyze|16` | `2.32.1` | `Apache-2.0` | `REQUIRED_BASE_NOTICE_FILE` | No | `pg_cron|16` (NOTICE-83), `pgfr_record|16` | `sdk:16` (host-only) | `2/6` / `4/6` | **NO** |
| 6 | 39 | `pgfr_analyze|15` | `2.32.1` | `Apache-2.0` | `REQUIRED_BASE_NOTICE_FILE` | No | `pg_cron|15` (NOTICE-83), `pgfr_record|15` | `sdk:15` (host-only) | `2/6` / `4/6` | **NO** |
| 7 | 40 | `pgfr_analyze|17` | `2.32.1` | `Apache-2.0` | `REQUIRED_BASE_NOTICE_FILE` | No | `pg_cron|17` (NOTICE-83), `pgfr_record|17` | `sdk:17` (host-only) | `2/6` / `4/6` | **NO** |
| 8 | 41 | `pgfr_analyze|18` | `2.32.1` | `Apache-2.0` | `REQUIRED_BASE_NOTICE_FILE` | No | `pg_cron|18` (NOTICE-83), `pgfr_record|18` | `sdk:18` (host-only) | `2/6` / `4/6` | **NO** |
| 9 | 42 | `timeseries|16` | `0.2.1` | `PostgreSQL` | `BASE_LICENSE_COPYRIGHT_RETENTION_ONLY` | No | `pg_cron|16` (NOTICE-83), `pg_partman|16` | — | `2/6` / `4/6` | **NO** |
| 10 | 43 | `timeseries|15` | `0.2.1` | `PostgreSQL` | `BASE_LICENSE_COPYRIGHT_RETENTION_ONLY` | No | `pg_cron|15` (NOTICE-83), `pg_partman|15` | — | `2/6` / `4/6` | **NO** |
| 11 | 44 | `timeseries|17` | `0.2.1` | `PostgreSQL` | `BASE_LICENSE_COPYRIGHT_RETENTION_ONLY` | No | `pg_cron|17` (NOTICE-83), `pg_partman|17` | — | `2/6` / `4/6` | **NO** |
| 12 | 45 | `timeseries|18` | `0.2.1` | `PostgreSQL` | `BASE_LICENSE_COPYRIGHT_RETENTION_ONLY` | No | `pg_cron|18` (NOTICE-83), `pg_partman|18` | — | `2/6` / `4/6` | **NO** |

## 3. 入力ファイル・前提条件・実行順序（手動dispatch手順）

### 参照入力ファイル（一次資料）
- **本パック Manifest (JSON)**: `docs/notice-closure-consumer-12-dispatch-inputs-v1/notice-closure-consumer-12-dispatch-inputs.json`
- **本パック ブロッカー一覧 (JSON)**: `docs/notice-closure-consumer-12-dispatch-inputs-v1/notice-closure-consumer-12-blockers-and-owners.json`
- **前提 Consumer Runtime Witness パック**: PR `#718` (`docs/consumer-12-runtime-witness-direct-dispatch-pack-v1/consumer-12-runtime-witness-dispatch-pack.json`, HEAD `3bd161bf456f702c1e8bce36cf478fb656975df7`)
- **静的 NOTICE/SPDX 一次台帳**: PR `#684` (`docs/consumer-runtime-witness-notice-closure-v2/notice-closure-input-21-v2.json`, HEAD `cd56ef16d7fba4fd39fbf664ac939120bcbd9979`)
- **対象3拡張の `origin/main` ベースライセンス実ファイル** (`origin/main` `33e169ccceb5b2b73b289deba6874a5f6eaa44ab` で SHA-256 再検証済み):
  - `extensions/pgfr_record/licenses/LICENSE` (`11308` bytes, `ae699c06…d33e`) + `licenses/NOTICE` (`168` bytes, `7226a2f5…4b84`)
  - `extensions/pgfr_analyze/licenses/LICENSE` (`11308` bytes, `ae699c06…d33e`) + `licenses/NOTICE` (`168` bytes, `7226a2f5…4b84`)
  - `extensions/timeseries/licenses/LICENSE` (`913` bytes, `e2a079b7…620b`)

### 実行順序（PR `#592` 固定順序 ＋ NOTICE閉包ゲート）
1. **事前ゲート（dot）**: `DOT-EXTENSION-JSON-SPDX-AND-PG-CRON-DELTA`・`DOT-RUNTIME-WITNESS-SAME-RUN`・`DOT-NOTICE-DISPATCH-MODE` を解消し、必要なら `expected_commit` を新 HEAD へ再ピン留め。
2. **上流 provider 完了（Muse）**: `pg_cron|15..18`（NOTICE-83 delta 3ファイル含む）、`pg_partman|15..18`、`pgfr_record|15..18` (`build_compare`) の最終出力・`producer_normal_cleanup=True`・NOTICE/SPDX sidecar を取得。
3. **前提 Consumer Runtime Witness 完了（Muse / PR `#718`）**: `seq 20-23` (`pgfr_record|16,15,17,18`) → `seq 38-41` (`pgfr_analyze|16,15,17,18`) → `seq 42-45` (`timeseries|16,15,17,18`) の順で `mode=runtime_witness` を1枠ずつ実行し receipt を確保。
4. **NOTICE 閉包手動 dispatch（Muse）**: 同じ固定順（`seq 20-23` → `seq 38-41` → `seq 42-45`）で、`mode`（dot確定値）・`allow_pinned_get`・fresh `sdk_preflight`・`private_input_envelope`（`actual_notice_input_roster_sha256` 含む）を埋めて `pgextwin/private-prep` `.github/workflows/single-slot-final.yml` (`--ref candidate/final-296-v1`, 1枠ずつ・no matrix) へ投入。
5. **最終権利承認（Owner）**: `OWNER-K4-RIGHTS-SIGNOFF` を記録して閉包完了。

### 手動dispatch テンプレート（全12枠共通形式、`null` 項目は確定後に置換）
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 \
  -f expected_commit=c7d9c8d8d37b1ee09dd2290cb460f5a7862c2f5e \
  -f slot='<CONSUMER_SLOT>' \
  -f mode=<DOT_DEFINED_NOTICE_CLOSURE_MODE> \
  -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> \
  -f sdk_preflight='v1:<NOTICE_SCOPE>:<ACTUAL_HEAD>:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:<SDK_SHA256>' \
  -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE_WITH_ACTUAL_NOTICE_ROSTER_SHA256>'
```

## 4. ブロッカー担当別一覧（引き継ぎ入力）

| 担当 | Blocker ID | 内容 | 対象枠 | 状態 |
| :--- | :--- | :--- | :--- | :--- |
| dot担当 | `DOT-NOTICE-DISPATCH-MODE` | Define or wire NOTICE closure / unsigned NOTICE+SPDX sidecar generation mode in single-slot-final.yml & single-slot-final.py | all 12 consumer slots | `BLOCKED` |
| dot担当 | `DOT-RUNTIME-WITNESS-SAME-RUN` | Extend single-slot-final.py / private_input_envelope to support consumer runtime_witness for pgfr_record / pgfr_analyze / timeseries (prerequisite PR #718) | all 12 consumer slots (28 edges) | `BLOCKED` |
| dot担当 | `DOT-EXTENSION-JSON-SPDX-AND-PG-CRON-DELTA` | Populate dot-owned extensions/{pgfr_record,pgfr_analyze,timeseries,pg_cron,pg_partman}/extension.json spdx field and merge pg_cron NOTICE-83 delta files (3 files verified at ref b7c02ec6) | all 12 consumer slots (all 12 depend on pg_cron|15..18) | `BLOCKED` |
| agy担当 | — | 該当ブロッカーなし（0件） | — | `NONE` |
| 手動dispatch担当 (Muse) | `MUSE-1-ALLOW-PINNED-GET` | allow_pinned_get (boolean) per-Run authorization decision（手動dispatch担当 / Muse確定待ち） | all 12 consumer slots | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-2-SDK-PREFLIGHT` | sdk_preflight capsule & genuine per-slot approval issuance（手動dispatch担当 / Muse確定待ち） | all 12 consumer slots | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-3-PRIVATE-INPUT-ENVELOPE` | private_input_envelope & actual_notice_input_roster_sha256 assembly from private receipts（手動dispatch担当 / Muse確定待ち） | all 12 consumer slots | `NULL_PENDING_MUSE` |
| 手動dispatch担当 (Muse) | `MUSE-CONSUMER-RUNTIME-WITNESS-PR718` | Execute prerequisite PR #718 consumer 12 slots runtime_witness manual dispatches (currently 0/12) | all 12 consumer slots | `BLOCKED` |
| 手動dispatch担当 (Muse) | `MUSE-UPSTREAM-PROVIDERS-CLOSURE` | Complete upstream provider final outputs, normal cleanup, and pg_cron NOTICE-83 closure (pg_cron|15..18, pg_partman|15..18, pgfr_record|15..18 build_compare) | all 12 consumer slots | `BLOCKED` |
| 手動dispatch担当 (Muse) | `MUSE-SEQ-ORDER` | Fixed PR #592 sequential gate (seq 20-23 pgfr_record -> seq 38-41 pgfr_analyze -> seq 42-45 timeseries) | all 12 consumer slots | `BLOCKED_UNTIL_PRIOR_SLOTS_COMPLETE` |
| 上流・外部要因 (Owner) | `OWNER-K4-RIGHTS-SIGNOFF` | Owner K4 source/rights sign-off for NOTICE closure (including upstream provider pg_cron|15..18 NOTICE-83 delta files and final consumer NOTICE/SPDX sidecars) | all 12 consumer slots | `BLOCKED` |
| Claude/Gemini側で解消可能 | — | 該当ブロッカーなし（0件） | — | `NONE` |

## 5. 未確定（`null`）項目まとめ

- **Workflow dispatch入力 (`4/6` × 12枠 = 48項目)**: `mode` (dot), `allow_pinned_get` (Muse), `sdk_preflight` (Muse), `private_input_envelope` (Muse/dot)
- **NOTICE生成・閉包動的入力 (`6`項目 × 4枠 + `7`項目 × 8枠 = 80項目)**:
  - 全12枠共通 (`6`項目): `actual_notice_input_roster_sha256`, `consumer_runtime_witness_run_receipt`, `provider_notice_closure_receipts`, `extension_json_spdx_field_on_main`, `final_built_zip_and_spdx_sidecar`, `owner_k4_rights_signoff`
  - `selectedSdkEdge=true` の8枠（`pgfr_record|15..18`, `pgfr_analyze|15..18`）追加 (`1`項目): `edb_bundled_third_party_lib_notices_host_only`（`HOST_ONLY_NOT_REDISTRIBUTED`、Run `51808551945` で原本削除済み）
