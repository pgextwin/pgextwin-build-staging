# Phase-3 `single-slot-final` Direct Manual Dispatch Input Confirmation Pack (`seq 36`–`seq 40`)

- **Target Range**: PR `#592` fixed order `seq 36`–`seq 40` (`pg_hint_plan|19`, `pg_bigm|15`, `pgfr_analyze|16`, `pgfr_analyze|15`, `pgfr_analyze|17`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready for manual dispatch)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no private receipt copying, no edits to dot/agy-owned paths.

## Live Run & Ref State Reflected

- **`DOT-1` Resolved**: `pgport-live-observe` re-run Run `51810712634` completed with `success` (Muse-confirmed).
- **`host-intake-9` Run `51808551945`**: `9/9 EXACT_STATIC_LOCAL_BYTES_ONLY` (`success`) covers `sdk:15`, `sdk:16`, `sdk:17`, `sdk:19` on `pgextwin/private-prep` (private receipt JSONs remain on `private-prep`).
- **`candidate/final-296-v1` Observed Short HEAD**: `09ccfe92` (dot PR `#691` `91cc54419c0140fe4a3697f381a859a65dbd9997` applied).

## Per-Slot Summary (`seq 36`–`seq 40`)

| seq | slot | Mode / Version / PG | Confirmed / Null Inputs | Slot-Specific Static Notes, Upstream Deps & Holds | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 36 | `pg_hint_plan|19` | `build_compare` / `REL19_1_9_0` / PG `19.0` | `2/5` confirmed / `3/5` `null` | `sdk:19`, NOTICE-83 1 file (`FLEX-COPYING`), `manifest_sha256` `befec09f...` != `extension.json` `3224caaa...`, hold: `HINT_WIN_FLEX_LOCAL_INTAKE_NOT_PG_TLE_ROUTE` | `NO-GO / HOLD` |
| 37 | `pg_bigm|15` | `build_compare` / `v1.2-20261118` / PG `15.20` | `2/5` confirmed / `3/5` `null` | `sdk:15`, `notice83Overlap: false`, `manifest_sha256` **MATCH** (`102488ca...`), `pg_bigm.def` present in PR `#680`, hold: `BIGM_PG_INIT_DEF` | `NO-GO / HOLD` |
| 38 | `pgfr_analyze|16` | `runtime_witness` / `v2.32.1` / PG `16.16` | `2/5` confirmed / `3/5` `null` | `sdk:16`, `BRIDGE_WITNESS`, **upstream deps**: `pg_cron|16`, `pgfr_record|16` (PR `#685` 3 edges), `manifest_sha256` **MATCH** (`1a347ff4...`), holds: `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` | `NO-GO / HOLD` |
| 39 | `pgfr_analyze|15` | `runtime_witness` / `v2.32.1` / PG `15.20` | `2/5` confirmed / `3/5` `null` | `sdk:15`, `BRIDGE_WITNESS`, **upstream deps**: `pg_cron|15`, `pgfr_record|15` (PR `#685` 3 edges), `manifest_sha256` **MATCH** (`1a347ff4...`), holds: `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` | `NO-GO / HOLD` |
| 40 | `pgfr_analyze|17` | `runtime_witness` / `v2.32.1` / PG `17.12` | `2/5` confirmed / `3/5` `null` | `sdk:17`, `BRIDGE_WITNESS`, **upstream deps**: `pg_cron|17`, `pgfr_record|17` (PR `#685` 3 edges), `manifest_sha256` **MATCH** (`1a347ff4...`), holds: `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` | `NO-GO / HOLD` |

## Remaining Blockers

- **`DOT-2` (`dot`, all 5 slots)**: `scripts/final-private-prep/single-slot-final.py:196` (PR `#691`) reads `metadata/final-private-prep/effective-recipes.json`, absent in PR `#680`/`#691` (only `effective-recipes-delivery-index.json` exists, `actual_final_runtime_recipe_sha256: null`).
- **`DOT-3` (`dot`, all 5 slots)**: Full 40-char lowercase `expected_commit` SHA on `private-prep` `candidate/final-296-v1` (current observed short HEAD `09ccfe92`) + slot `additional_holds`.
- **`DEP-1` (`Muse` / upstream execution order, `seq 38`–`seq 40`)**: Upstream final same-PG provider outputs (`pg_cron` + `pgfr_record`) and selected SDK member edges not yet materialized (`0/28` bridge edges closed).
- **`MUSE-1` (`Muse`, all 5 slots)**: Per-Run `allow_pinned_get` boolean (workflow default `false`).
- **`MUSE-2` (`Muse`, all 5 slots)**: Fresh one-slot `sdk_preflight` capsule binding `private-prep` receipts at dispatch time.
