# Fixed `seq 11`–`seq 15` Direct Dispatch Inputs — Private Diagnostic Only (PR `#700` Parity Format)

This draft fixes the verbatim primary-source direct inputs for PR `#592` fixed rows `seq 11`–`seq 15` (`pg_cron|16`, `pg_cron|15`, `pg_cron|17`, `pg_cron|18`, `pg_partman|16`), modeled directly on dot's PR `#700` (`FIRST-FIVE-SAME-RUN-INPUTS.md`, HEAD `1ac1e10149043a1f25eb31367bb2e95b9740e9ca`) without modifying dot-owned workflow/script paths or agy `q3c` (PR `#697`).

- **Primary Candidate HEAD**: `09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294` (`pgextwin/private-prep` `candidate/final-296-v1`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Claude judgment inputs (`allow_pinned_get`, `sdk_preflight`) or private receipt bytes.

## Fixed Rows & Per-Slot Direct Inputs (`seq 11`–`seq 15`)

| seq | slot | mode | scope | SDK exact pin | source | WinFlex | holds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 11 | `pg_cron\|16` | `build_compare` | `build-final-pg-cron-pg16-16-private-compare-v1` | `16.16-4` / `0e826c1a…dd96` | `citusdata/pg_cron` / `5cedfa47` | none | `CENTRAL_PROVIDER_BINDING` |
| 12 | `pg_cron\|15` | `build_compare` | `build-final-pg-cron-pg15-20-private-compare-v1` | `15.20-4` / `7a46d344…c911` | `citusdata/pg_cron` / `5cedfa47` | none | `CENTRAL_PROVIDER_BINDING` |
| 13 | `pg_cron\|17` | `build_compare` | `build-final-pg-cron-pg17-12-private-compare-v1` | `17.12-4` / `a8cc32b7…0a08` | `citusdata/pg_cron` / `5cedfa47` | none | `CENTRAL_PROVIDER_BINDING` |
| 14 | `pg_cron\|18` | `build_compare` | `build-final-pg-cron-pg18-7-private-compare-v1` | `18.7-4` / `c9bf7cec…7347` | `citusdata/pg_cron` / `5cedfa47` | none | `CENTRAL_PROVIDER_BINDING` |
| 15 | `pg_partman\|16` | `build_compare` | `build-final-pg-partman-pg16-16-private-compare-v1` | `16.16-4` / `0e826c1a…dd96` | `pgpartman/pg_partman` / `e0a6c384` | none | `PARTMAN_SELECTED_ADAPTER_AND_BGWDLL`, `CENTRAL_PROVIDER_BINDING` |

All five are `BUILD_COMPARE` central-provider slots with 0 upstream provider dependencies.

- **Fixed Workflow Inputs (`3/6`)**:
  - `expected_commit`: `09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294` (re-pin if `dot` advances `candidate/final-296-v1` when extending PR `#700` to `seq 11`–`15`)
  - `slot`: verbatim per row above
  - `mode`: `build_compare`
- **`null` Inputs (`3/6`, Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Claude`)
  - `sdk_preflight`: `null` (Owner: `Claude`, format `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`)
  - `private_input_envelope`: `null` (Owner: `Muse/dot`)

## Blockers by Owner

- **`dot`**:
  1. `DOT-EXTEND-SEQ11-15`: PR `#700` currently limits the same-Run route to `seq 1`–`5`; `seq 11`–`15` require route extension and central-provider / `pg_partman` adapter hold readiness.
  2. `DOT-EFFECTIVE-RECIPES`: Private `metadata/final-private-prep/effective-recipes.json` must be recomputed on `candidate/final-296-v1` (`pg_cron` `delivery-index` `manifest_sha256` `cace83c3...` != `extension.json` `a32d96ed...`; `pg_partman` matches `e4a3f001...`).
- **`Claude`**:
  1. `CLAUDE-1`: `allow_pinned_get` boolean authorization decision per Run.
  2. `CLAUDE-2`: Fresh `sdk_preflight` capsule and independent genuine per-slot approval.
- **`Muse`**:
  1. `MUSE-SEQ-ORDER`: Complete `seq 1`–`10` review in `#592` order, then assemble fresh `private_input_envelope` per slot at dispatch time.
