# Post-Launch External Verification Result Report (Template — EN)

> **Template Notice**: All verification result fields below are intentionally blank. Fill in observed values only after executing the unauthenticated verification steps (see PR `#1677` guides and `#1629` criteria). Do not pre-fill or fabricate results.

## 1. Execution Summary

| Field | Recorded Value (Fill After Execution) |
| --- | --- |
| Overall Result | `[ ] PASS  /  [ ] FAIL  /  [ ] HALTED` |
| Verification Window (UTC) | `{{VERIFIED_START_UTC}}` – `{{VERIFIED_END_UTC}}` |
| Verifier | `{{VERIFIER}}` |
| Release Tag / CLI Tag | `{{RELEASE_TAG}}` / `{{CLI_RELEASE_TAG}}` |
| Public Catalog Website URL | `{{PUBLIC_SITE_URL}}` |
| Windows E2E Host OS Build | `{{WINDOWS_E2E_HOST_OS_BUILD}}` |
| PostgreSQL Major Tested (15–19) | `{{WINDOWS_E2E_PG_VERSION_TESTED}}` |

## 2. Stage 1 — Anonymous Website & Repository README Verification (`S1-1`–`S1-5`)

| ID | Verification Item | Target URL | Result (`PASS`/`FAIL`) | Verified At (UTC) | Evidence Link (Sanitized) |
| --- | --- | --- | --- | --- | --- |
| `S1-1` | EN/JA Catalog Website anonymous HTTP `200` & clean render | `{{PUBLIC_SITE_URL}}` | | | |
| `S1-2` | Documentation Hub & bilingual links (`0` HTTP `404`) | `{{PUBLIC_SITE_URL}}` | | | |
| `S1-3` | Non-included list displays `29/29` items in EN & JA | `{{PUBLIC_SITE_URL}}` | | | |
| `S1-4` | `pgextwin/build` & `pgextwin/catalog` README / SECURITY / SUPPORT (`0` stale repo refs) | `https://github.com/pgextwin/catalog` | | | |
| `S1-5` | Leak scan: `0` unintended `{{...}}` tokens, `0` personal email/`mailto:` | `{{PUBLIC_SITE_URL}}` | | | |

## 3. Stage 2 — Anonymous Release Asset & Signed Feed Verification (`S2-1`–`S2-5`)

| ID | Verification Item | Target URL | Result (`PASS`/`FAIL`) | Verified At (UTC) | Evidence Link (Sanitized) |
| --- | --- | --- | --- | --- | --- |
| `S2-1` | Anonymous HTTP `200` download of `pgextwin.exe` | `{{CLI_EXE_URL}}` | | | |
| `S2-2` | `Get-FileHash` SHA-256 exact match against `{{CLI_SHA256}}` | `{{CLI_EXE_URL}}` | | | |
| `S2-3` | Anonymous HTTP `200` fetch of `pgextwin.catalog.feed/v1` & envelope check | `{{SIGNED_FEED_URL}}` | | | |
| `S2-4` | Positive `pgextwin verify` PASS (exit code `0`) | `{{SIGNED_FEED_URL}}` | | | |
| `S2-5` | Negative 1-byte tamper `pgextwin verify` FAIL (exit code `5`) | `{{SIGNED_FEED_URL}}` | | | |

## 4. Stage 3 — Clean Windows x64 Fresh Install E2E (`S3-1`–`S3-5`)

| ID | Verification Item | Target URL / Command Scope | Result (`PASS`/`FAIL`) | Verified At (UTC) | Evidence Link (Sanitized) |
| --- | --- | --- | --- | --- | --- |
| `S3-1` | Clean-folder `pgextwin.exe` SHA-256 & `--version` match (`{{CLI_VERSION}}`) | `{{CLI_EXE_URL}}` | | | |
| `S3-2` | Anonymous `pgextwin list` exit code `0` | `{{SIGNED_FEED_URL}}` | | | |
| `S3-3` | `pgextwin download --output DIR` & offline `pgextwin verify DIR` exit code `0` | `{{SIGNED_FEED_URL}}` | | | |
| `S3-4` | Manual placement into disposable local PG & `CREATE EXTENSION` / `\dx` success | `{{WINDOWS_E2E_PG_VERSION_TESTED}}` | | | |
| `S3-5` | `DROP EXTENSION` & full file removal (`0` leftover residue) | `{{WINDOWS_E2E_PG_VERSION_TESTED}}` | | | |

## 5. Blockers, Go/No-Go Decision & Sign-Off

- **Observed Blockers / Notes**: `{{BLOCKERS_OR_NONE}}`
- **Downstream Gate Decision (SEO 6/6 & Public Announcements)**: `[ ] GO (All 15/15 PASS)  /  [ ] NO-GO (Hold & Remediate)`
- **Recorded By / Timestamp (UTC)**: `{{SIGNOFF_BY}}` / `{{SIGNOFF_AT_UTC}}`
