# Phase-3 `single-slot-final` Direct Manual Dispatch Input Confirmation Pack (`seq 31`–`seq 35`)

- **Target Range**: PR `#592` fixed order `seq 31`–`seq 35` (`http|17`, `http|18`, `http|19`, `pg_hint_plan|17`, `pg_hint_plan|18`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready for manual dispatch)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no private receipt copying, no edits to dot/agy-owned paths.

## Live Run & Ref State Reflected

- **`DOT-1` Resolved**: `pgport-live-observe` re-run Run `51810712634` completed with `success` (Muse-confirmed).
- **`host-intake-9` Run `51808551945`**: `9/9 EXACT_STATIC_LOCAL_BYTES_ONLY` (`success`) covers `sdk:17, sdk:18, sdk:19, curl` on `pgextwin/private-prep` (private receipt JSONs remain on `private-prep`).
- **`candidate/final-296-v1` Observed Short HEAD**: `09ccfe92` (dot PR `#691` `91cc54419c0140fe4a3697f381a859a65dbd9997` applied).

## Per-Slot Summary (`seq 31`–`seq 35`)

| seq | slot | Version / PG | Confirmed / Null Inputs | Slot-Specific Static Notes & Holds | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 31 | `http|17` | `v1.7.2` / PG `17.12` | `2/5` confirmed / `3/5` `null` | `sdk:17` + `curl`, NOTICE-83 2 files (`CURL-8.24.0-ISC-INET-NTOP`, `PTON`), `delivery-index` `manifest_sha256` `d1415507...` != `extension.json` `2956af91...`, holds: `HTTP_CURL_LOCAL_SOURCE_INTAKE`, `HTTP_NO_TLS_EXTERNAL` | `NO-GO / HOLD` |
| 32 | `http|18` | `v1.7.2` / PG `18.7` | `2/5` confirmed / `3/5` `null` | `sdk:18` + `curl`, same `http` profile & holds | `NO-GO / HOLD` |
| 33 | `http|19` | `v1.7.2` / PG `19.0` | `2/5` confirmed / `3/5` `null` | `sdk:19` + `curl`, same `http` profile & holds | `NO-GO / HOLD` |
| 34 | `pg_hint_plan|17` | `REL17_1_7_2` / PG `17.12` | `2/5` confirmed / `3/5` `null` | `sdk:17` + WinFlex 2.5.24, NOTICE-83 1 file (`FLEX-COPYING`), `delivery-index` `manifest_sha256` `befec09f...` != `extension.json` `3224caaa...`, hold: `HINT_WIN_FLEX_LOCAL_INTAKE_NOT_PG_TLE_ROUTE` | `NO-GO / HOLD` |
| 35 | `pg_hint_plan|18` | `REL18_1_8_1` / PG `18.7` | `2/5` confirmed / `3/5` `null` | `sdk:18` + WinFlex 2.5.24, same `pg_hint_plan` profile & hold | `NO-GO / HOLD` |

## Remaining Blockers (Shared Across `seq 31`–`seq 35`)

- **`DOT-2` (`dot`)**: `scripts/final-private-prep/single-slot-final.py:196` (PR `#691`) reads `metadata/final-private-prep/effective-recipes.json`, absent in PR `#680`/`#691` (only `effective-recipes-delivery-index.json` exists, `actual_final_runtime_recipe_sha256: null`).
- **`DOT-3` (`dot`)**: Full 40-char lowercase `expected_commit` SHA on `private-prep` `candidate/final-296-v1` (current observed short HEAD `09ccfe92`) + slot `additional_holds`.
- **`MUSE-1` (`Muse`)**: Per-Run `allow_pinned_get` boolean (workflow default `false`).
- **`MUSE-2` (`Muse`)**: Fresh one-slot `sdk_preflight` capsule binding `private-prep` receipts at dispatch time.
