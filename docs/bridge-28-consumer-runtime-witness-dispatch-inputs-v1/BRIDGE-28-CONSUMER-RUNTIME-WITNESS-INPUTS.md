# Dependency Bridge 28 Edges — Consumer Runtime Witness Direct Dispatch Inputs Pack

This draft compiles the direct `workflow_dispatch` inputs for all **28 dependency bridge edges** (`20` central provider + `8` selected SDK) across **12 consumer slots** from PR `#685` and PR `#592`, audited against live `pgextwin/private-prep` `candidate/final-296-v1`.

- **Re-Measured Live `candidate/final-296-v1` HEAD**: `2800cdec26a0412414040d49ba179c9f0c99085b`
- **Target Scope**: `28` edges (`20` `CENTRAL_PROVIDER_DEPENDENCY_EDGE` + `8` `SELECTED_SDK_EDGE`) across `12` consumer slots (all `12` in PR `#592` priority `45`)
- **Overall Verdict**: **`NO-GO / HOLD` (`ready: 0/28` edges, `0/12` consumer slots)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Muse-turn inputs, no edits to dot lanes (`seq1`/`q3c`/`#712`).

## Consumer Slots Mapping (`12` Slots → `28` Edges)

| seq | consumer slot | PR `#592` kind | workflow `mode` | internal mode | edges | upstream provider deps | holds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 20 | `pgfr_record\|16` | `BUILD_COMPARE` | `runtime_witness` | `BOUNDED_RUNTIME_WITNESS` | 2 | `pg_cron\|16` | `CENTRAL_PROVIDER_BINDING`, `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 21 | `pgfr_record\|15` | `BUILD_COMPARE` | `runtime_witness` | `BOUNDED_RUNTIME_WITNESS` | 2 | `pg_cron\|15` | `CENTRAL_PROVIDER_BINDING`, `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 22 | `pgfr_record\|17` | `BUILD_COMPARE` | `runtime_witness` | `BOUNDED_RUNTIME_WITNESS` | 2 | `pg_cron\|17` | `CENTRAL_PROVIDER_BINDING`, `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 23 | `pgfr_record\|18` | `BUILD_COMPARE` | `runtime_witness` | `BOUNDED_RUNTIME_WITNESS` | 2 | `pg_cron\|18` | `CENTRAL_PROVIDER_BINDING`, `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 38 | `pgfr_analyze\|16` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | 3 | `pg_cron\|16`, `pgfr_record\|16` | `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 39 | `pgfr_analyze\|15` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | 3 | `pg_cron\|15`, `pgfr_record\|15` | `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 40 | `pgfr_analyze\|17` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | 3 | `pg_cron\|17`, `pgfr_record\|17` | `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 41 | `pgfr_analyze\|18` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | 3 | `pg_cron\|18`, `pgfr_record\|18` | `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 42 | `timeseries\|16` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | 2 | `pg_cron\|16`, `pg_partman\|16` | `CONSUMER_OWN_RUNTIME_BRIDGE`, `TIMESERIES_POLICY_A` |
| 43 | `timeseries\|15` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | 2 | `pg_cron\|15`, `pg_partman\|15` | `CONSUMER_OWN_RUNTIME_BRIDGE`, `TIMESERIES_POLICY_A` |
| 44 | `timeseries\|17` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | 2 | `pg_cron\|17`, `pg_partman\|17` | `CONSUMER_OWN_RUNTIME_BRIDGE`, `TIMESERIES_POLICY_A` |
| 45 | `timeseries\|18` | `BRIDGE_WITNESS` | `runtime_witness` | `BRIDGE_WITNESS` | 2 | `pg_cron\|18`, `pg_partman\|18` | `CONSUMER_OWN_RUNTIME_BRIDGE`, `TIMESERIES_POLICY_A` |

## Input Breakdown per Consumer Slot / Edge (`3/6` fixed, `3/6` `null`)

- **Fixed (`3/6`)**:
  - `expected_commit`: `2800cdec26a0412414040d49ba179c9f0c99085b` (re-pin if `dot` advances HEAD)
  - `slot`: verbatim consumer slot (all 12 accepted by `single-slot-final.py` priority-45 check)
  - `mode`: `runtime_witness` (accepted by `single-slot-final.yml` choice & `single-slot-final.py:310-314`)
- **`null` (`3/6`, Muse Turn — Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Muse`)
  - `sdk_preflight`: `null` (Owner: `Muse`)
  - `private_input_envelope`: `null` (Owner: `Muse`; also contingent on `DOT-RUNTIME-WITNESS-SAME-RUN`)

## Blockers by Owner

- **`dot`**:
  1. `DOT-RUNTIME-WITNESS-SAME-RUN`: On `2800cdec26a0412414040d49ba179c9f0c99085b`, `single-slot-final.py:84-107` restricts `same_run` to `pg_tle|17` and `q3c` `BUILD_COMPARE` only; `runtime_witness` requires either `same_run` extension or `AUTHORIZED_PRIVATE_LOCAL_ORIGINAL` + `actual_toolchain_receipt_sha256` + `private_transport_receipt_sha256`.
- **`Muse`**:
  1. `MUSE-UPSTREAM-PROVIDERS`: `single-slot-final.py:137-143` requires actual final provider outputs (`pg_cron|15..18`, `pg_partman|15..18`, `pgfr_record|15..18` `build_compare`) with `producer_normal_cleanup: true` (currently `0/28` live).
  2. `MUSE-SEQ-ORDER`: PR `#592` fixed sequential gate (`seq 20`–`23`, `seq 38`–`45`).
  3. `MUSE-1` / `MUSE-2` / `MUSE-3`: `allow_pinned_get`, `sdk_preflight`, `private_input_envelope` (and `provider_inputs` frame/approval assembly).
- **`Gemini`**: None.
- **`Owner`**: None (no formal binding/publication/signing/merge in this step).
