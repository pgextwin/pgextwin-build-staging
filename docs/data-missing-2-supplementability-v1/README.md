# Read-Only Supplementability Validator for `#631` `data-missing` True Blockers (`HOLD-DATA-01` & `HOLD-DATA-02`)

- **Anchor PRs**:
  - `pgextwin/pgextwin-build-staging#631` (`HEAD e88d9e2f8a68a34281f0255d3680090438fa20d4`) — `trueFormalIntegrationBlockers` (`data-missing`: `HOLD-DATA-01`, `HOLD-DATA-02`)
  - `pgextwin/pgextwin-build-staging#635` (`HEAD 9963087b9a037fbed20fe58fdb712f3711d90c45`) — Hardened `#634` dependency-supply-28 validator v2 (`28/28` `STATIC_CLOSURE_VALID_ACTUAL_HOLD`, `0/28` `FINAL_CLOSURE_COMPLETE`)
- **Mode**: Strictly read-only against existing public catalog (`repo_build_ro/extensions/*/extension.json`) and staging records (`#603`, `#615`, `#617`, `#618`, `#630`, `#631`, `#635`, plus read-only `#628`/`#629`/`#632`). No external lookup, no formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no upstream contact.

## Supplementable vs. Unsupplementable Summary

- **Overall verdict**: `NO_GO_DATA_MISSING_2_OF_2_UNSUPPLEMENTABLE_ACTUAL_HOLD` (`deficiencies: []`)
- **True `data-missing` blockers closable from existing public catalog & staging alone**: **`0/2`** (`2/2` remain `UNSUPPLEMENTABLE_ACTUAL_HOLD`)

| Blocker | Scope | Total | Static Ref Complete | Static Ref Partial | Static Ref Missing | Actual Closure Supplementable | Actual Closure Unsupplementable (HOLD) |
|---|---|---:|---:|---:|---:|---:|---:|
| `HOLD-DATA-01` | `HOST9` (Trusted Windows host originals) | 9 | 6 | 3 (`pg-core:15.20`, `pg-core:16.16`, `curl`) | 0 | **0** | **9** |
| `HOLD-DATA-02` | `PRIORITY45` (Priority 45 rows) | 45 | 45 | 0 | 0 | **0** | **45** |
| `HOLD-DATA-02` | `BRIDGE28` (`#635` hardened 28 edges) | 28 | 28 | 0 | 0 | **0** | **28** |
| `HOLD-DATA-02` | `NOTICE83` (83 NOTICE slots / 17 exts) | 83 | 83 (`78` retained + `5` repo ref) | 0 | 0 | **0** | **83** |
| **Total** | **All 4 scopes** | **165** | **162** | **3** | **0** | **0** | **165** |

### Key Findings

1. **`HOLD-DATA-01` (`HOST9`, 9 items)**:
   - **Supplementable (static metadata only)**: All `9/9` have top-level expected metadata (`filename`, `bytes`, `sha256`, `sourceMetadataOrigin`) in `#615`, and `6/9` (`sdk:15`..`sdk:19`, `winflex`) have complete inner `expectedMemberProof` SHA-256s.
   - **Unsupplementable (static inner member SHA-256)**: `3/9` (`pg-core:15.20` `queryjumble.c`, `pg-core:16.16` `queryjumblefuncs*.c`, `curl` `CMakeLists.txt`) have `sha256: null` (`observeExact: true`) even in staging records.
   - **Unsupplementable (actual closure)**: `9/9` have `actualRawHostReceipt: null` (`actualHostAdmissions: 0`), requiring genuine trusted Windows host original supply.
2. **`HOLD-DATA-02` (`PRIORITY45` 45 + `BRIDGE28` 28 + `NOTICE83` 83 = 156 items)**:
   - **Supplementable (static reference only)**: `156/156` have public catalog manifests and staging static references (`PRIORITY45`: `45/45` catalog + `historicalVirtualSelectedManifestSha256`, `37/45` `priorOutputReference`, `22/45` donor manifest; `BRIDGE28`: `28/28` `#635` v2 static valid; `NOTICE83`: `83/83` reference slice = `78` retained-only + `5` repo-supplemented).
   - **Unsupplementable (actual closure)**: `156/156` (`0/156` closable) lack actual final private candidate outputs, `finalEffectiveRecipeSha256`, `#635` actual provider/consumer inner SHA-256 & install maps, and final production NOTICE-closed ZIPs (`finalProductionZipClosedSlots: 0`, `newActualFinalProductionClosure: 0`).

## Verification & Governance

- **Self-test (`--self-test`)**: `8/8` PASS (normal valid HOLD separation + 7 adversarial/negative checks including `bool`-as-`int` rejection, placeholder/FAIL receipt rejection, `#635` count mismatch rejection, missing catalog manifest detection, tampered companion governance rejection, and read-only immutability).
- **Input SHA-256 immutability**: `true` (`10/10` tracked input files unchanged before/after execution).
- **Read-only boundary**: dot's `#628`/`#629`/`#632` untouched (`formalBindingCount: 0`, `dispatches: 0`).
- **Governance baseline**: Diagnosed `296/296`, repair pending `0`, formal binding `0/296`, dispatches `0`.
