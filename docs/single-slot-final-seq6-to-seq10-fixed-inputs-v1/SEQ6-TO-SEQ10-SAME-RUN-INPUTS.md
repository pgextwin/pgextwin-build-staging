# Fixed `seq 6`–`seq 10` Direct Dispatch Inputs — Private Diagnostic Only (PR `#700` Parity Format)

This draft fixes the verbatim primary-source direct inputs for PR `#592` fixed rows `seq 6`–`seq 10` (`pg_tle|16`, `pg_tle|18`, `rum|15`, `rum|17`, `rum|18`), modeled directly on dot's PR `#700` (`FIRST-FIVE-SAME-RUN-INPUTS.md`, HEAD `1ac1e10149043a1f25eb31367bb2e95b9740e9ca`) without modifying dot-owned `seq 1`–`5` / workflow / script paths or agy `q3c` (PR `#697`).

- **Primary Candidate HEAD**: `09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294` (`pgextwin/private-prep` `candidate/final-296-v1`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Claude judgment inputs (`allow_pinned_get`, `sdk_preflight`) or private receipt bytes.

## Fixed Rows & Per-Slot Direct Inputs (`seq 6`–`seq 10`)

| seq | slot | mode | scope | SDK exact pin | source | WinFlex | envelope files |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 6 | `pg_tle\|16` | `build_compare` | `build-final-pg-tle-pg16-16-private-compare-v1` | `16.16-4` / `0e826c1a…dd96` | `aws/pg_tle` / `6340fd2e` | pinned `2.5.24` | 7 (with WinFlex) |
| 7 | `pg_tle\|18` | `build_compare` | `build-final-pg-tle-pg18-7-private-compare-v1` | `18.7-4` / `c9bf7cec…7347` | `aws/pg_tle` / `6340fd2e` | pinned `2.5.24` | 7 (with WinFlex) |
| 8 | `rum\|15` | `build_compare` | `build-final-rum-pg15-20-private-compare-v1` | `15.20-4` / `7a46d344…c911` | `postgrespro/rum` / `d6664011` | none | 6 (no WinFlex) |
| 9 | `rum\|17` | `build_compare` | `build-final-rum-pg17-12-private-compare-v1` | `17.12-4` / `a8cc32b7…0a08` | `postgrespro/rum` / `d6664011` | none | 6 (no WinFlex) |
| 10 | `rum\|18` | `build_compare` | `build-final-rum-pg18-7-private-compare-v1` | `18.7-4` / `c9bf7cec…7347` | `postgrespro/rum` / `d6664011` | none | 6 (no WinFlex) |

All five are `BUILD_COMPARE` with 0 upstream provider dependencies.

- **Fixed Workflow Inputs (`3/6`)**:
  - `expected_commit`: `09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294` (re-pin if `dot` advances `candidate/final-296-v1` when extending PR `#700` to `seq 6`–`10`)
  - `slot`: verbatim per row above
  - `mode`: `build_compare`
- **`null` Inputs (`3/6`, Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Claude`)
  - `sdk_preflight`: `null` (Owner: `Claude`, format `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`)
  - `private_input_envelope`: `null` (Owner: `Muse/dot`)

## Source & SDK Exact Pins (Verbatim from PR `#700` / `#692` / `#592`)

- `aws/pg_tle`: `https://github.com/aws/pg_tle.git` @ `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b` (prior ref `17,592B`, SHA-256 `52a19726031f818f6743a230379e05dd5cd3bc7383aee2b7f2cfd7a395272fd7`, 104 source members, 6 notice inputs; WinFlex `2.5.24` archive SHA-256 `39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505`).
- `postgrespro/rum`: `https://github.com/postgrespro/rum.git` @ `d66640112d88572d21dc93ff873cafe3b11c9521` (prior ref `16,389B`, SHA-256 `c2f8dd514a4097568a9b313bc69a57a8ace1892a347e871b8e4ab9de2b1299b2`, 143 source members, 1 license input; **no WinFlex**).
- Prior host-intake artifact `17857825772` (`host-intake-9` Run `51808551945`, 9/9) and positive PGPORT artifact `17858506165` (Run `51810712634`, success).

## Blockers by Owner

- **`dot`**:
  1. `DOT-EXTEND-SEQ6-10`: PR `#700` currently limits the same-Run route (`prepare-seq1-dispatch.py` / `single-slot-final.py` / `private_input_envelope`) to `seq 1`–`5`; extension to `seq 6`–`10` is required after `seq 1`–`5` outcome review.
  2. `DOT-EFFECTIVE-RECIPES`: Private `metadata/final-private-prep/effective-recipes.json` must be recomputed on `candidate/final-296-v1` (absent in PR `#680`/`#691`/`#700`; `pg_tle` `delivery-index` `manifest_sha256` `95583511...` != `extension.json` `a1171805...`).
- **`Claude`**:
  1. `CLAUDE-1`: `allow_pinned_get` boolean authorization decision per Run.
  2. `CLAUDE-2`: Fresh `sdk_preflight` capsule and independent genuine per-slot approval.
- **`Muse`**:
  1. `MUSE-SEQ-ORDER`: Complete `seq 1`–`5` review in `#592` order, then assemble fresh `private_input_envelope` per slot at dispatch time.
