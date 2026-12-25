# Adversarial False-Acceptance Cross-Audit & Hardening v2 for PR #646 (`validate-true-blockers-6-coverage.py`)

- **Target PR**: `pgextwin/pgextwin-build-staging#646` (`rehearsal/true-blockers-6-final-coverage-validator-v1`, `HEAD 1605471fa8013f773d722373e796a64446ea9945`)
- **Audit totals (`12` mutations across `6` categories)**:
  - `#646` v1: `4` correctly rejected / **`8` false-acceptance defects reproduced** (`M01`–`M08`)
  - Hardened v2: **`12/12` strictly rejected** / **`0` false-acceptance remaining**
- **Boundary**: New rehearsal branch `rehearsal/cross-review-646-hardening-v2` from `origin/main`; `#646` branch and dot PRs untouched.

## Categorized Mutation Counts & Reproduced Defects

| Category | Tried | v1 Rejected | v1 False-Accept | v2 Rejected | Reproduced Defect IDs |
|---|---:|---:|---:|---:|---|
| `CAT-1_cross_review_forgery` | 2 | 0 | 2 | 2 | `M01` (`#645` non-regression false / `v2StrictlyRejected=0` / `passedCount=0`), `M02` (`#635` non-regression false / `passedCount=1`) |
| `CAT-2_pending_count_zeroing` | 2 | 0 | 2 | 2 | `M03` (`#639` `actualClosureUnsupplementableHold=0`), `M04` (`#645` `liveOrPrivateEnvRequiredPending=0`) |
| `CAT-3_owner_and_ready_tamper` | 2 | 0 | 2 | 2 | `M05` (`#630` `actualReadyRows=45` & `overallHoldRows=0`), `M06` (`#615` `diagnostic.formal=10`) |
| `CAT-4_pr642_baseline_tamper` | 1 | 0 | 1 | 1 | `M07` (`#642` `inputImmutabilityVerified=false` & `formalBinding=5`) |
| `CAT-5_pr635_graph_tamper` | 1 | 0 | 1 | 1 | `M08` (`#635` `graphClosure.cycleNodes` non-empty & `linkedCrosscheckPassed=0`) |
| `CAT-6_control_guards` | 4 | 4 | 0 | 4 | — (existing guards confirmed) |
| **Total** | **12** | **4** | **8** | **12** | **`8/8` fixed & verified** |

## Verification & Non-Regression (v2)

- **v2 `--self-test`**: **`20/20` PASS** (original 12 checks + 8 regression checks for `M01`–`M08`).
- **Unmodified real-data non-regression**: `NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_COVERED` (`formalIntegrationAllowed: false`, `deficiencies: []`, `owner-decision: 1`, `data-missing: 2`, `implementation-missing: 1`, `live-check: 2`, `11/11` input SHA-256 unchanged).
- **Governance**: Diagnosed `296/296`, repair pending `0`, formal binding `0/296`, dispatches `0`.
