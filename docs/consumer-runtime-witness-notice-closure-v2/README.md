# Consumer Runtime Witness & NOTICE Closure Input v2 (Static Gap Fill from Public Records)

## Scope
Follow-up to PR #682 targeting the **17/21 extensions** and **4/4 host-only SDKs (`sdk:15`–`sdk:18`)** listed in `#682/missing-records-list.json`, filling every field verifiable verbatim from existing public records (`pgextwin/pgextwin-build-staging@origin/main`, PR #595/#601/#603, `b7c02ec6a4229ca8c81264139fce437b9f0377df`, `pgextwin/catalog@69cebbe314d2f0ae44406d215c6184c30ded020b`, and public upstream GitHub/LICENSE records) and keeping unfillable fields separated with explicit reasons.

## Filled vs. Remaining Summary
- **Non-SPDX catalog labels (`3` in #682 → `2` filled verbatim, `1` remaining)**:
  - Filled verbatim: `pg_cron` (`PostgreSQL` via `citusdata/pg_cron` GitHub API + `origin/main` `LICENSE`), `set_user` (`PostgreSQL` via `origin/main` `LICENSE` line 1 + full text) → verified public SPDX coverage `18/21 → 20/21`.
  - Remaining (`1`): `pg_hint_plan` (compound BSD-3-Clause + PostgreSQL + Flex notices; upstream GitHub API returns `NOASSERTION`).
- **NOTICE-83 static provenance (`17/17` filled verbatim; `17/17` still unmerged on `origin/main:extensions/`)**:
  - Filled verbatim: all 17 extensions' `upstream` pins, upstream GitHub API `license.spdx_id`, `b7c02ec6...` delta `extension.json` SHA-256s (`17/17`), and PR #601 delta source SHA-256s (`33/33`).
  - Remaining (`17/17` unmerged + `21/21` `extension.json` lacks `spdx` field): `extensions/` is dot-owned (`candidate/final-296-v1` / PR #680) and merge to `main` is prohibited.
- **Host-only SDKs (`sdk:15`–`sdk:18`, `4/4` filled verbatim for archive + PG core license; `4/4` remaining for EDB-bundled third-party notices & host intake)**:
  - Filled verbatim: PR #595 exact archive filename/version/bytes/SHA-256/origin/`postgres.exe`/`importLibrary` + PostgreSQL Core SPDX (`PostgreSQL`) + verbatim `POSTGRESQL-COPYRIGHT`.
  - Remaining (`4/4`): EDB-bundled third-party library notices (require actual EDB archive on trusted host; `0/9` admitted) and actual selected SDK bridge witness (`0/8` edges).

## Verification (Existing Checks Only)
- Existing PR #617 `scripts/verify-notice-final-closure.py --self-test`: **PASS (4/4 cases)**
- SHA-256 byte-exact checks: **33/33** PR #601 delta sources, **17/17** delta manifests, **32/32** `origin/main` base license files
- `python3 -m json.tool` syntax check on generated JSONs: **PASS**
