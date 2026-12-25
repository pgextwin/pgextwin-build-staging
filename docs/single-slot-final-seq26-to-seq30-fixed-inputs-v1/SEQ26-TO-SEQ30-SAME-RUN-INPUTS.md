# Fixed `seq 26`–`seq 30` Direct Dispatch Inputs — Private Diagnostic Only (PR `#700` Parity Format)

This draft fixes the verbatim primary-source direct inputs for PR `#592` fixed rows `seq 26`–`seq 30` (`roaringbitmap|17`, `roaringbitmap|18`, `roaringbitmap|19`, `http|16`, `http|15`), modeled directly on dot's PR `#700` and PR `#702`–`#705` without modifying dot/agy-owned paths (dot is handling PR `#700` 3-way merge in a separate lane).

- **Primary Candidate HEAD**: `0b0352c58e9bf7b3d1f0bb45fa5ff48ca9ae6564` (`pgextwin/private-prep` `candidate/final-296-v1`, post-`#697`)
- **Active Live Context**: `seq 1` (`pg_tle|17`) dispatched and running in Run `51815397631`
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Muse-turn inputs (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`).

## Fixed Rows & Per-Slot Direct Inputs (`seq 26`–`seq 30`)

| seq | slot | mode | scope | SDK exact pin | source | upstream deps / holds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 26 | `roaringbitmap\|17` | `build_compare` | `build-final-roaringbitmap-pg17-12-private-compare-v1` | `17.12-4` / `a8cc32b7…6a08` | `ChenHuajun/pg_roaringbitmap` / `9183dc7e` | deps: none; `ROARING_ACTUAL_LOADED_DLL_WITNESS`, `NO_RAW_CAPTURE` |
| 27 | `roaringbitmap\|18` | `build_compare` | `build-final-roaringbitmap-pg18-7-private-compare-v1` | `18.7-4` / `c9bf7cec…7347` | `ChenHuajun/pg_roaringbitmap` / `9183dc7e` | deps: none; `ROARING_ACTUAL_LOADED_DLL_WITNESS`, `NO_RAW_CAPTURE` |
| 28 | `roaringbitmap\|19` | `build_compare` | `build-final-roaringbitmap-pg19-0-private-compare-v1` | `19.0-4` / `f46b3a4e…7e80` | `ChenHuajun/pg_roaringbitmap` / `9183dc7e` | deps: none; `ROARING_ACTUAL_LOADED_DLL_WITNESS`, `NO_RAW_CAPTURE` |
| 29 | `http\|16` | `build_compare` | `build-final-http-pg16-16-private-compare-v1` | `16.16-4` / `0e826c1a…dd96` | `pramsey/pgsql-http` / `ee52345b` | deps: none; `HTTP_CURL_LOCAL_SOURCE_INTAKE`, `HTTP_NO_TLS_EXTERNAL` |
| 30 | `http\|15` | `build_compare` | `build-final-http-pg15-20-private-compare-v1` | `15.20-4` / `7a46d344…c911` | `pramsey/pgsql-http` / `ee52345b` | deps: none; `HTTP_CURL_LOCAL_SOURCE_INTAKE`, `HTTP_NO_TLS_EXTERNAL` |

All five are `BUILD_COMPARE` with no upstream provider dependencies and WinFlex not required (`http|16/15` require local `curl` intake, already covered by `host-intake-9` Run `51808551945`). Both `roaringbitmap` (`02fe1ec6…` vs `ad9fbf65…`) and `http` (`2956af91…` vs `1aef5f5f…`) have `manifest_sha256` drift between PR `#680` `extension.json` and `#592` `virtualSelectedManifestSha256`.

- **Fixed Workflow Inputs (`3/6`)**:
  - `expected_commit`: `0b0352c58e9bf7b3d1f0bb45fa5ff48ca9ae6564` (re-pin if `dot` advances `candidate/final-296-v1` after PR `#700` 3-way merge)
  - `slot`: verbatim per row above
  - `mode`: `build_compare`
- **`null` Inputs (`3/6`, Muse Turn — Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Muse`)
  - `sdk_preflight`: `null` (Owner: `Muse`, format `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`)
  - `private_input_envelope`: `null` (Owner: `Muse`)

## Blockers by Owner

- **`dot`**:
  1. `DOT-EXTEND-SEQ26-30`: Complete PR `#700` 3-way merge (separate dot lane) and extend same-Run route to `seq 26`–`30` (`roaringbitmap` / `http` + local `curl` wiring & slot holds).
  2. `DOT-EFFECTIVE-RECIPES`: Private `metadata/final-private-prep/effective-recipes.json` must be recomputed on `candidate/final-296-v1`.
  3. `DOT-MANIFEST-RECONCILE-ROARINGBITMAP` (`seq 26`–`28`): Reconcile `extensions/roaringbitmap/extension.json` (`02fe1ec6c3c5…`) with `#592` `virtualSelectedManifestSha256` (`ad9fbf65f2a7…`).
  4. `DOT-MANIFEST-RECONCILE-HTTP` (`seq 29`–`30`): Reconcile `extensions/http/extension.json` (`2956af910581…`) with `#592` `virtualSelectedManifestSha256` (`1aef5f5f754c…`).
- **`Muse`**:
  1. `MUSE-1`: `allow_pinned_get` boolean authorization decision per Run.
  2. `MUSE-2`: Fresh `sdk_preflight` capsule and independent genuine per-slot approval.
  3. `MUSE-3`: Assemble fresh `private_input_envelope` per slot from private artifacts `17857825772` / `17858506165` at dispatch time.
  4. `MUSE-SEQ-ORDER`: Complete `seq 1`–`25` review in `#592` fixed order (`seq 1` Run `51815397631` active) before dispatching `seq 26`–`30` one slot at a time.
