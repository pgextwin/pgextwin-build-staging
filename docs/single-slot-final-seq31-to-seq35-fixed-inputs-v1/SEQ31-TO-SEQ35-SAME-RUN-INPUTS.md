# Fixed `seq 31`–`seq 35` Direct Dispatch Inputs — Private Diagnostic Only (PR `#700` Parity Format)

This draft fixes the verbatim primary-source direct inputs for PR `#592` fixed rows `seq 31`–`seq 35` (`http|17`, `http|18`, `http|19`, `pg_hint_plan|17`, `pg_hint_plan|18`), modeled directly on dot's PR `#700` and PR `#702`–`#707` without modifying dot/agy-owned paths or PR `#706` (`.gitattributes`).

- **Primary Candidate HEAD**: `0b0352c58e9bf7b3d1f0bb45fa5ff48ca9ae6564` (`pgextwin/private-prep` `candidate/final-296-v1`, post-`#697`; latest confirmed in session)
- **Active Live Context**: `seq 1` (`pg_tle|17`) dispatched and running in Run `51815397631`
- **Overall Verdict**: **`NO-GO / HOLD` (`0/5` ready)**
- **Governance**: No formal binding, no publication, no signing, no merge, no `workflow_dispatch`, no fabrication of Muse-turn inputs (`allow_pinned_get`, `sdk_preflight`, `private_input_envelope`).

## Fixed Rows & Per-Slot Direct Inputs (`seq 31`–`seq 35`)

| seq | slot | mode | scope | SDK exact pin | source | upstream deps / holds |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 31 | `http\|17` | `build_compare` | `build-final-http-pg17-12-private-compare-v1` | `17.12-4` / `a8cc32b7…6a08` | `pramsey/pgsql-http` / `ee52345b` | deps: none; `HTTP_CURL_LOCAL_SOURCE_INTAKE`, `HTTP_NO_TLS_EXTERNAL` |
| 32 | `http\|18` | `build_compare` | `build-final-http-pg18-7-private-compare-v1` | `18.7-4` / `c9bf7cec…7347` | `pramsey/pgsql-http` / `ee52345b` | deps: none; `HTTP_CURL_LOCAL_SOURCE_INTAKE`, `HTTP_NO_TLS_EXTERNAL` |
| 33 | `http\|19` | `build_compare` | `build-final-http-pg19-0-private-compare-v1` | `19.0-4` / `f46b3a4e…7e80` | `pramsey/pgsql-http` / `ee52345b` | deps: none; `HTTP_CURL_LOCAL_SOURCE_INTAKE`, `HTTP_NO_TLS_EXTERNAL` |
| 34 | `pg_hint_plan\|17` | `build_compare` | `build-final-pg-hint-plan-pg17-12-private-compare-v1` | `17.12-4` / `a8cc32b7…6a08` | `ossc-db/pg_hint_plan` / `05d080bf` | deps: none; `HINT_WIN_FLEX_LOCAL_INTAKE_NOT_PG_TLE_ROUTE` |
| 35 | `pg_hint_plan\|18` | `build_compare` | `build-final-pg-hint-plan-pg18-7-private-compare-v1` | `18.7-4` / `c9bf7cec…7347` | `ossc-db/pg_hint_plan` / `9a3f851e` | deps: none; `HINT_WIN_FLEX_LOCAL_INTAKE_NOT_PG_TLE_ROUTE` |

All five are `BUILD_COMPARE` with no upstream provider dependencies (`http|17/18/19` require local `curl` intake; `pg_hint_plan|17/18` require local `win_flex_bison` intake distinct from `pg_tle`, both covered by `host-intake-9` Run `51808551945`). Both `http` (`2956af91…` vs `1aef5f5f…`) and `pg_hint_plan` (`3224caaa…` vs `d4dc10b7…`) have `manifest_sha256` drift between PR `#680` `extension.json` and `#592` `virtualSelectedManifestSha256`.

- **Fixed Workflow Inputs (`3/6`)**:
  - `expected_commit`: `0b0352c58e9bf7b3d1f0bb45fa5ff48ca9ae6564` (re-pin if `dot` advances `candidate/final-296-v1`)
  - `slot`: verbatim per row above
  - `mode`: `build_compare`
- **`null` Inputs (`3/6`, Muse Turn — Never Fabricated)**:
  - `allow_pinned_get`: `null` (Owner: `Muse`)
  - `sdk_preflight`: `null` (Owner: `Muse`, format `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`)
  - `private_input_envelope`: `null` (Owner: `Muse`)

## Blockers by Owner

- **`dot`**:
  1. `DOT-EXTEND-SEQ31-35`: Complete PR `#700` 3-way merge (separate dot lane) and extend same-Run route to `seq 31`–`35` (`http` + local `curl` / `pg_hint_plan` + WinFlex local intake & slot holds).
  2. `DOT-EFFECTIVE-RECIPES`: Private `metadata/final-private-prep/effective-recipes.json` must be recomputed on `candidate/final-296-v1`.
  3. `DOT-MANIFEST-RECONCILE-HTTP` (`seq 31`–`33`): Reconcile `extensions/http/extension.json` (`2956af910581…`) with `#592` `virtualSelectedManifestSha256` (`1aef5f5f754c…`).
  4. `DOT-MANIFEST-RECONCILE-PG-HINT-PLAN` (`seq 34`–`35`): Reconcile `extensions/pg_hint_plan/extension.json` (`3224caaad26e…`) with `#592` `virtualSelectedManifestSha256` (`d4dc10b71400…`).
- **`Muse`**:
  1. `MUSE-1`: `allow_pinned_get` boolean authorization decision per Run.
  2. `MUSE-2`: Fresh `sdk_preflight` capsule and independent genuine per-slot approval.
  3. `MUSE-3`: Assemble fresh `private_input_envelope` per slot from private artifacts `17857825772` / `17858506165` at dispatch time.
  4. `MUSE-SEQ-ORDER`: Complete `seq 1`–`30` review in `#592` fixed order (`seq 1` Run `51815397631` active) before dispatching `seq 31`–`35` one slot at a time.
