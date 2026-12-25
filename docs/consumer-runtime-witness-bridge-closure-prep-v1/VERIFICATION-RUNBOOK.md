# Consumer Runtime Witness & Bridge Closure Verification Runbook (Existing Tools Only)

> Uses **only** existing reviewed scripts and locks from PR #586, #590, #592, #598, #603, #622, #636, and #617. No new validator, no hardening, no workflow changes.

## 1. Stage the 10 SHA-Pinned Public Donor Inputs (Read-Only)
Extract the exact 10 files listed in `bridge-closure-inputs-28.json` (`pinnedPublicDonorFiles`) into a private read-only directory `<REVIEWED_INPUTS_DIR>` and verify every SHA-256 matches before execution:
- Historical mode requires the 5 files from PR #590 (`f8628c8237`), PR #598 (`a3faaea15c`), and PR #603 (`a18617601e`).
- Final mode requires all 10 files (adding PR #622 `a18792d41a`, PR #592 `89260da2c2`, and PR #586 `7d9a818f2b`).

## 2. Execution Order Before Verification (Muse Manual Dispatch Only)
Follow PR #592 `single-slot-order.csv` strictly (providers before consumers, same PG major):
1. Host static intake of `sdk:15`, `sdk:16`, `sdk:17`, `sdk:18` (PR #598 `EXACT_STATIC_LOCAL_BYTES_ONLY` receipts).
2. Providers: `pg_cron|15..18` (seq 11–14) and `pg_partman|15..18` (seq 15–19) → `pgfr_record|15..18` (seq 20–23, both consumer of `pg_cron` and provider to `pgfr_analyze`).
3. Consumers: `pgfr_analyze|15..18` (seq 38–41) and `timeseries|15..18` (seq 42–45, Policy A 1/3 bounded runtime witness).
4. Before each manual single-slot dispatch, prepare/validate the private frame using existing PR #592 `scripts/prepare-final-candidate-frame.py`.

## 3. Existing Verification Commands (PR #636 `11ba5110a1`)
### Historical Mode (Retained Data)
```bash
python3 scripts/review-dependency-bridge-batch.py \
  --reviewed-inputs <REVIEWED_INPUTS_DIR> \
  --mode historical \
  --files <PRIVATE_HISTORICAL_MAP.json>
```
### Final Mode (After Authorized Single-Slot Runs)
```bash
python3 scripts/review-dependency-bridge-batch.py \
  --reviewed-inputs <REVIEWED_INPUTS_DIR> \
  --mode final \
  --files <PRIVATE_FINAL_MAP.json>
```
- `<PRIVATE_FINAL_MAP.json>` carries three top-level objects: `providers` (12 keys), `sdkReceipts` (`"15"`..`"18"`), and `consumers` (12 keys) with absolute local paths to actual private receipts/ZIPs/approvals (exact field schema documented in PR #636 `docs/dependency-bridge-batch-v1/README.md` and `bridge-closure-missing-inputs.json`).
- Incomplete 28-edge inputs return non-zero (`HOLD_ACTUAL_FINAL_EDGE` / `HOLD_EXISTING_RUNTIME_SCOPE_REVIEW`) and always keep `formalBindingCount: 0`.

## 4. NOTICE Closure Cross-Check for `pg_cron` (PR #617 / #684)
After `pg_cron|15..18` final built ZIPs + `.sha256` + `.spdx.json` sidecars exist, run existing PR #617 `scripts/verify-notice-final-closure.py --mode final-closure --require-sidecars`.
