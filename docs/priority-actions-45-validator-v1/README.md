# Priority Actions 45-Row Decision Validator & HOLD Evidence (v1)

## Scope & Governance
- **Purpose**: Mechanically validate all **45 priority action rows** (`PR #603: docs/priority-bridge-closure-cross-audit-v1/priority-actions-45.json`) for static evidence integrity, missing actual-execution inputs, and HOLD subjects using **only existing public `pgextwin/catalog` (`69cebbe314d2f0ae44406d215c6184c30ded020b`) and `pgextwin/pgextwin-build-staging` (PR `#603` `a18617601e8c1fef3e94ab1bee3d016d5b37b185`, PR `#615` `5b875dad7fb1c832b335bb28938297c2bae570d9`) records**.
- **Strict Constraints**: Zero new external lookups, zero fabrication, zero formal binding (`0/296`), zero publication, zero signing, zero merge, zero `workflow_dispatch`, zero external contact, zero production data mutation.
- **Governance Baseline**: Diagnosed `296/296`, Repair pending `0`, Formal binding `0/296`, Dispatch `0`.
- **Validator Script**: `scripts/validate-priority-actions-45.py` (Python 3 stdlib only, read-only with SHA-256 input immutability verification across 26 tracked files, built-in `--self-test` **8/8 PASS**).

## Summary Counts

| Metric | Count | Notes |
|---|---:|---|
| Target priority action rows | **45** | `BUILD_COMPARE`: 37, `BRIDGE_WITNESS`: 8 |
| Static evidence valid + Actual HOLD (`STATIC_EVIDENCE_VALID_ACTUAL_HOLD`) | **45** | All 45 rows pass static pins, public catalog lookup, and linked crosschecks |
| Static evidence deficient (`STATIC_EVIDENCE_DEFICIENT`) | **0** | Zero missing static fields, zero hash/catalog/crosscheck mismatches |
| Actual ready / No HOLD (`ACTUAL_READY_NO_HOLD`) | **0** | All 45 rows remain HOLD awaiting actual host intake, private build, and owner approval |
| Linked PR `#603` crosschecks | **232 / 232 PASS** | Full `crosscheck-237.json` file: **237 / 237 PASS** |
| Built-in self-test (`--self-test`) | **8 / 8 PASS** | Covers `BUILD_COMPARE` HOLD, `BRIDGE_WITNESS` 5-subject HOLD, deficient row detection, `ACTUAL_READY` discrimination, immutability |
| Input immutability (`SHA-256`) | **26 / 26 unchanged** | `inputImmutabilityVerified: true` |

## Breakdown by Extension & PostgreSQL Major
- **11 Extensions**: `http` (5), `pg_partman` (5), `pg_tle` (5), `roaringbitmap` (5), `rum` (5), `pg_cron` (4), `pgfr_analyze` (4), `pgfr_record` (4), `timeseries` (4), `pg_hint_plan` (3), `pg_bigm` (1).
- **PG Majors**: PG15 (10), PG16 (9), PG17 (10), PG18 (10), PG19 (6).
- **Prior Review Join States**: `SUCCESS_CANDIDATE_ADOPTION_ROW_PENDING` (33), `BOUNDED_CANARY_AND_REPORTED_TRUE_REHASH_JOINED` (10), `BOUNDED_RECEIPT_AND_REPORTED_TRUE_REHASH_JOINED` (2).
- **Extra Local Source Dependencies (`physicalExtraLocalSourceKeys`)**: `winflex` (8), `curl` (5), `none` (32).
- **NOTICE 83-Slot Overlap (`notice83Overlap`)**: `true` (22), `false` (23).

## Missing Actual-Execution Fields & HOLD Subjects (Zero Fabrication)
All **45/45** rows are missing the following 8 actual-execution fields (recorded as `null` / `0` in `priority-actions-45.json`):
- `proofSelection.finalEffectiveRecipeSha256` (`45/45`)
- `actual.sdkActualHostIntake` (`45/45`)
- `actual.privateCandidateHead` (`45/45`)
- `actual.workflowHead` (`45/45`)
- `actual.genuineApprovalSha256` (`45/45`)
- `actual.actualFinalPackageSha256` (`45/45`)
- `actual.actualReviewResult` (`45/45`)
- `actual.formalBindingCount == 0` (`45/45`)

**HOLD Subject Breakdown**:
- **4 Core HOLD Subjects (all 45/45 rows)**:
  - `MUSE_TRUSTED_HOST_ORIGINALS` (45)
  - `ACTUAL_PRIVATE_CANDIDATE_AND_STANDARD_WORKFLOW` (45)
  - `ACTUAL_FINAL_OUTPUT_AND_RECIPE_BINDING` (45)
  - `TRUE_APPROVAL_PER_ACTUAL_FRAME` (45)
- **Additional Bridge HOLD Subject (12/45 rows)**:
  - `ACTUAL_BRIDGE_RUNTIME_EVIDENCE` (12 = 4 `BUILD_COMPARE` consumer rows + 8 `BRIDGE_WITNESS` rows)
- **Combinations**: 4 HOLD subjects only = **33 rows**; 5 HOLD subjects = **12 rows**.

## Files Included
- `scripts/validate-priority-actions-45.py` — Read-only validator & self-test script
- `docs/priority-actions-45-validator-v1/README.md` — This report
- `docs/priority-actions-45-validator-v1/summary.json` — Machine-readable summary & counts
- `docs/priority-actions-45-validator-v1/rows-45-verdicts.json` — Row-by-row verdicts, evidence fields, missing actual fields, and HOLD subjects for all 45 rows
- `docs/priority-actions-45-validator-v1/hold-breakdown.json` — Aggregated HOLD subject & extra local source dependency breakdown
- `docs/priority-actions-45-validator-v1/self-test.json` — Synthetic self-test evidence (`8/8` PASS)
