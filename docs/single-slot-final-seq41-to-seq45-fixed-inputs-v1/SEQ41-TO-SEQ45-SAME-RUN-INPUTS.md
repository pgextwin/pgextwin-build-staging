# Fixed `seq 41`–`seq 45` Direct Dispatch Inputs — Private Diagnostic Only (PR `#700` Parity Format)

This draft fixes the verbatim primary-source direct inputs for the final 5 rows of PR `#592` (`seq 41`–`seq 45`: `pgfr_analyze|18`, `timeseries|16`, `timeseries|15`, `timeseries|17`, `timeseries|18`), modeled directly on dot's PR `#700` and PR `#702`–`#710` without modifying dot/agy-owned paths.

- **Primary Candidate HEAD**: `0b0352c58e9bf7b3d1f0bb45fa5ff48ca9ae6564` (`pgextwin/private-prep` `candidate/final-296-v1`, post-`#697`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Muse-turn inputs (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`).

## Fixed Rows & Per-Slot Direct Inputs (`seq 41`–`seq 45`)

| seq | slot | mode | scope | SDK exact pin | source | upstream deps / holds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 41 | `pgfr_analyze\|18` | `runtime_witness` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` | `18.7-4` / `c9bf7cec…7347` | `neptunestation-com/pg_flight_recorder` / `95104078` | **deps: `pg_cron\|18`, `pgfr_record\|18`**; `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 42 | `timeseries\|16` | `runtime_witness` | `witness-final-timeseries-pg16-16-dependency-bridge-v1` | `16.16-4` / `0e826c1a…dd96` | `ChuckHend/pg_timeseries` / `b2ea4cf7` | **deps: `pg_cron\|16`, `pg_partman\|16`**; `CONSUMER_OWN_RUNTIME_BRIDGE`, `TIMESERIES_POLICY_A` |
| 43 | `timeseries\|15` | `runtime_witness` | `witness-final-timeseries-pg15-20-dependency-bridge-v1` | `15.20-4` / `7a46d344…c911` | `ChuckHend/pg_timeseries` / `b2ea4cf7` | **deps: `pg_cron\|15`, `pg_partman\|15`**; `CONSUMER_OWN_RUNTIME_BRIDGE`, `TIMESERIES_POLICY_A` |
| 44 | `timeseries\|17` | `runtime_witness` | `witness-final-timeseries-pg17-12-dependency-bridge-v1` | `17.12-4` / `a8cc32b7…6a08` | `ChuckHend/pg_timeseries` / `b2ea4cf7` | **deps: `pg_cron\|17`, `pg_partman\|17`**; `CONSUMER_OWN_RUNTIME_BRIDGE`, `TIMESERIES_POLICY_A` |
| 45 | `timeseries\|18` | `runtime_witness` | `witness-final-timeseries-pg18-7-dependency-bridge-v1` | `18.7-4` / `c9bf7cec…7347` | `ChuckHend/pg_timeseries` / `b2ea4cf7` | **deps: `pg_cron\|18`, `pg_partman\|18`**; `CONSUMER_OWN_RUNTIME_BRIDGE`, `TIMESERIES_POLICY_A` |

All five are `BRIDGE_WITNESS` (**`mode=runtime_witness`**), WinFlex not required, and match `manifest_sha256` against PR `#680` `extensions/*/extension.json` (`pgfr_analyze`: `1a347ff4…`, `timeseries`: `0f9af310…`). All five depend on upstream final provider outputs (`DEP-1`).

- **Fixed Workflow Inputs (`3/6`)**:
  - `expected_commit`: `0b0352c58e9bf7b3d1f0bb45fa5ff48ca9ae6564` (re-pin if `dot` advances `candidate/final-296-v1`)
  - `slot`: verbatim per row above
  - `mode`: `runtime_witness`
- **`null` Inputs (`3/6`, Muse Turn — Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Muse`)
  - `sdk_preflight`: `null` (Owner: `Muse`, format `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`)
  - `private_input_envelope`: `null` (Owner: `Muse`)

## Blockers by Owner

- **`dot`**:
  1. `DOT-EXTEND-SEQ41-45`: Extend PR `#700` same-Run route to `seq 41`–`45` (`runtime_witness` bridge routes & slot holds).
  2. `DOT-EFFECTIVE-RECIPES`: Private `metadata/final-private-prep/effective-recipes.json` must be recomputed on `candidate/final-296-v1`.
- **`Muse`**:
  1. `MUSE-1`: `allow_pinned_get` boolean authorization decision per Run.
  2. `MUSE-2`: Fresh `sdk_preflight` capsule and independent genuine per-slot approval.
  3. `MUSE-3`: Assemble fresh `private_input_envelope` per slot from private artifacts `17857825772` / `17858506165` at dispatch time.
  4. `MUSE-SEQ-ORDER`: Complete `seq 1`–`40` review in `#592` fixed order before dispatching `seq 41`–`45` one slot at a time.
  5. `DEP-1`: Upstream final provider outputs (`pg_cron|18` & `pgfr_record|18` + selected `sdk:18` edge for `seq 41`; `pg_cron|15..18` & `pg_partman|15..18` for `seq 42`–`45`) required before `runtime_witness` bridge closure (`0/28` live).
