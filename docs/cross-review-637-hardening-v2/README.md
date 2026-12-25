# Adversarial Cross-Review & False-Acceptance Hardening v2 for PR #637 (`validate-data-missing-2-supplementability.py`)

- **Target PR**: `pgextwin/pgextwin-build-staging#637` (`HEAD dd04f8a3ac136ad6a77c0fa23b15fa9ffcc1e6f4`)
- **Scope**: Adversarial false-acceptance cross-audit on real inputs (`HOLD-DATA-01`, `HOLD-DATA-02`; `165` atomic items across `HOST9`, `PRIORITY45`, `BRIDGE28`, `NOTICE83`), minimal hardening (v2), before/after proof, `14`-check self-test, and unmodified real-data non-regression.
- **Read-only boundary**: Companion PRs `#628`/`#629`/`#632`/`#636` (dot) untouched (`#628`/`#629`/`#632` read-only input evidence only).
- **Governance baseline**: Diagnosed `296/296`, repair pending `0`, formal binding `0/296`, merged PRs `0`, workflow dispatches `0`.

## Reproduced False-Acceptance Defects (6/6 Reproduced on #637 v1, 6/6 Strictly Rejected on v2)

| ID | Attack / Mutation on Real Inputs | `#637` v1 | v2 (Hardened) |
|---|---|---|---|
| `CE-1` | Non-string `actualRawHostReceipt` (`{}`, `{"status":"HOLD"}`, `0`) in `HOST9` | Falsely accepted `3` items as `ACTUAL_SUPPLIED` (`deficiencies: []`) | Rejected (`FAIL_VALIDATION_DEFICIENCY`, `actualClosureSupplementable: 0`) |
| `CE-2` | Valid 64-hex `actualRawHostReceipt` contradicting `actualHostStatus=HOLD` & `pr618.actualHostAdmissions=0` | Falsely closed `HOLD-DATA-01` (`closableBlockers: 1`, `actualClosureSupplementable: 9`) | Rejected (`FAIL_VALIDATION_DEFICIENCY`, `closableBlockers: 0`, `actualClosureSupplementable: 0`) |
| `CE-3` | `pr617.perExtension.<ext>.finalProductionZipClosedSlots=5` while `counts.finalProductionZipClosedSlots=0` | Falsely accepted `5` NOTICE slots as `ACTUAL_SUPPLIED` (`deficiencies: []`) | Rejected (`FAIL_VALIDATION_DEFICIENCY`, `pr617_final_closed_sum_mismatch`, `actualClosureSupplementable: 0`) |
| `CE-4` | `PRIORITY45` forged non-40-hex heads (`"ok"`) & weak review token while `state=HOLD` & `pr618.actualFinalOutputs=0` | Falsely accepted `1` row as `ACTUAL_SUPPLIED` (`deficiencies: []`) | Rejected (`FAIL_VALIDATION_DEFICIENCY`, `priority45_invalid_git_sha40_actual`, `actualClosureSupplementable: 0`) |
| `CE-5` | `HOST9` truncated to `2` items with case/whitespace duplicate key (`"SDK:15 "`) | Silently accepted (`hostTotal: 2`, `deficiencies: []`) | Rejected (`hostOriginals_count_mismatch` + `hostOriginals_duplicate_keys`) |
| `CE-6` | `pr635.graphClosure.dagAcyclic=false`, `inputImmutabilityVerified=false`, `pr615.formalOperations=true`, `dispatch=2` | Silently accepted (`deficiencies: []`) | Rejected (`pr635_dag_not_acyclic` + `pr615_non_int_or_bool_governance` + `pr615_nonzero_governance`) |

## Unmodified Real-Data Non-Regression (v2)

- **Overall verdict**: `NO_GO_DATA_MISSING_2_OF_2_UNSUPPLEMENTABLE_ACTUAL_HOLD` (`deficiencies: []`)
- **True `data-missing` blockers closable from public catalog & staging alone**: `0/2` (`2/2` unsupplementable HOLD)
- **All `165` atomic items (`HOST9` 9 + `PRIORITY45` 45 + `BRIDGE28` 28 + `NOTICE83` 83)**:
  - Static/reference layer: `162/165` complete + `3/165` partial (`pg-core:15.20`, `pg-core:16.16`, `curl`) + `0/165` missing
  - Actual formal-closure layer: **`0/165` supplementable / `165/165` unsupplementable HOLD** (`HOLD-DATA-01`: `0/9` vs `9/9`; `HOLD-DATA-02`: `0/156` vs `156/156`)
- **Self-test (`--self-test`)**: **`14/14` PASS**
- **Input SHA-256 immutability**: `true` (`10/10` tracked input files unchanged)
