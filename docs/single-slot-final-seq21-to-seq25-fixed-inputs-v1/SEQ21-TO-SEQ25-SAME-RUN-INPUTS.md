# Fixed `seq 21`–`seq 25` Direct Dispatch Inputs — Private Diagnostic Only (PR `#700` Parity Format)

This draft fixes the verbatim primary-source direct inputs for PR `#592` fixed rows `seq 21`–`seq 25` (`pgfr_record|15`, `pgfr_record|17`, `pgfr_record|18`, `roaringbitmap|16`, `roaringbitmap|15`), modeled directly on dot's PR `#700` (`FIRST-FIVE-SAME-RUN-INPUTS.md`, HEAD `1ac1e10149043a1f25eb31367bb2e95b9740e9ca`) and PR `#704` without modifying dot/agy-owned paths.

- **Primary Candidate HEAD**: `09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294` (`pgextwin/private-prep` `candidate/final-296-v1`)
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Muse-turn inputs (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`).

## Fixed Rows & Per-Slot Direct Inputs (`seq 21`–`seq 25`)

| seq | slot | mode | scope | SDK exact pin | source | upstream deps / holds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 21 | `pgfr_record\|15` | `build_compare` | `build-final-pgfr-record-pg15-20-private-compare-v1` | `15.20-4` / `7a46d344…c911` | `neptunestation-com/pg_flight_recorder` / `95104078` | **deps: `pg_cron\|15`**; `CENTRAL_PROVIDER_BINDING`, `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 22 | `pgfr_record\|17` | `build_compare` | `build-final-pgfr-record-pg17-12-private-compare-v1` | `17.12-4` / `a8cc32b7…6a08` | `neptunestation-com/pg_flight_recorder` / `95104078` | **deps: `pg_cron\|17`**; `CENTRAL_PROVIDER_BINDING`, `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 23 | `pgfr_record\|18` | `build_compare` | `build-final-pgfr-record-pg18-7-private-compare-v1` | `18.7-4` / `c9bf7cec…7347` | `neptunestation-com/pg_flight_recorder` / `95104078` | **deps: `pg_cron\|18`**; `CENTRAL_PROVIDER_BINDING`, `CONSUMER_OWN_RUNTIME_BRIDGE`, `SDK_SELECTED_MEMBER_EDGE` |
| 24 | `roaringbitmap\|16` | `build_compare` | `build-final-roaringbitmap-pg16-16-private-compare-v1` | `16.16-4` / `0e826c1a…dd96` | `ChenHuajun/pg_roaringbitmap` / `9183dc7e` | deps: none; `ROARING_ACTUAL_LOADED_DLL_WITNESS`, `NO_RAW_CAPTURE` |
| 25 | `roaringbitmap\|15` | `build_compare` | `build-final-roaringbitmap-pg15-20-private-compare-v1` | `15.20-4` / `7a46d344…c911` | `ChenHuajun/pg_roaringbitmap` / `9183dc7e` | deps: none; `ROARING_ACTUAL_LOADED_DLL_WITNESS`, `NO_RAW_CAPTURE` |

All five are `BUILD_COMPARE` with WinFlex not required. `pgfr_record|15/17/18` (`seq 21`–`23`) match `manifest_sha256` against PR `#680` `extensions/pgfr_record/extension.json` (`00a86bd4…`); `roaringbitmap|16/15` (`seq 24`–`25`) have `manifestSha256MatchesPr680ExtensionJson: false` (`extensions/roaringbitmap/extension.json` is `02fe1ec6…` vs `#592` `virtualSelectedManifestSha256` `ad9fbf65…`).

- **Fixed Workflow Inputs (`3/6`)**:
  - `expected_commit`: `09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294` (re-pin if `dot` advances `candidate/final-296-v1` when extending PR `#700` to `seq 21`–`25`)
  - `slot`: verbatim per row above
  - `mode`: `build_compare`
- **`null` Inputs (`3/6`, Muse Turn — Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Muse`)
  - `sdk_preflight`: `null` (Owner: `Muse`, format `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`)
  - `private_input_envelope`: `null` (Owner: `Muse`)

## Blockers by Owner

- **`dot`**:
  1. `DOT-EXTEND-SEQ21-25`: PR `#700` currently limits the same-Run route to `seq 1`–`5`; `seq 21`–`25` require route extension and slot hold readiness.
  2. `DOT-EFFECTIVE-RECIPES`: Private `metadata/final-private-prep/effective-recipes.json` must be recomputed on `candidate/final-296-v1` (absent in PR `#680`/`#691`/`#700`).
  3. `DOT-MANIFEST-RECONCILE-ROARINGBITMAP` (`seq 24`–`25`): Reconcile `extensions/roaringbitmap/extension.json` (`02fe1ec6c3c5…`) with `#592` `virtualSelectedManifestSha256` (`ad9fbf65f2a7…`).
- **`Muse`**:
  1. `MUSE-1`: `allow_pinned_get` boolean authorization decision per Run.
  2. `MUSE-2`: Fresh `sdk_preflight` capsule and independent genuine per-slot approval.
  3. `MUSE-3`: Assemble fresh `private_input_envelope` per slot from private artifacts `17857825772` / `17858506165` at dispatch time.
  4. `MUSE-SEQ-ORDER`: Complete `seq 1`–`20` review in `#592` fixed order before dispatching `seq 21`–`25` one slot at a time.
  5. `DEP-1` (`seq 21`–`23` `pgfr_record|15/17/18`): Upstream final `pg_cron|15/17/18` provider outputs and selected `sdk:15/17/18` edges required before bridge closure (`0/28` live).
