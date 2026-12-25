# Adversarial False-Acceptance Cross-Audit & Hardening v2 for PR #642 (`validate-impl-live-boundary.py`)

- **Target PR**: `pgextwin/pgextwin-build-staging#642` (`rehearsal/impl-live-boundary-validator-v1`, `HEAD bcb83355d5bb7e489583b749102726793cca711e`)
- **Baseline check**: Existing `#642` v1 `--self-test` confirmed `10/10` PASS before adversarial audit.
- **Audit totals (`12` adversarial mutations across `6` categories)**:
  - `#642` v1: `4` correctly rejected / **`8` false-acceptance defects reproduced**
  - Hardened v2: **`12/12` strictly rejected** / **`0` false-acceptance remaining**
- **Boundary**: New rehearsal branch `rehearsal/cross-review-642-hardening-v2` from `origin/main`; `#642`'s branch untouched; dot's `#628`/`#629`/`#632`/`#636`/`#638`/`#643` untouched.

## Categorized Mutation Counts & Reproduced Defects

| Category | Tried | v1 Rejected | v1 False-Accept | v2 Rejected | Reproduced Defect IDs |
|---|---:|---:|---:|---:|---|
| `CAT-1_blocker_id` | 2 | 1 | 1 | 2 | `M01` (duplicate `HOLD-IMPL-03` swallowed by dict comprehension) |
| `CAT-2_live_promotion` | 2 | 0 | 2 | 2 | `M03` (`#635` `FINAL_CLOSURE_COMPLETE` + `newRuntimeRuns=1` contradicting `#620`/`#626=0` -> `liveEnvObserved=1`), `M04` (`liveNetshExecuted=True` while `windowsHostObserved=False`) |
| `CAT-3_type_bounds` | 2 | 1 | 1 | 2 | `M05` (`bool`/`str`/negative values in `#619` & `#622` offline count fields) |
| `CAT-4_unit_truncation_manifest` | 2 | 0 | 2 | 2 | `M07` (`#630` `ACTUAL_BRIDGE_RUNTIME_EVIDENCE` zeroed out -> silently dropped 12 rows), `M08` (`pr_manifest` `MERGED`/`isDraft=False`/invalid SHA/empty `allFiles`) |
| `CAT-5_graph_and_governance` | 2 | 0 | 2 | 2 | `M09` (`#635` `globalDeficiencies`/`cycleNodes`/`duplicateEdgeKeys`), `M10` (`#619` `productionCodeMutated=True` & baseline `diagnosticSlots=999`/`repairPendingSlots=5`) |
| `CAT-6_control_guards` | 2 | 2 | 0 | 2 | — (existing guards confirmed) |
| **Total** | **12** | **4** | **8** | **12** | **`8/8` fixed & verified** |

## Verification & Non-Regression (v2)

- **v2 `--self-test`**: **`18/18` PASS** (original 10 checks + 8 regression checks for `M01`, `M03`, `M04`, `M05`, `M07`, `M08`, `M09`, `M10`).
- **Unmodified real-data non-regression**: `NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV` (`deficiencies: []`, `83` units = `38` offline + `45` live/private required + `0` live observed, `10/10` input SHA-256 unchanged).
- **Governance**: Diagnosed `296/296`, repair pending `0`, formal binding `0/296`, dispatches `0`.
