# Consumer Runtime Witness & NOTICE Closure Input Preparation (Public Records Only)

## Scope
- Materializes verified public license, copyright/attribution, NOTICE requirement, and source provenance records for the union of:
  - **5 consumer runtime witness / bridge-closure extensions** (`pg_cron`, `pg_partman`, `pgfr_record`, `pgfr_analyze`, `timeseries`; 20 central provider edges)
  - **17 NOTICE-83 closure extensions** (83 slots, 33 delta notice source files; overlaps with bridge on `pg_cron`)
  - Total: **21 unique extension components** + **4 host-only selected SDKs** (`sdk:15`–`sdk:18`, 8 selected SDK edges) = **25 components**.
- Zero fabrication, zero placeholders, zero private-to-public copy, zero overlap with dot-owned paths (`extensions/`, `.github/workflows/`, `metadata/`, `candidate/final-296-v1`).

## Files
- `notice-closure-input-21.json`: Machine-readable NOTICE closure input manifest (21 extension components + 4 host-only SDKs; 33/33 PR #601 delta source SHA-256s verified + 32/32 `origin/main` base license file SHA-256s recorded).
- `NOTICE-DRAFT-VERBATIM.md`: Verbatim copyright/attribution draft restricted strictly to text present in existing public records (no placeholders).
- `missing-records-list.json`: Separated list of static public metadata gaps and runtime/final closure blockers.

## Count Summary
- Extension components total: **21** (`bridge`: 5, `notice-83`: 17, overlap: `pg_cron`) + Host-only SDKs: **4** (`sdk:15`–`sdk:18`)
- Extensions with verbatim copyright/attribution transcribed from public records: **21/21**
- Extensions with strict SPDX identifier in `pgextwin/catalog`: **18/21** (missing strict SPDX in 3: `pg_cron`, `pg_hint_plan`, `set_user`)
- Extensions statically complete on `origin/main` (strict SPDX + verbatim attribution + 0 unmerged NOTICE-83 delta files): **4/21** (`pg_partman`, `pgfr_record`, `pgfr_analyze`, `timeseries`)
- Extensions with static gaps on `origin/main`: **17/21** (all 17 NOTICE-83 extensions have 33 delta notice files pinned at `b7c02ec6a4229ca8c81264139fce437b9f0377df` / upstream refs, not yet merged to `origin/main`; 3 also lack strict SPDX in catalog)
- Host-only SDKs with static/intake gaps: **4/4** (`sdk:15`–`sdk:18`)
- Final production ZIP / runtime witness closure ready: **0/21** (`0/83` NOTICE-83 slots, `0/28` bridge edges; awaiting Muse manual dispatch, final built ZIP + `.sha256` + `.spdx.json` sidecars, and owner K4 sign-off)

## Verification (Existing Checks Only)
- Existing PR #617 `scripts/verify-notice-final-closure.py --self-test`: **PASS** (4/4 cases)
- SHA-256 byte-exact check against PR #601 `input-lock.json`: **33/33** delta source files matched
- JSON schema/parse validation on `notice-closure-input-21.json` and `missing-records-list.json`: **PASS**
