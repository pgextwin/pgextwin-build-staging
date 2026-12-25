# Fixed `seq 36`–`seq 40` Direct Dispatch Inputs — Private Diagnostic Only (PR `#700` Parity Format)

This draft fixes the verbatim primary-source direct inputs for PR `#592` fixed rows `seq 36`–`seq 40` (`pg_hint_plan|19`, `pg_bigm|15`, `pgfr_analyze|16`, `pgfr_analyze|15`, `pgfr_analyze|17`), modeled directly on dot's PR `#700` and PR `#702`–`#709` without modifying dot/agy-owned paths.

- **Primary Candidate HEAD**: `0b0352c58e9bf7b3d1f0bb45fa5ff48ca9ae6564` (`pgextwin/private-prep` `candidate/final-296-v1`, post-`#697`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Muse-turn inputs (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`).

## Fixed Rows & Per-Slot Direct Inputs (`seq 36`–`seq 40`)

| seq | slot | mode | scope | SDK exact pin | source | upstream deps / holds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 36 | `pg_hint_plan\|19` | `build_compare` | `build-final-pg-hint-plan-pg19-0-private-compare-v1` | `19.0-4` / `f46b3a4e…7e80` | `ossc-db/pg_hint_plan` / `4d3e9164` | deps: none; `HINT_WIN_FLEX_LOCAL_INTAKE_NOT_PG_TLE_ROUTE` |
| 37 | `pg_bigm\|15` | `build_compare` | `build-final-pg-bigm-pg15-20-private-compare-v1` | `15.20-4` / `7a46d344…c911` | `pgbigm/pg_bigm` / `a372ba66` | deps: none; `BIGM_PG_INIT_DEF` |
| 38 | `pgfr_analyze\|16` | `runtime_witness` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | `16.16-4` / `0e826c1a…dd96` | `neptunestation-com/pg_flight_recorder` / `95104078` | **deps: `pg_cron\|16`, `pgfr_record\|16`**; `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 39 | `pgfr_analyze\|15` | `runtime_witness` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` | `15.20-4` / `7a46d344…c911` | `neptunestation-com/pg_flight_recorder` / `95104078` | **deps: `pg_cron\|15`, `pgfr_record\|15`**; `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 40 | `pgfr_analyze\|17` | `runtime_witness` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` | `17.12-4` / `a8cc32b7…6a08` | `neptunestation-com/pg_flight_recorder` / `95104078` | **deps: `pg_cron\|17`, `pgfr_record\|17`**; `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |

`seq 36`–`37` are `BUILD_COMPARE` (`mode=build_compare`; `pg_hint_plan|19` requires WinFlex local intake and has `manifest_sha256` drift `3224caaa…` vs `d4dc10b7…`; `pg_bigm|15` matches `extension.json`). `seq 38`–`40` (`pgfr_analyze|16/15/17`) are `BRIDGE_WITNESS` (**`mode=runtime_witness`**), match `extension.json`, and depend on upstream `pg_cron` + `pgfr_record` providers and selected SDK member edges.

- **Fixed Workflow Inputs (`3/6`)**:
  - `expected_commit`: `0b0352c58e9bf7b3d1f0bb45fa5ff48ca9ae6564` (re-pin if `dot` advances `candidate/final-296-v1`)
  - `slot`: verbatim per row above
  - `mode`: `build_compare` (`seq 36`–`37`) / `runtime_witness` (`seq 38`–`40`)
- **`null` Inputs (`3/6`, Muse Turn — Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Muse`)
  - `sdk_preflight`: `null` (Owner: `Muse`, format `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`)
  - `private_input_envelope`: `null` (Owner: `Muse`)

## Blockers by Owner

- **`dot`**:
  1. `DOT-EXTEND-SEQ36-40`: Extend PR `#700` same-Run route to `seq 36`–`40` (`pg_hint_plan` + WinFlex / `pg_bigm` / `pgfr_analyze` `runtime_witness` bridge & slot holds).
  2. `DOT-EFFECTIVE-RECIPES`: Private `metadata/final-private-prep/effective-recipes.json` must be recomputed on `candidate/final-296-v1`.
  3. `DOT-MANIFEST-RECONCILE-PG-HINT-PLAN` (`seq 36` only): Reconcile `extensions/pg_hint_plan/extension.json` (`3224caaad26e…`) with `#592` `virtualSelectedManifestSha256` (`d4dc10b71400…`).
- **`Muse`**:
  1. `MUSE-1`: `allow_pinned_get` boolean authorization decision per Run.
  2. `MUSE-2`: Fresh `sdk_preflight` capsule and independent genuine per-slot approval.
  3. `MUSE-3`: Assemble fresh `private_input_envelope` per slot from private artifacts `17857825772` / `17858506165` at dispatch time.
  4. `MUSE-SEQ-ORDER`: Complete `seq 1`–`35` review in `#592` fixed order before dispatching `seq 36`–`40` one slot at a time.
  5. `DEP-1` (`seq 38`–`40` `pgfr_analyze|16/15/17`): Upstream final `pg_cron|16/15/17` & `pgfr_record|16/15/17` provider outputs and selected `sdk:16/15/17` edges required before `runtime_witness` bridge closure (`0/28` live).
