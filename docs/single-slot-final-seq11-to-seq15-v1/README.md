# Single-Slot Final `seq 11`–`seq 15` Direct Dispatch Input Confirmation Pack

- **Target slots (PR `#592` fixed order — central provider block)**: `seq 11` (`pg_cron|16`), `seq 12` (`pg_cron|15`), `seq 13` (`pg_cron|17`), `seq 14` (`pg_cron|18`), `seq 15` (`pg_partman|16`)
- **Overall dispatch GO/NO-GO verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Scope**: Read-only cross-check of PR `#686` (`4f08196b103abf462ee70975e3487de8581c1bb6`), PR `#687` (`4c8ea5d32585991c442224ccaa29f82f231dbf3f`), and PR `#680` (`candidate/final-296-v1`, `3662a4af803b123688d6f912ff0ecb05a8547584`). No dot-owned paths (`.github/workflows/`, `extensions/`, `metadata/`, `candidate/final-296-v1`) were modified.

## Per-Slot `workflow_dispatch` Verbatim Summary (`.github/workflows/single-slot-final.yml`)

Target: `pgextwin/private-prep` (private repo), ref `refs/heads/candidate/final-296-v1`, runner `windows-2022`, `run_attempt == 1`.

| Seq | `slot` (confirmed) | `mode` (confirmed) | `expected_commit` (`dot`) | `allow_pinned_get` (`Muse`) | `sdk_preflight` (`Muse`) | Host SDK (Run `51808551945`) | Downstream Bridge Edges (`#685`) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 11 | `pg_cron|16` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:16` verified (`private-prep`) | 3 (`pgfr_analyze\|16`, `pgfr_record\|16`, `timeseries\|16`) | **`NO-GO / HOLD`** |
| 12 | `pg_cron|15` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:15` verified (`private-prep`) | 3 (`pgfr_analyze\|15`, `pgfr_record\|15`, `timeseries\|15`) | **`NO-GO / HOLD`** |
| 13 | `pg_cron|17` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:17` verified (`private-prep`) | 3 (`pgfr_analyze\|17`, `pgfr_record\|17`, `timeseries\|17`) | **`NO-GO / HOLD`** |
| 14 | `pg_cron|18` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:18` verified (`private-prep`) | 3 (`pgfr_analyze\|18`, `pgfr_record\|18`, `timeseries\|18`) | **`NO-GO / HOLD`** |
| 15 | `pg_partman|16` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:16` verified (`private-prep`) | 1 (`timeseries\|16`) | **`NO-GO / HOLD`** |

For every slot (`seq 11`–`seq 15`): **2/5** `workflow_dispatch` inputs confirmed verbatim (`slot`, `mode`), **3/5** undetermined (`expected_commit` -> `dot`, `allow_pinned_get` / `sdk_preflight` -> `Muse`).

## Cross-Check Highlights (PR `#686` vs PR `#680`)

- **100% static alignment across all 5 slots** on `upstream_ref`, `upstream_commit`, `sdk` filename/bytes/SHA-256, and `priorSupplyArtifact` / `priorInnerSha256` / `priorInstallRosterSha256`.
- **`pg_cron` (`seq 11`–`seq 14`)**:
  - 3 NOTICE-83 files under `build/extensions/pg_cron/licenses/` (`THIRD-PARTY-SOURCES.json`, `UC-BERKELEY-BITSTRING-NOTICE.txt`, `VIXIE-CRON-NOTICE.txt`) present in PR `#680`.
  - `effective-recipes-delivery-index.json` `manifest_sha256` (`cace83c3...`) differs from PR `#680` `extensions/pg_cron/extension.json` (`a32d96ed...`).
  - Slot hold: `CENTRAL_PROVIDER_BINDING`.
- **`pg_partman|16` (`seq 15`)**:
  - `extensions/pg_partman/extension.json` SHA-256 (`e4a3f001d4ad102a96c5a31d478e2f6bf3e249cf8d7e6a62c6dab300a6833f5c`) matches `effective-recipes-delivery-index.json` `manifest_sha256`.
  - Slot holds: `PARTMAN_SELECTED_ADAPTER_AND_BGWDLL`, `CENTRAL_PROVIDER_BINDING`.
- **Shared blockers (`DOT-1`, `DOT-2`, `DOT-3`, `MUSE-1`, `MUSE-2`)**:
  - `DOT-1` (`dot`): `pgport-live-observe` Run `51808556068` failed (`completed/failure`).
  - `DOT-2` (`dot`): `scripts/final-private-prep/single-slot-final.py:177` expects `metadata/final-private-prep/effective-recipes.json`, absent in PR `#680` (only `effective-recipes-delivery-index.json` exists, `actual_final_runtime_recipe_sha256: null`).
  - `DOT-3` (`dot`): Final `candidate/final-296-v1` HEAD (`expected_commit`) and central provider holds.
  - `MUSE-1` / `MUSE-2` (`Muse`): Per-Run `allow_pinned_get` and fresh one-slot `sdk_preflight` capsule at dispatch time.

## Files

- `seq11-to-seq15-dispatch-inputs.json` — Complete verbatim `seq 11`–`seq 15` direct dispatch inputs, PR `#686`/`#680`/`#687` cross-check, and prerequisite counts.
- `seq11-to-seq15-blockers-and-owners.json` — Owner-separated shared and per-slot blocker register (`dot` vs `Muse`).
