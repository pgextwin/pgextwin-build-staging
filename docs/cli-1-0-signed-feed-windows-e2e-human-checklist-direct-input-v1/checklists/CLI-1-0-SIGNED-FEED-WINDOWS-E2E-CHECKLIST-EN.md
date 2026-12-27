# CLI 1.0 & Signed Catalog Feed Windows E2E Human Verification Checklist (EN)

- **Scope**: Human-facing Windows x64 end-to-end verification checklist for **pgextwin CLI 1.0** (`list`, `download`, `verify`, `install`) and the fixed signed catalog feed v1.
- **Verified Baseline**: Candidate `pgextwin/catalog-clean-candidate` (`cli-v1-integrated-candidate` @ `1cfb2625efccec60c23f66ba6e7af3562ca3d7d2`, Run `52130875900` `28/28` fixture mechanical checks PASS), anchored to `#1498` (`2d930f77`), `#1503` (`b0433bcc`), `#1506` (`0eb763b4`), `#1441`, and `#1448`.
- **Progress**: Direct input checklist **`0/1 -> 1/1` ready**; CLI candidate completion remains **`0/1`** and live Windows E2E remains **`0/1`**.
- **Placeholder-12 Policy Decisions Applied**: Publish/effective/review dates = official cutover date (`null` until cutover); deprecation notice = **90 days** (with security emergency exception); security initial response = **within 7 days best effort**; personal email = **not disclosed** (`mailto:` 0, routed to GitHub Private Vulnerability Reporting / Discussions); GA4 measurement ID enabled in W5 SEO phase (`null`); Discussions & Private Vulnerability Reporting enabled in W3 Phase B.

## 1. Human Windows E2E Checklist (`WE-1` .. `WE-8`)

### WE-1: Pre-E2E Production Readiness & Identity Gate
- **Target**: Resolution of `#1498` six production residual items and production identity pins (`{{PRODUCTION_CATALOG_REPOSITORY_ID}}`, `{{PRODUCTION_BUILD_REPOSITORY_ID}}`, `{{OFFLINE_TRUST_ROOT_SHA256}}`).
- **Procedure**: Confirm production CLI release `{{CLI_RELEASE_VERSION}}` (`{{CLI_RELEASE_TAG}}`) and signed feed v1 (`{{SIGNED_FEED_ENDPOINT_URL}}`) are live and authorized; confirm candidate fixture workflow `.github/workflows/cli-contract-fixtures.yml` is NOT substituted for production verification.
- **Pass Criteria**: All required production identity pins and URLs are confirmed non-null before starting live E2E; catalog scale matches verified baseline (63 extensions, 296 combinations, PG15-19, NOTICE 83/83).
- **Evidence**: Save pre-E2E identity confirmation record with exact repository IDs and commit SHAs.
- **Stop / Failure Condition**: If any production identity pin or trust root remains unconfigured (`null`), halt E2E immediately (expected CLI fail-closed exit code `5`).

### WE-2: Clean Windows x64 Binary Acquisition & SHA-256 Verification
- **Target**: Standalone Native AOT `pgextwin.exe` downloaded from `{{CLI_EXE_URL}}` on a clean Windows x64 host (`{{WINDOWS_E2E_TARGET_OS_BUILD}}`).
- **Procedure**: Download `pgextwin.exe` anonymously (no GitHub login), compute SHA-256 with `Get-FileHash -Algorithm SHA256`, and compare character-for-character against `{{CLI_SHA256}}`.
- **Pass Criteria**: HTTP 200 anonymous download succeeds; computed SHA-256 matches `{{CLI_SHA256}}` exactly; binary launches cleanly without requiring extra .NET runtime installation.
- **Evidence**: Save `Get-FileHash` output and `pgextwin --help` / version output.
- **Stop / Failure Condition**: Any SHA-256 mismatch, download failure, or SmartScreen/execution block halts E2E immediately.

### WE-3: Fixed Signed Catalog Feed & Offline Trust Root Verification
- **Target**: Fixed signed catalog feed v1 endpoint (`{{SIGNED_FEED_ENDPOINT_URL}}`), digest (`{{SIGNED_CATALOG_SHA256}}`), and offline trust root (`{{OFFLINE_TRUST_ROOT_SHA256}}`).
- **Procedure**: Run CLI against the fixed signed feed endpoint and also run a negative check with a tampered/untrusted feed or unconfigured trust root to confirm fail-closed rejection.
- **Pass Criteria**: Valid signed feed passes verification; tampered or untrusted input fails closed with exit code `5` (`verification_failed` / `offline_trust_root_not_configured`) on `stderr`.
- **Evidence**: Save positive and negative run outputs (exit codes + sanitized stderr JSON).
- **Stop / Failure Condition**: Accepting a tampered feed or returning exit code `0` on trust failure is a critical release blocker; abort immediately.

### WE-4: `list` Command Live Windows E2E
- **Target**: `pgextwin list` against the live signed feed on Windows x64.
- **Procedure**: Execute `list` with valid filters (e.g., PostgreSQL 15–19 extension queries), an unmatched query, and an invalid argument; inspect both human output and JSON (`pgextwin.cli.result/v1`) on `stdout`.
- **Pass Criteria**: Valid query returns exit code `0` with accurate extension metadata; unmatched query returns exit code `3` (`no_match`); invalid argument returns exit code `2` (`invalid_argument`); network block returns exit code `4` (`network_error`).
- **Evidence**: Save stdout/stderr transcripts and `$LASTEXITCODE` for each case.
- **Stop / Failure Condition**: Wrong exit code, malformed `pgextwin.cli.result/v1` JSON, or missing catalog entries halts E2E.

### WE-5: `download` & `verify` Command Live Windows E2E
- **Target**: `pgextwin download` and `pgextwin verify` on Windows x64, including download receipt (`pgextwin.download.receipt/v1`) and no-clobber boundary.
- **Procedure**: Download a verified extension package to a fresh folder, verify receipt schema (`pgextwin.download.receipt/v1`), re-run into the same destination to confirm no-clobber protection, then run `verify` on the intact package and on a 1-byte-modified copy.
- **Pass Criteria**: Clean download + `verify` return exit code `0`; existing output conflict returns exit code `6` (`output_exists`) without overwriting; modified copy fails `verify` with exit code `5` (`verification_failed` / `artifact_mismatch`).
- **Evidence**: Save receipt JSON, `$LASTEXITCODE` records, and tampered-file failure log.
- **Stop / Failure Condition**: Overwriting an existing file or passing `verify` on a modified archive immediately blocks release.

### WE-6: `install` Command Protected Apply & Rollback E2E
- **Target**: `pgextwin install` against an isolated Windows x64 PostgreSQL directory (`{{WINDOWS_E2E_PG_INSTALL_DIR}}`), aligned with `#1448` journal/ledger-last & 5-interruption boundary.
- **Procedure**: Run `install` plan/dry-run check first, verify unapproved `--apply` / unsupported target protections, then execute authorized protected install on the isolated target and verify post-install file presence and clean rollback behavior on simulated/interrupted failure.
- **Pass Criteria**: Unsupported target returns exit code `6` (`unsupported_install_target`); unapproved apply gate returns exit code `5` (`install_apply_not_available` / `install_route_not_approved`); authorized install succeeds with exit code `0` and leaves zero orphaned files on rollback.
- **Evidence**: Save directory listing before/after install, `$LASTEXITCODE`, and rollback verification record.
- **Stop / Failure Condition**: Partial file corruption, failed rollback, or bypassing `--apply` policy halts release immediately.

### WE-7: Exit Code & Error Stream Contract Spot-Check
- **Target**: All **8 verified exit codes** (`0`, `1`, `2`, `3`, `4`, `5`, `6`, `130`), `stdout`/`stderr` stream separation, and `#1503` EN/JA human help/error copy parity.
- **Procedure**: Cross-check observed exit codes (`0`, `2`, `3`, `4`, `5`, `6`, plus Ctrl+C `130` and internal error `1` mapping) and confirm `stderr` JSON follows `pgextwin.cli.result/v1` with clear human guidance and zero personal email addresses (`mailto:` 0).
- **Pass Criteria**: 100% exit code and stream-separation compliance across all 4 commands (`list`, `download`, `verify`, `install`); help/error wording matches `#1503`.
- **Evidence**: Save exit-code matrix check log.
- **Stop / Failure Condition**: Stream mixing (errors on stdout), undocumented exit codes, or leaked personal email halts release.

### WE-8: Evidence Archival, Placeholder-12 Alignment & Go/No-Go Sign-Off
- **Target**: Complete Windows E2E evidence bundle and release policy alignment.
- **Procedure**: Confirm all `WE-1`..`WE-7` items are PASS, confirm release/support text respects the 12 placeholder decisions (90-day deprecation notice with security emergency exception, 7-day best-effort security response, GitHub Private Vulnerability Reporting & Discussions only, GA4 deferred to SEO phase), and record `{{WINDOWS_E2E_OPERATOR_SIGN_OFF}}`.
- **Pass Criteria**: 8/8 check groups PASS, 0 unresolved FAIL items, operator sign-off recorded.
- **Evidence**: Archive signed checklist + sanitized E2E logs (no secrets/tokens) in the release evidence record.
- **Stop / Failure Condition**: Any unresolved FAIL in `WE-1`..`WE-7` blocks CLI 1.0 publication and public announcement.

## 2. Unconfirmed `null` Tokens Maintained in This Checklist (12 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{CLI_RELEASE_VERSION}}` | `null` | Final semantic version (X.Y.Z) of CLI 1.0 production build. |
| `{{CLI_RELEASE_TAG}}` | `null` | Final GitHub Release tag (cli-vX.Y.Z) for CLI 1.0. |
| `{{CLI_EXE_URL}}` | `null` | Anonymous HTTP 200 download URL for production pgextwin.exe. |
| `{{CLI_SHA256}}` | `null` | Measured lowercase SHA-256 of production pgextwin.exe. |
| `{{SIGNED_FEED_ENDPOINT_URL}}` | `null` | Fixed production signed catalog feed v1 endpoint URL. |
| `{{SIGNED_CATALOG_SHA256}}` | `null` | Measured SHA-256 of published signed catalog feed v1. |
| `{{OFFLINE_TRUST_ROOT_SHA256}}` | `null` | Final production offline trust root SHA-256 pin. |
| `{{PRODUCTION_CATALOG_REPOSITORY_ID}}` | `null` | Authorized final public pgextwin/catalog numeric repository ID. |
| `{{PRODUCTION_BUILD_REPOSITORY_ID}}` | `null` | Authorized final public pgextwin/build numeric repository ID. |
| `{{WINDOWS_E2E_TARGET_OS_BUILD}}` | `null` | Exact clean Windows x64 OS version and build number used for E2E. |
| `{{WINDOWS_E2E_PG_INSTALL_DIR}}` | `null` | Isolated PostgreSQL Windows x64 installation directory tested. |
| `{{WINDOWS_E2E_OPERATOR_SIGN_OFF}}` | `null` | Human reviewer handle and UTC timestamp upon completing WE-1..WE-8. |
