# Single-Slot Final `seq 2`–`seq 5` Direct Dispatch Input Confirmation Pack

- **Target slots (PR `#592` fixed order)**: `seq 2` (`rum|16`), `seq 3` (`pg_tle|19`), `seq 4` (`rum|19`), `seq 5` (`pg_tle|15`)
- **Overall dispatch GO/NO-GO verdict**: **`NO-GO / HOLD` (`0/4` ready)**
- **Scope**: Read-only cross-check of PR `#686` (`4f08196b103abf462ee70975e3487de8581c1bb6`), PR `#687` (`4c8ea5d32585991c442224ccaa29f82f231dbf3f`), and PR `#680` (`candidate/final-296-v1`, `3662a4af803b123688d6f912ff0ecb05a8547584`). No dot-owned paths (`.github/workflows/`, `extensions/`, `metadata/`, `candidate/final-296-v1`) were modified.

## Per-Slot `workflow_dispatch` Verbatim Summary (`.github/workflows/single-slot-final.yml`)

Target: `pgextwin/private-prep` (private repo), ref `refs/heads/candidate/final-296-v1`, runner `windows-2022`, `run_attempt == 1`.

| Seq | `slot` (confirmed) | `mode` (confirmed) | `expected_commit` (`dot`) | `allow_pinned_get` (`Muse`) | `sdk_preflight` (`Muse`) | Host SDK / Intake (Run `51808551945`) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | `rum|16` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:16` verified (`private-prep`) | **`NO-GO / HOLD`** |
| 3 | `pg_tle|19` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:19` + `winflex` verified (`private-prep`) | **`NO-GO / HOLD`** |
| 4 | `rum|19` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:19` verified (`private-prep`) | **`NO-GO / HOLD`** |
| 5 | `pg_tle|15` | `build_compare` | `null` | `null` (default `false`) | `null` | `sdk:15` + `winflex` verified (`private-prep`) | **`NO-GO / HOLD`** |

For every slot (`seq 2`–`seq 5`): **2/5** `workflow_dispatch` inputs confirmed verbatim (`slot`, `mode`), **3/5** undetermined (`expected_commit` -> `dot`, `allow_pinned_get` / `sdk_preflight` -> `Muse`).

## Cross-Check Highlights (PR `#686` vs PR `#680`)

- **100% static alignment across all 4 slots** on `upstream_ref`, `upstream_commit`, `sdk` filename/bytes/SHA-256, and `priorSupplyArtifact` / `priorInnerSha256` / `priorInstallRosterSha256`.
- **`rum` (`seq 2` `rum|16`, `seq 4` `rum|19`)**:
  - `extensions/rum/extension.json` SHA-256 (`11843e325d09c3e70cdd782309d3f013a0f4d23b73638c49b88f83350d793452`) matches `effective-recipes-delivery-index.json` `manifest_sha256`.
  - Slot holds: `RUM_EXACT_PATCH_STACK` (PG16: primary 21 hunks; PG19: primary 21 hunks + PG19 compatibility stack +35 hunks, C17), `FINAL_TEN_ADAPTER_PORT`.
- **`pg_tle` (`seq 3` `pg_tle|19`, `seq 5` `pg_tle|15`)**:
  - 4 NOTICE-83 license files under `build/extensions/pg_tle/licenses/` present in PR `#680`.
  - `effective-recipes-delivery-index.json` `manifest_sha256` (`95583511...`) differs from PR `#680` `extensions/pg_tle/extension.json` (`a1171805...`), same as `seq 1`.
  - Slot holds: `WINFLEX_LOCAL_INTAKE_PG_TLE` (static host intake verified on `private-prep` by Run `51808551945`, receipt bound at dispatch), `FINAL_TEN_ADAPTER_PORT`.
- **Shared blockers (`DOT-1`, `DOT-2`, `DOT-3`, `MUSE-1`, `MUSE-2`)**:
  - `DOT-1` (`dot`): `pgport-live-observe` Run `51808556068` failed (`completed/failure`).
  - `DOT-2` (`dot`): `scripts/final-private-prep/single-slot-final.py:177` expects `metadata/final-private-prep/effective-recipes.json`, absent in PR `#680` (only `effective-recipes-delivery-index.json` exists, `actual_final_runtime_recipe_sha256: null`).
  - `DOT-3` (`dot`): Final `candidate/final-296-v1` HEAD (`expected_commit`) and slot adapter/patch holds.
  - `MUSE-1` / `MUSE-2` (`Muse`): Per-Run `allow_pinned_get` and fresh one-slot `sdk_preflight` capsule at dispatch time.

## Files

- `seq2-to-seq5-dispatch-inputs.json` — Complete verbatim `seq 2`–`seq 5` direct dispatch inputs, PR `#686`/`#680`/`#687` cross-check, and prerequisite counts.
- `seq2-to-seq5-blockers-and-owners.json` — Owner-separated shared and per-slot blocker register (`dot` vs `Muse`).
