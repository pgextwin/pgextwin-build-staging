# Consumer 12 Slots — Runtime Witness Direct Dispatch Execution Pack (Bridge 28 Edges)

第4手 consumer runtime witness のうち bridge 28辺（PR `#714`・PR `#685`・PR `#592` 一次資料）を対象に、**Muse が `allow_pinned_get` / `sdk_preflight` / `private_input_envelope` の3入力を確定した直後に即 `workflow_dispatch` できる形**へ、consumer **12枠**の direct dispatch 入力を1枠ずつ確定値で埋めた実行パックです。

- **Re-Measured Live `candidate/final-296-v1` HEAD**: `7e112b843c8ef1b687d2e09d35c2e07aef3ed049`
- **Target Scope**: `12` consumer slots（全 `28` bridge edges: 中央 provider `20` ＋ selected SDK `8`）
- **Overall Verdict**: **`NO-GO / HOLD` (`ready: 0/12` consumer slots)**
- **Input Breakdown per Slot**: **Fixed `3/6`** (`expected_commit`, `slot`, `mode=runtime_witness`) / **`null` `3/6`（Muse確定待ち・未捏造）** (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`)
- **Governance**: 正式収録・公開・署名・マージ・`workflow_dispatch` 実行なし。dot担当（PR `#715` seq1 `pg_tle|17` 最小修正・`#708` rebase）との重複変更なし。検証器硬化・cross-review・メタ集計なし。

## 12 Consumer Slots Fixed Direct Dispatch Matrix

| seq | consumer slot | PR `#592` kind | `mode` | internal mode | target scope | SDK exact pin | upstream pin | provider deps | edges |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| 20 | `pgfr_record|16` | `BUILD_COMPARE` | `runtime_witness` | `BOUNDED_RUNTIME_WITNESS` | `witness-final-pgfr-record-pg16-16-bounded-v1` | `16.16-4` / `0e826c1a…dd96` | `v2.32.1` (`95104078`) | `pg_cron|16` | 2 |
| 21 | `pgfr_record|15` | `BUILD_COMPARE` | `runtime_witness` | `BOUNDED_RUNTIME_WITNESS` | `witness-final-pgfr-record-pg15-20-bounded-v1` | `15.20-4` / `7a46d344…c911` | `v2.32.1` (`95104078`) | `pg_cron|15` | 2 |
| 22 | `pgfr_record|17` | `BUILD_COMPARE` | `runtime_witness` | `BOUNDED_RUNTIME_WITNESS` | `witness-final-pgfr-record-pg17-12-bounded-v1` | `17.12-4` / `a8cc32b7…6a08` | `v2.32.1` (`95104078`) | `pg_cron|17` | 2 |
| 23 | `pgfr_record|18` | `BUILD_COMPARE` | `runtime_witness` | `BOUNDED_RUNTIME_WITNESS` | `witness-final-pgfr-record-pg18-7-bounded-v1` | `18.7-4` / `c9bf7cec…7347` | `v2.32.1` (`95104078`) | `pg_cron|18` | 2 |
| 38 | `pgfr_analyze|16` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | `16.16-4` / `0e826c1a…dd96` | `v2.32.1` (`95104078`) | `pg_cron|16`, `pgfr_record|16` | 3 |
| 39 | `pgfr_analyze|15` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` | `15.20-4` / `7a46d344…c911` | `v2.32.1` (`95104078`) | `pg_cron|15`, `pgfr_record|15` | 3 |
| 40 | `pgfr_analyze|17` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` | `17.12-4` / `a8cc32b7…6a08` | `v2.32.1` (`95104078`) | `pg_cron|17`, `pgfr_record|17` | 3 |
| 41 | `pgfr_analyze|18` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` | `18.7-4` / `c9bf7cec…7347` | `v2.32.1` (`95104078`) | `pg_cron|18`, `pgfr_record|18` | 3 |
| 42 | `timeseries|16` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | `witness-final-timeseries-pg16-16-dependency-bridge-v1` | `16.16-4` / `0e826c1a…dd96` | `v0.2.1` (`b2ea4cf7`) | `pg_cron|16`, `pg_partman|16` | 2 |
| 43 | `timeseries|15` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | `witness-final-timeseries-pg15-20-dependency-bridge-v1` | `15.20-4` / `7a46d344…c911` | `v0.2.1` (`b2ea4cf7`) | `pg_cron|15`, `pg_partman|15` | 2 |
| 44 | `timeseries|17` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | `witness-final-timeseries-pg17-12-dependency-bridge-v1` | `17.12-4` / `a8cc32b7…6a08` | `v0.2.1` (`b2ea4cf7`) | `pg_cron|17`, `pg_partman|17` | 2 |
| 45 | `timeseries|18` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | `witness-final-timeseries-pg18-7-dependency-bridge-v1` | `18.7-4` / `c9bf7cec…7347` | `v0.2.1` (`b2ea4cf7`) | `pg_cron|18`, `pg_partman|18` | 2 |

## Input Breakdown (`3/6` Fixed / `3/6` `null` Muse確定待ち)

- **Fixed (`3/6`)**: `expected_commit` (`7e112b843c8ef1b687d2e09d35c2e07aef3ed049`), `slot` (12枠それぞれの確定キー), `mode` (`runtime_witness` — live `single-slot-final.yml` & `single-slot-final.py:317-321` で受理確認済み)
- **`null` (`3/6`, Muse確定待ち・捏造禁止)**:
  - `allow_pinned_get`: `null`（Muse確定待ち）
  - `sdk_preflight`: `null`（Muse確定待ち。形式: `v1:<targetScope>:<actualHEAD>:<epoch>:<rawApprovalSha256>:<sdkSha256>`）
  - `private_input_envelope`: `null`（Muse確定待ち。dot側 `DOT-RUNTIME-WITNESS-SAME-RUN` および上流 provider 実測完了にも依存）

## Per-Slot Immediate Dispatch Templates (`12` Slots, 1-by-1)

Muse が3入力（`allow_pinned_get` / `sdk_preflight` / `private_input_envelope`）を確定し、下記ブロッカーが解消した直後にそのまま投入できる1枠ずつの実行テンプレートです（`<MUSE_CONFIRMED_*>` はすべて **Muse確定待ち**）。

### seq 20 — `pgfr_record|16` (`BOUNDED_RUNTIME_WITNESS`, edges `2`)
- **Target Scope**: `witness-final-pgfr-record-pg16-16-bounded-v1`
- **Provider Deps**: `pg_cron|16` + `sdk:16` (`14` members, roster `cb4811181c46…`)
- **SDK Exact Pin**: `postgresql-16.16-4-windows-x64-binaries.zip` (`378074150` bytes, SHA-256 `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-pgfr-record-pg16-16-bounded-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='pgfr_record|16' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-pgfr-record-pg16-16-bounded-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 21 — `pgfr_record|15` (`BOUNDED_RUNTIME_WITNESS`, edges `2`)
- **Target Scope**: `witness-final-pgfr-record-pg15-20-bounded-v1`
- **Provider Deps**: `pg_cron|15` + `sdk:15` (`14` members, roster `44a54eec2f68…`)
- **SDK Exact Pin**: `postgresql-15.20-4-windows-x64-binaries.zip` (`376090444` bytes, SHA-256 `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-pgfr-record-pg15-20-bounded-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='pgfr_record|15' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-pgfr-record-pg15-20-bounded-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 22 — `pgfr_record|17` (`BOUNDED_RUNTIME_WITNESS`, edges `2`)
- **Target Scope**: `witness-final-pgfr-record-pg17-12-bounded-v1`
- **Provider Deps**: `pg_cron|17` + `sdk:17` (`15` members, roster `4f21991a0729…`)
- **SDK Exact Pin**: `postgresql-17.12-4-windows-x64-binaries.zip` (`386261230` bytes, SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-pgfr-record-pg17-12-bounded-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='pgfr_record|17' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-pgfr-record-pg17-12-bounded-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 23 — `pgfr_record|18` (`BOUNDED_RUNTIME_WITNESS`, edges `2`)
- **Target Scope**: `witness-final-pgfr-record-pg18-7-bounded-v1`
- **Provider Deps**: `pg_cron|18` + `sdk:18` (`16` members, roster `949b472dd42b…`)
- **SDK Exact Pin**: `postgresql-18.7-4-windows-x64-binaries.zip` (`389514203` bytes, SHA-256 `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-pgfr-record-pg18-7-bounded-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='pgfr_record|18' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-pgfr-record-pg18-7-bounded-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 38 — `pgfr_analyze|16` (`BRIDGE_WITNESS`, edges `3`)
- **Target Scope**: `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1`
- **Provider Deps**: `pg_cron|16`, `pgfr_record|16` + `sdk:16` (`14` members, roster `cb4811181c46…`)
- **SDK Exact Pin**: `postgresql-16.16-4-windows-x64-binaries.zip` (`378074150` bytes, SHA-256 `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='pgfr_analyze|16' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 39 — `pgfr_analyze|15` (`BRIDGE_WITNESS`, edges `3`)
- **Target Scope**: `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1`
- **Provider Deps**: `pg_cron|15`, `pgfr_record|15` + `sdk:15` (`14` members, roster `44a54eec2f68…`)
- **SDK Exact Pin**: `postgresql-15.20-4-windows-x64-binaries.zip` (`376090444` bytes, SHA-256 `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='pgfr_analyze|15' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 40 — `pgfr_analyze|17` (`BRIDGE_WITNESS`, edges `3`)
- **Target Scope**: `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1`
- **Provider Deps**: `pg_cron|17`, `pgfr_record|17` + `sdk:17` (`15` members, roster `4f21991a0729…`)
- **SDK Exact Pin**: `postgresql-17.12-4-windows-x64-binaries.zip` (`386261230` bytes, SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='pgfr_analyze|17' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 41 — `pgfr_analyze|18` (`BRIDGE_WITNESS`, edges `3`)
- **Target Scope**: `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1`
- **Provider Deps**: `pg_cron|18`, `pgfr_record|18` + `sdk:18` (`16` members, roster `949b472dd42b…`)
- **SDK Exact Pin**: `postgresql-18.7-4-windows-x64-binaries.zip` (`389514203` bytes, SHA-256 `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='pgfr_analyze|18' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 42 — `timeseries|16` (`BRIDGE_WITNESS`, edges `2`)
- **Target Scope**: `witness-final-timeseries-pg16-16-dependency-bridge-v1`
- **Provider Deps**: `pg_cron|16`, `pg_partman|16`
- **SDK Exact Pin**: `postgresql-16.16-4-windows-x64-binaries.zip` (`378074150` bytes, SHA-256 `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-timeseries-pg16-16-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='timeseries|16' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-timeseries-pg16-16-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 43 — `timeseries|15` (`BRIDGE_WITNESS`, edges `2`)
- **Target Scope**: `witness-final-timeseries-pg15-20-dependency-bridge-v1`
- **Provider Deps**: `pg_cron|15`, `pg_partman|15`
- **SDK Exact Pin**: `postgresql-15.20-4-windows-x64-binaries.zip` (`376090444` bytes, SHA-256 `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-timeseries-pg15-20-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='timeseries|15' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-timeseries-pg15-20-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 44 — `timeseries|17` (`BRIDGE_WITNESS`, edges `2`)
- **Target Scope**: `witness-final-timeseries-pg17-12-dependency-bridge-v1`
- **Provider Deps**: `pg_cron|17`, `pg_partman|17`
- **SDK Exact Pin**: `postgresql-17.12-4-windows-x64-binaries.zip` (`386261230` bytes, SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-timeseries-pg17-12-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='timeseries|17' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-timeseries-pg17-12-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

### seq 45 — `timeseries|18` (`BRIDGE_WITNESS`, edges `2`)
- **Target Scope**: `witness-final-timeseries-pg18-7-dependency-bridge-v1`
- **Provider Deps**: `pg_cron|18`, `pg_partman|18`
- **SDK Exact Pin**: `postgresql-18.7-4-windows-x64-binaries.zip` (`389514203` bytes, SHA-256 `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`)
- **`sdk_preflight` Template (Muse確定待ち)**: `v1:witness-final-timeseries-pg18-7-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`
```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 -f expected_commit=7e112b843c8ef1b687d2e09d35c2e07aef3ed049 -f slot='timeseries|18' -f mode=runtime_witness -f allow_pinned_get=<MUSE_CONFIRMED_ALLOW_PINNED_GET> -f sdk_preflight='v1:witness-final-timeseries-pg18-7-dependency-bridge-v1:7e112b843c8ef1b687d2e09d35c2e07aef3ed049:<MUSE_CONFIRMED_EPOCH>:<MUSE_CONFIRMED_RAW_APPROVAL_SHA256>:c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347' -f private_input_envelope='<MUSE_CONFIRMED_PRIVATE_INPUT_ENVELOPE>'
```

## Blockers by Owner

- **`dot`**:
  1. `DOT-RUNTIME-WITNESS-SAME-RUN`: live `7e112b843c8ef1b687d2e09d35c2e07aef3ed049` の `single-slot-final.py:91-93,105,111,114,322-335` は `same_run` を `pg_tle|17` (`BUILD_COMPARE`) と `q3c` (`BUILD_COMPARE`) に限定しており、`runtime_witness` 12枠への same-Run 拡張または trusted local-original 配線が必要。
- **`Muse`**:
  1. `MUSE-1` / `MUSE-2` / `MUSE-3`: `allow_pinned_get`・`sdk_preflight`・`private_input_envelope` の3入力確定（Muse確定待ち）。
  2. `MUSE-UPSTREAM-PROVIDERS`: 上流 provider（`pg_cron|15..18`, `pg_partman|15..18`, `pgfr_record|15..18` `build_compare`）の実測最終出力および `producer_normal_cleanup: true`（`single-slot-final.py:144-155`）。
  3. `MUSE-SEQ-ORDER`: PR `#592` 固定順序ゲート（`seq 20`–`23`, `seq 38`–`45`）。
- **`Gemini`**: なし。
- **`Owner`**: なし（正式収録・公開・署名・マージなし）。
