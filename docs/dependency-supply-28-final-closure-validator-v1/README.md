# Dependency / Supply 28-Edge Final-Closure Validator (v1)

## Scope & Governance
- **Purpose**: Mechanically validate all **28 dependency / supply edges** (`PR #603: dependency-edges-28.json`) across supply status, historical evidence integrity, DAG graph closure, and remaining HOLD classification (`owner-decision` / `data-missing` / `implementation-missing` / `live-check`), cross-checked strictly against existing staging draft PR records (`#603`, `#617`, `#618`, `#620`, `#626`, `#628`, `#629`, `#632`).
- **Strict Constraints**: Read-only (`10/10` tracked input files SHA-256 unchanged before/after), zero external lookups, zero fabrication, unsupplied/unverified items never marked PASS (`NO-GO / HOLD` explicitly preserved), zero formal binding (`0/296`), zero publication, zero signing, zero merge, zero `workflow_dispatch`.
- **Validator Script**: `scripts/validate-dependency-supply-28-closure.py` (Python 3 stdlib only, built-in `--self-test` **8/8 PASS**).

## Real-Data Execution Summary (`NO_GO_STATIC_GRAPH_VALID_28_OF_28_ACTUAL_HOLD`)

| Metric | Count | Details |
|---|---:|---|
| Target dependency / supply edges | **28** | `CENTRAL_PROVIDER_DEPENDENCY_EDGE`: **20**, `SELECTED_SDK_MEMBER_DEPENDENCY_EDGE`: **8** (`PG15`: 7, `PG16`: 7, `PG17`: 7, `PG18`: 7) |
| Final closure complete (`FINAL_CLOSURE_COMPLETE`) | **0 / 28** | Zero actual final supply / runtime / approval closures |
| Static graph valid + Actual HOLD (`STATIC_CLOSURE_VALID_ACTUAL_HOLD`) | **28 / 28** | DAG acyclic (`0` cycles), `0` duplicate keys, `64/64` linked PR `#603` crosschecks PASS |
| Static or graph deficient (`STATIC_OR_GRAPH_DEFICIENT`) | **0 / 28** | Zero structural/hash/graph regressions |
| Built-in self-test (`--self-test`) | **8 / 8 PASS** | Normal HOLD/COMPLETE + fault detection (cycle, duplicate, corrupted SHA, cross-PG mismatch, false-acceptance guard, SHA-256 immutability) |
| Input SHA-256 immutability | **10 / 10 unchanged** | `inputImmutabilityVerified: true` |

## Remaining HOLD Classification Across All 28 Edges
Each of the 28 unsupplied edges carries all 4 HOLD categories simultaneously:
- **`owner-decision` (`28 / 28` edges)**: `actual.formalBindingCount == 0` (28), `actual.trueActualProducerAndRuntimeApproval == null` (20), `actual.trueActualRuntimeApproval == null` (8).
- **`data-missing` (`28 / 28` edges)**: `actual.providerFinalInnerSha256 == null` (20), `actual.consumerFinalInnerSha256 == null` (20), `actual.providerFinalInstallMap == null` (20), `actual.hostActualWholeSdkReceipt == null` (8).
- **`implementation-missing` (`28 / 28` edges)**: Companion verifier & runtime-boundary draft PRs (`#617`, `#618`, `#620`, `#626`, `#628`, `#629`, `#632`) remain unmerged (`mergedPRs: 0`, companion actual reviewable/closure count `0`).
- **`live-check` (`28 / 28` edges)**: `actual.consumerRuntimeBeforeAfter == null` (20), `actual.consumerActualRuntimeMemberBeforeAfter == null` (8).

## Files Included (5 files)
- `scripts/validate-dependency-supply-28-closure.py` — Read-only validator & self-test script
- `docs/dependency-supply-28-final-closure-validator-v1/README.md` — This report
- `docs/dependency-supply-28-final-closure-validator-v1/summary.json` — Machine-readable summary, SHA-256 input hashes, graph closure & companion PR audit
- `docs/dependency-supply-28-final-closure-validator-v1/edges-28-verdicts.json` — Edge-by-edge verdicts, evidence, missing actual fields & HOLD categories for all 28 edges
- `docs/dependency-supply-28-final-closure-validator-v1/self-test.json` — Built-in synthetic self-test evidence (`8/8` PASS)
