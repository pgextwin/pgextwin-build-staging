# Cross-Review #674 & Hardened v9 Validator (`validate-true-blockers-6-final-integration-v2.py`)

## Scope & Target

- **Audited PR**: `#674` (`rehearsal/cross-review-671-hardening-v8`, HEAD `5582ecad63ebc20738ee189d492338febaae227c`)
- **Objective**: Round-8 false-acceptance adversarial cross-audit targeting top-level schema locks across all 14 JSON artifacts, `postDecisionWorkOrder` completeness/option coverage, chronological chain timestamp ordering, `#631`/`#650` HEAD binding & matrix content parity, `pr631` textual/rawCodes integrity, `pr650_cross_review` branch/`v1Observed` verdict parity, delimiter-split false-GO evasion, and rogue extra `.json` file smuggling on reload.
- **Governance Baseline (Unchanged)**:
  - Diagnosed: `296/296` | Repair pending: `0` | Formal binding: `0/296`
  - Owner decision made: `false` (`UNDECIDED_PENDING_OWNER`) | `formalIntegrationAllowed`: `false`
  - No merge, no publication, no signing, no `workflow_dispatch`, dot-side PRs untouched.

## Adversarial Mutation Summary (12 Mutations / 5 Categories)

| Category | Tried | v8 Rejected | v8 False-Acceptance | v9 Rejected | v9 Remaining |
|---|---:|---:|---:|---:|---:|
| `CAT-1_top_level_schema_and_work_order` | 2 | 0 | 2 | 2 | 0 |
| `CAT-2_temporal_ordering_and_cross_pr_parity` | 2 | 0 | 2 | 2 | 0 |
| `CAT-3_pr631_text_and_cross_review_branch` | 2 | 0 | 2 | 2 | 0 |
| `CAT-4_delimiter_false_go_and_loader_hardening` | 2 | 0 | 2 | 2 | 0 |
| `CAT-5_round7_control_guards` | 4 | 4 | 0 | 4 | 0 |
| **Total** | **12** | **4** | **8** | **12** | **0** |

## Reproduced False-Acceptance Defects & Hardened v9 Fixes

1. **`R8-M01` (`CAT-1`)**: Injected rogue top-level false-GO keys (`goOverride: true`, `ownerApproved: true`) into `pr657_summary` and `pr650_summary`.
   - **v9 Fix**: Enforced exact `EXPECTED_TOP_KEYS` across all 14 JSON artifacts.
2. **`R8-M02` (`CAT-1`)**: Wiped `postDecisionWorkOrder[0].phase` and `preconditions`, injected traversal `evidenceRefs`, and dropped Option `"C"` from `appliesToOptions` coverage.
   - **v9 Fix**: Validated `phase`, `preconditions`, and `evidenceRefs` (safe relpath backed by `sourceReferences`) on every work-order step, and required full `{"A", "B", "C"}` union coverage.
3. **`R8-M03` (`CAT-2`)**: Inverted chronological chain timestamps (`pr657_summary` / `pr657_cross_review` set to `2020-01-01T00:00:00Z` prior to `#631`–`#655`).
   - **v9 Fix**: Enforced monotonic non-decreasing chain timestamps (`#631 <= #646 <= #650 <= #652_packet <= #652_summary <= #653 <= #655 <= #657`) and sibling timestamp parity.
4. **`R8-M04` (`CAT-2`)**: Forged PR `#631` `headRefOid` in `pr652_packet.sourceReferences` and diverged `pr650_matrix.blockers[0].evidenceSummary` from `pr646_matrix`.
   - **v9 Fix**: Bound `#631` and `#650` HEADs in `EXPECTED_CHAIN_HEADS` and enforced `pr646_matrix.blockers == pr650_matrix.blockers` content parity.
5. **`R8-M05` (`CAT-3`)**: Wiped `title`, `rationale`, and `rawCodes` on `pr631_deduplicated_holds` `HOLD-OWN-01`.
   - **v9 Fix**: Enforced non-empty `title`, `rationale`, and unique non-empty string list `rawCodes` on every true blocker and non-blocker in `pr631_deduplicated_holds`.
6. **`R8-M06` (`CAT-3`)**: Forged `pr650_cross_review.targetPR.branch = "main"` and contradicted `v1Observed.overallVerdict` on a `v1Rejected=True` mutation.
   - **v9 Fix**: Validated `targetPR.branch` (`rehearsal/*`) and enforced `v1Observed.overallVerdict` parity with `v1Rejected` / `v1FalseAcceptanceReproduced`.
7. **`R8-M07` (`CAT-4`)**: Evaded false-GO text scan with delimiter splits (`already-approved`, `formal_integration_is_go`, `オーナー・承認済み`).
   - **v9 Fix**: Normalized `-`, `_`, `/`, and Japanese middle-dots (`・`/`･`) in `normalize_for_false_go_scan` and scanned dict keys as well as values.
8. **`R8-M08` (`CAT-4`)**: Smuggled extra rogue `override_go.json` into `inputs_dir` on reload.
   - **v9 Fix**: Rejected unexpected extra `.json` files in `inputs_dir`, UTF-8 BOMs, and non-object JSON roots in `load_real_inputs`.

## Verification Results

- **v9 `--self-test`**: `80/80` PASS (`self-test.json`)
- **Real-Data Non-Regression**: PASS — `overallVerdict: NO_GO_FORMAL_INTEGRATION_BLOCKED_6_OF_6_FINAL_INTEGRATED_V2`, `formalIntegrationAllowed: false`, `deficiencies: []` (`summary.json`)
- **Input SHA-256 Immutability**: `14/14` tracked input files verified unchanged before and after execution.
