# Cross-Review & False-Acceptance Hardening for PR #634 (`validate-dependency-supply-28-closure.py`)

- **Target PR**: `pgextwin/pgextwin-build-staging#634` (`HEAD a4f84e2350c1325f1fb403c44f5acfdcdb851e43`)
- **Scope**: Adversarial cross-review of `scripts/validate-dependency-supply-28-closure.py` on real 28 dependency/supply edges (`20` central-provider + `8` selected-SDK-member), minimal hardening (v2), before/after proof, and real-data non-regression.
- **Read-only boundary**: Companion PRs (`#603`, `#617`, `#618`, `#620`, `#626`, `#628`, `#629`, `#632`) were read strictly as immutable input evidence; no files or verdicts in dot's `#628`/`#629`/`#632` were modified.
- **Governance invariants**: Diagnosed `296/296`, repair pending `0`, formal binding `0/296`, merged PRs `0`, workflow dispatches `0`.

## Reproduced False-Acceptance Defects (7/7 Reproduced on v1, 7/7 Rejected on v2)

| ID | Attack / Mutation on Real 28-Edge Inputs | v1 (`#634`) | v2 (Hardened) |
|---|---|---|---|
| `CE-1` | `bool` (`True`/`False`) passed for `outerBytes`, `bytes`, `selectedMemberCount`, `formalBindingCount` | Accepted (`0` deficiencies) | Rejected (`STATIC_OR_GRAPH_DEFICIENT`) |
| `CE-2` | `key` provider/consumer swap + trailing-whitespace duplicate edge key | Accepted (`0` deficiencies) | Rejected (`duplicate_edge_keys` + `key_provider_consumer_mismatch`) |
| `CE-3` | Case-evaded self-loop (`provider: "PGFR_ANALYZE|15"` vs `consumer: "pgfr_analyze|15"`) | Accepted (`dagAcyclic: true`) | Rejected (`dagAcyclic: false`, self-loop/cycle detected) |
| `CE-4` | `pr603_summary.json` count & `formalBindingCount` tamper (`dependencyEdges=99`, `formalBindingCount=5`) | Accepted (`globalDeficiencies: []`) | Rejected (`FAIL_STATIC_OR_GRAPH_DEFICIENCY`) |
| `CE-5` | Missing companion PR (`pr632`) + tampered `pr629` (`formalBindingCount=3`, `actualFinalReviewableEdges=28`) | Accepted (`globalDeficiencies: []`) | Rejected (`missing_companion_pr_evidence:pr632` + count mismatch) |
| `CE-6` | Placeholder/`FAIL` actuals (`providerFinalInstallMap: "TBD"`, `consumerRuntimeBeforeAfter: "FAIL"`) with 64-hex SHAs & `state: "ACTUAL_COMPLETE"` | Falsely accepted as `FINAL_CLOSURE_COMPLETE` | Rejected (`STATIC_OR_GRAPH_DEFICIENT`) |
| `CE-7` | SDK contradiction (`actualWholeSdkOriginalPreviouslyVerified: true` while `hostActualWholeSdkReceipt: null`) | Accepted (`0` deficiencies) | Rejected (`STATIC_OR_GRAPH_DEFICIENT`) |

## Unmodified Real-Data Non-Regression (v2)

- **Overall verdict**: `NO_GO_STATIC_GRAPH_VALID_28_OF_28_ACTUAL_HOLD`
- **Edges evaluated**: `28/28` (`20` `CENTRAL_PROVIDER_DEPENDENCY_EDGE` + `8` `SELECTED_SDK_MEMBER_DEPENDENCY_EDGE`; `PG15`: 7, `PG16`: 7, `PG17`: 7, `PG18`: 7)
- **Final closure complete**: `0/28`
- **Static closure valid / actual HOLD**: `28/28` (`owner-decision`: 28, `data-missing`: 28, `implementation-missing`: 28, `live-check`: 28)
- **Static / graph deficient**: `0` (`globalDeficiencies: []`, `dagAcyclic: true`, `linkedCrosscheck: 64/64`)
- **Input SHA-256 immutability**: `true` (`10/10` tracked input files unchanged before/after execution)
- **v2 self-test (`--self-test`)**: `9/9` PASS

## Included Files

1. `scripts/validate-dependency-supply-28-closure.py` — Hardened v2 validator with `9`-check `--self-test`
2. `docs/cross-review-634-hardening-v2/README.md` — This summary
3. `docs/cross-review-634-hardening-v2/cross-review-634-results.json` — Before/after proof for all 7 counter-examples + non-regression summary
4. `docs/cross-review-634-hardening-v2/summary.json` — Unmodified real-data v2 execution summary
5. `docs/cross-review-634-hardening-v2/edges-28-verdicts.json` — Per-edge v2 verdicts for all 28 edges
6. `docs/cross-review-634-hardening-v2/self-test.json` — v2 `--self-test` (`9/9` PASS) output
