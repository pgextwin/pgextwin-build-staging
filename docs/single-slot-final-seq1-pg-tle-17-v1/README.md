# Single-Slot Final `seq 1` (`pg_tle|17`) Direct Dispatch Input Confirmation

- **Target slot**: `seq 1` — `pg_tle|17` (`pg_tle` `v1.5.3` / PostgreSQL `17.12` / `BUILD_COMPARE`)
- **Dispatch GO/NO-GO verdict**: **`NO-GO / HOLD` (`0/1` ready)**
- **Scope**: Read-only cross-check of PR `#686` (`4f08196b103abf462ee70975e3487de8581c1bb6`), PR `#687` (`4c8ea5d32585991c442224ccaa29f82f231dbf3f`), and PR `#680` (`candidate/final-296-v1`, `3662a4af803b123688d6f912ff0ecb05a8547584`). No dot-owned paths (`.github/workflows/`, `extensions/`, `metadata/`, `candidate/final-296-v1`) were modified.

## `workflow_dispatch` Direct Inputs (`.github/workflows/single-slot-final.yml`)

Target: `pgextwin/private-prep` (private repo), ref `refs/heads/candidate/final-296-v1`, runner `windows-2022`, `run_attempt == 1`.

| Input | Type | Status | Value | Owner |
| --- | --- | --- | --- | --- |
| `expected_commit` | `string` | `UNDETERMINED` | `null` (PR `#680` current draft: `3662a4af803b123688d6f912ff0ecb05a8547584`, blocked) | `dot` |
| `allow_pinned_get` | `boolean` | `UNDETERMINED` | `null` (workflow default: `false`) | `Muse` |
| `slot` | `string` | `CONFIRMED` | `pg_tle|17` | Fixed (`#592`/`#686`) |
| `mode` | `choice` | `CONFIRMED` | `build_compare` | Fixed (`#592`/`#686`) |
| `sdk_preflight` | `string` | `UNDETERMINED` | `null` (fresh one-slot approval/SDK capsule) | `Muse` |

Confirmed verbatim: **2/5** (`slot`, `mode`). Undetermined: **3/5** (`expected_commit` -> `dot`, `allow_pinned_get` / `sdk_preflight` -> `Muse`).

## Cross-Check & Prerequisite Status (Post `host-intake-9` Run `51808551945`)

- **PR `#686` vs PR `#680` static alignment**:
  - `upstream_ref` = `v1.5.3`, `upstream_commit` = `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b` (**match**)
  - `sdk:17` = `postgresql-17.12-4-windows-x64-binaries.zip` (`386261230` bytes, `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`) (**match**)
  - `winflex` = `win_flex_bison-2.5.24.zip` (`1042625` bytes, `39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505`) / `win_flex.exe` (`569344` bytes, `d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46`) (**present in PR `#680` `host-original-lock.json`**)
  - Prior baseline artifact `17823515531` / inner SHA-256 `760f0365155bbfbf664b242af0a6c8fce3268abbb44eb791db56b948670780af` / install roster `18bac7af8212ccbd70529e541e49e0ffa1227253a973be87fbd7417be48dfe7c` (**match**)
  - 4 `pg_tle` NOTICE-83 license files under `build/extensions/pg_tle/licenses/` and `build/scripts/invoke-final-private-diagnostic.ps1` (**present in PR `#680`**)
- **`host-intake-9` Run `51808551945` (`9/9 EXACT_STATIC_LOCAL_BYTES_ONLY`, PR `#687`)**:
  - Satisfies host static intake on `pgextwin/private-prep` for both `sdk:17` and `winflex` (`WINFLEX_LOCAL_INTAKE_PG_TLE`). Private receipt JSONs remain in `private-prep` (never copied to public staging) and are bound via `sdk_preflight` at dispatch time.
- **Blocking gaps preventing immediate dispatch (`NO-GO / HOLD`)**:
  1. **`dot` (`DOT-1`)**: `pgport-live-observe` Run `51808556068` failed (`completed/failure`); `single-slot-final.py:169-173` rejects static rehearsal outputs.
  2. **`dot` (`DOT-2`)**: `scripts/final-private-prep/single-slot-final.py:177` reads `metadata/final-private-prep/effective-recipes.json`, which does **not** exist in PR `#680` (only `metadata/final-private-prep/effective-recipes-delivery-index.json` exists, with `actual_final_runtime_recipe_sha256: null` and `runtime_input_state: "HOLD_ACTUAL_INPUTS_AND_EXECUTION"`).
  3. **`dot` (`DOT-3`)**: Final `candidate/final-296-v1` HEAD (`expected_commit`) and `FINAL_TEN_ADAPTER_PORT` remain unfinalized until `DOT-1`/`DOT-2` are resolved.
  4. **`Muse` (`MUSE-1`, `MUSE-2`)**: Per-Run `allow_pinned_get` boolean and fresh one-slot `sdk_preflight` capsule at dispatch time.

## Files

- `seq1-pg-tle-17-dispatch-input.json` — Complete verbatim `seq 1` direct dispatch inputs, PR `#686`/`#680`/`#687` cross-check, and prerequisite counts.
- `seq1-pg-tle-17-blockers-and-owners.json` — Owner-separated blocker and undetermined-field register (`dot` vs `Muse`).
