# HOLD-LIVE-01 First-Slot (`pg_cron|16`) Unchanged `#622` Stage Readback Wire (`v1`)

**Staging draft only — do not merge, publish, sign, or dispatch from staging.**

## Purpose

Stacked directly on `#926` (`#842` ← `#847` ← `#850` ← `#926`), this PR closes the remaining execution-wiring gap in `scripts/final-private-prep/single-slot-final.py` so that dispatching the first `HOLD-LIVE-01` producer slot (`pg_cron|16`, `mode=build_compare`, scope `build-final-pg-cron-pg16-16-private-compare-v1`) produces a sole `readback.json` artifact that unchanged `#622` (`scripts/review-final-private-build-output.py`) can review directly without modifying `#622` or `build/scripts/invoke-final-private-diagnostic.ps1`.

## Exact Gap Closed

Even after `#850` (`stage.preflight.guardObservedEpoch` + `stage.preflight.sdkPreflight`) and `#926` (dedicated sole `readback.json` artifact + separate `unsigned-inner.zip` artifact), `single-slot-final.py` omitted 12 `stage.*` fields required by unchanged `#622` lines 270–322:

- `stage.candidateSourceHead`
- `stage.extensionUpstreamCommit`
- `stage.sourceReceiptSha256`
- `stage.toolchainReceiptSha256`
- `stage.noticeInputRosterSha256`
- `stage.sdkIntakeReceiptSha256`
- `stage.reviewedWorkflowRawSha256`
- `stage.transportReceiptSha256`
- `stage.isolationPreflightSha256`
- `stage.winflexHostIntakeReceiptSha256`
- `stage.curlSourceReceiptSha256` (`http` slots only)
- `stage.providerInputs` (empty `{}` for `pg_cron|16`; populated for `pgfr_record|16`)
- `stage.installedMemberCount` (all 6 comparison branches)

## Changes

1. `scripts/final-private-prep/single-slot-final.py`: adds `project_build_compare_stage(result, m, row)`, invokes it in the `BUILD_COMPARE` post-driver readback path, and sets `result["stage"]["installedMemberCount"]` beside `result["stage"]["installedMemberRosterSha256"]`.
2. `scripts/final-private-prep/test-hold-live-01-first-slot-622-stage-wire.py`: offline unit + unchanged `#622` end-to-end replay test for `pg_cron|16`, `pgfr_record|16`, and `http|16`.

## Remaining External / Live Conditions

- Candidate integration of `#842` → `#847` → `#850` → `#926` → this PR on `pgextwin/private-prep` (`candidate/final-296-v1`), plus effective-recipe recalculation.
- Fresh genuine per-slot approval and actual `workflow_dispatch` execution by Muse for `pg_cron|16` (and subsequent bridge slots).
- `HOLD-OWN-01` remains owner-only; formal binding remains `0/296`.
