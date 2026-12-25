# Offline vs. Live-Environment Boundary Validator for `#631` `implementation-missing` & `live-check` True Blockers

- **Anchor PRs**:
  - `pgextwin/pgextwin-build-staging#631` (`HEAD e88d9e2f8a68a34281f0255d3680090438fa20d4`) — True blockers `HOLD-IMPL-03` (`implementation-missing`), `HOLD-LIVE-01` (`live-check`), `HOLD-LIVE-02` (`live-check`)
  - `pgextwin/pgextwin-build-staging#635` (`HEAD 9963087b9a037fbed20fe58fdb712f3711d90c45`) — Hardened `#634` dependency-supply-28 validator v2
- **Mode**: Strictly read-only against existing public catalog (`repo_build_ro/extensions/*/extension.json`) and staging records (`#616`–`#620`, `#622`, `#626`, `#630`, `#631`, `#635`). Does NOT touch dot's `#628`/`#629`/`#632`/`#636`/`#638`.

## Classification Summary

- **Overall verdict**: `NO_GO_IMPL_LIVE_3_OF_3_REQUIRE_LIVE_OR_PRIVATE_ENV` (`deficiencies: []`)
- **True blockers closable offline alone**: **`0/3`** (`3/3` require live environment or authorized private workflow execution)

| Blocker | Category | Total Units | Offline Implementable / Verifiable | Live / Private Env Required (Pending) | Live Env Observed |
|---|---|---:|---:|---:|---:|
| `HOLD-IMPL-03` | `implementation-missing` | 9 | 7 (draft PRs `#616`, `#617`, `#618`, `#619`, `#620`, `#622`, `#626`) | 2 (private workflow merge/apply + PGPORT private guard apply) | 0 |
| `HOLD-LIVE-01` | `live-check` | 68 | 28 (`#635` 28-edge static DAG/crosscheck/historical precheck) | 40 (`#635` 28-edge live runtime + `#630` 12 `ACTUAL_BRIDGE_RUNTIME_EVIDENCE` rows) | 0 |
| `HOLD-LIVE-02` | `live-check` | 6 | 3 (`#619` static scan + `#622` 9 host-snapshot fixtures + 14 numeric cases) | 3 (live Windows `netsh`, TCP `bind`, `pg_ctl`/`postgres.exe` start) | 0 |
| **Total** | **`implementation-missing` (9) + `live-check` (74)** | **83** | **38** | **45** | **0** |

## Verification & Governance

- **Self-test (`--self-test`)**: `10/10` PASS (normal boundary separation + 9 adversarial/negative checks covering `bool`-as-`int` rejection, missing blocker ID, `#619`/`#622` `windowsHostObserved` contradiction, `bind>0` without Windows host, `#635` `dagAcyclic=false` & count mismatch, case/whitespace duplicate edges, `#630` count mismatch, nonzero formal binding, and read-only SHA-256 immutability).
- **Input SHA-256 immutability**: `true` (`10/10` tracked input files unchanged before/after execution).
- **Boundary & Governance**: dot's `#628`/`#629`/`#632`/`#636`/`#638` untouched; diagnosed `296/296`, repair pending `0`, formal binding `0/296`, dispatches `0`.
