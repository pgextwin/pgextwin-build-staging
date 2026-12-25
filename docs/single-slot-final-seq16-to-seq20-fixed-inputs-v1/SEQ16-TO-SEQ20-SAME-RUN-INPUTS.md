# Fixed `seq 16`–`seq 20` Direct Dispatch Inputs — Private Diagnostic Only (PR `#700` Parity Format)

This draft fixes the verbatim primary-source direct inputs for PR `#592` fixed rows `seq 16`–`seq 20` (`pg_partman|15`, `pg_partman|17`, `pg_partman|18`, `pg_partman|19`, `pgfr_record|16`), modeled directly on dot's PR `#700` (`FIRST-FIVE-SAME-RUN-INPUTS.md`, HEAD `1ac1e10149043a1f25eb31367bb2e95b9740e9ca`) and PR `#703` without modifying dot/agy-owned paths.

- **Primary Candidate HEAD**: `09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294` (`pgextwin/private-prep` `candidate/final-296-v1`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Claude judgment inputs (`allow_pinned_get`, `sdk_preflight`) or `private_input_envelope`.

## Fixed Rows & Per-Slot Direct Inputs (`seq 16`–`seq 20`)

| seq | slot | mode | scope | SDK exact pin | source | upstream deps / holds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 16 | `pg_partman\|15` | `build_compare` | `build-final-pg-partman-pg15-20-private-compare-v1` | `15.20-4` / `7a46d344…c911` | `pgpartman/pg_partman` / `e0a6c384` | deps: none; `PARTMAN_SELECTED_ADAPTER_AND_BGWDLL`, `CENTRAL_PROVIDER_BINDING` |
| 17 | `pg_partman\|17` | `build_compare` | `build-final-pg-partman-pg17-12-private-compare-v1` | `17.12-4` / `a8cc32b7…0a08` | `pgpartman/pg_partman` / `e0a6c384` | deps: none; same holds |
| 18 | `pg_partman\|18` | `build_compare` | `build-final-pg-partman-pg18-7-private-compare-v1` | `18.7-4` / `c9bf7cec…7347` | `pgpartman/pg_partman` / `e0a6c384` | deps: none; same holds |
| 19 | `pg_partman\|19` | `build_compare` | `build-final-pg-partman-pg19-0-private-compare-v1` | `19.0-4` / `f46b3a4e…7e80` | `pgpartman/pg_partman` / `e0a6c384` | deps: none; same holds |
| 20 | `pgfr_record\|16` | `build_compare` | `build-final-pgfr-record-pg16-16-private-compare-v1` | `16.16-4` / `0e826c1a…dd96` | `neptunestation-com/pg_flight_recorder` / `95104078` | **deps: `pg_cron\|16`**; `CENTRAL_PROVIDER_BINDING`, `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |

All five are `BUILD_COMPARE` with WinFlex not required and `manifest_sha256` matching `extensions/*/extension.json`.

- **Fixed Workflow Inputs (`3/6`)**:
  - `expected_commit`: `09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294` (re-pin if `dot` advances `candidate/final-296-v1` when extending PR `#700` to `seq 16`–`20`)
  - `slot`: verbatim per row above
  - `mode`: `build_compare`
- **`null` Inputs (`3/6`, Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Claude`)
  - `sdk_preflight`: `null` (Owner: `Claude`, format `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`)
  - `private_input_envelope`: `null` (Owner: `Muse/dot`)

## Blockers by Owner

- **`dot`**:
  1. `DOT-EXTEND-SEQ16-20`: PR `#700` currently limits the same-Run route to `seq 1`–`5`; `seq 16`–`20` require route extension and slot hold readiness.
  2. `DOT-EFFECTIVE-RECIPES`: Private `metadata/final-private-prep/effective-recipes.json` must be recomputed on `candidate/final-296-v1` (absent in PR `#680`/`#691`/`#700`).
- **`Claude`**:
  1. `CLAUDE-1`: `allow_pinned_get` boolean authorization decision per Run.
  2. `CLAUDE-2`: Fresh `sdk_preflight` capsule and independent genuine per-slot approval.
- **`Muse`**:
  1. `MUSE-SEQ-ORDER`: Complete `seq 1`–`15` review in `#592` order, then assemble fresh `private_input_envelope` per slot at dispatch time.
  2. `DEP-1` (`seq 20` `pgfr_record|16` only): Upstream final `pg_cron|16` provider output and selected `sdk:16` edge required before bridge closure (`0/28` live).
