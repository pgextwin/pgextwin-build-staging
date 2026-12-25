# Single-Slot Final Manual Dispatch Direct Input Pack (45 Priority Slots)

## Scope
Provides Muse with a direct, machine-readable and human-scannable manual dispatch input pack for all **45 priority slots** (`seq 1..45`) in exact PR #592 fixed order, assembled **verbatim** from existing public records and draft PR assets (`#592`, `#601`, `#603`, `#604`, `#684`, `#685`).

- **Zero overlap with dot areas**: Does NOT edit `.github/workflows/`, `extensions/`, `metadata/`, or `candidate/final-296-v1` (dot-owned fields `candidateFinalHead`, `effectiveRecipeSha256`, `futureWorkflowHead` are explicitly isolated as `null`).
- **Zero fabrication / zero private original copy / zero new hardening / zero dispatch**.

## Files
- `dispatch-input-pack-45.json`: Per-slot direct input records (`seq 1..45`: extension, PG version, input asset PR/HEAD/SHA pins, expected receipts, prerequisites, dot-area non-overlap separation, and exact PR #592 `prepare-final-candidate-frame.py` command).
- `DISPATCH-ORDER-45.md`: 45-row quick-reference dispatch order table (`seq 1..45`).
- `dispatch-blockers-summary.json`: Separated remaining blocker inventory (`0/45` ready today).

## Counts
- Total priority slots: **45** (`BUILD_COMPARE`: **37** [generation 29 + extra provider 8], `BRIDGE_WITNESS`: **8** [additional consumer 8])
- By extension: `pg_tle` (5), `rum` (5), `pg_cron` (4), `pg_partman` (5), `pgfr_record` (4), `roaringbitmap` (5), `http` (5), `pg_hint_plan` (3), `pg_bigm` (1), `pgfr_analyze` (4), `timeseries` (4)
- Cross-references: NOTICE-83 overlap **22/45** slots (PR #684), bridge-involved **20/45** slots (PR #685)
- Ready for immediate live dispatch: **0/45** (`HOLD_UNSUPPLIED`)

## Verification (Existing Checks Only)
- PR #592 `single-slot-order.csv` vs. PR #603 `priority-actions-45.json` sequence+slot parity: **45/45 PASS**
- Existing PR #592 `scripts/prepare-final-candidate-frame.py --plan <slot-plan.json> --slot "pg_tle|17"` (seq 1) and `--slot "pgfr_analyze|16"` (seq 38): executed cleanly (exit code `2`, `HOLD_NO_DISPATCH_INPUTS`, `actualDispatchPerformed: false`, `formalBindingCount: 0`)
- `python3 -m json.tool` syntax validation on generated JSON files: **PASS**
