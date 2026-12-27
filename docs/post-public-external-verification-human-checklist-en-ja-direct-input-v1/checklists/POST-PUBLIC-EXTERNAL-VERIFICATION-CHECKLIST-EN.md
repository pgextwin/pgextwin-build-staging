# Post-Publication External Verification — Human-Executable Checklist (EN)

- **Execution timestamp (UTC)**: `{{EXTERNAL_VERIFY_EXECUTED_AT_UTC}}`
- **Release date / tag**: `{{RELEASE_DATE}}` / `{{RELEASE_TAG}}` (`{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`)
- **Windows E2E host OS / PostgreSQL tested**: `{{WINDOWS_E2E_HOST_OS_BUILD}}` / `{{WINDOWS_E2E_PG_VERSION_TESTED}}`
- **Authoritative refs**: `#1494` (`e3cd4d13`), `#1501` (`383a162d`), `#1500` (`4d6a25a1`), `#1506` (`0eb763b4`)

---

## 1. Unauthenticated Site & README Verification

### - [ ] `S1-1`: Public Website Top Pages (EN/JA) & Core Guides HTTP 200
- **Target**: Official public website EN/JA homepages, docs hub, and primary guides.
- **Procedure**: Open each page in a logged-out incognito browser and run anonymous `curl -I` / `GET`.
- **Expected Result**: All target URLs return HTTP 200 with clean UTF-8 rendering and no broken layout.
- **Evidence to Record**: Timestamped HTTP status log and full-page screenshots (EN/JA).
- **Handling on Mismatch**: Stop downstream SEO/announcements immediately; inspect GitHub Pages deployment and revert/fix before re-running.

### - [ ] `S1-2`: EN/JA Cross-Links & Build/Catalog Cross-Repo Links (68 Docs / 84 Slots)
- **Target**: EN/JA language switchers and cross-repo links between `pgextwin/build` and `pgextwin/catalog` (`#1466`).
- **Procedure**: Traverse language toggle links and cross-repo references while logged out; scan for legacy repo names (`-dev`, `-staging`, `-clean-candidate`).
- **Expected Result**: Zero 404 responses and zero legacy development/staging/candidate repo references.
- **Evidence to Record**: Link-check summary log (`0` 404s, `0` legacy references).
- **Handling on Mismatch**: Halt external announcements; apply targeted link fix PR and re-verify `S1-2`.

### - [ ] `S1-3`: Non-Included 29/29 Public Display (EN/JA)
- **Target**: Public Non-included page (`site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`) reflecting `8 + 21 = 29` items (`#1474` / `#1500`).
- **Procedure**: Verify all 29 items appear in both EN and JA with `displayName`, `id`, `reason`, `lastReviewedOn`, and `officialUrl`, and confirm no private notes or `pg_stat_kcache` appear.
- **Expected Result**: Exact 29/29 items rendered in EN/JA with public-safe fields only and zero duplicates.
- **Evidence to Record**: Count check output (`29/29` EN/JA) and archived page snapshot.
- **Handling on Mismatch**: Hold public launch announcements; inspect `#1500` patch application and re-verify.

### - [ ] `S1-4`: Unauthenticated Repository README / SECURITY / SUPPORT Rendering
- **Target**: `README.md`, `README_ja.md`, `SECURITY.md`, and `SUPPORT.md` on both `pgextwin/build` and `pgextwin/catalog`.
- **Procedure**: Open each file on GitHub in a logged-out browser window and inspect headings, tables, and code fences.
- **Expected Result**: Clean Markdown rendering with zero broken code blocks, tables, or private links.
- **Evidence to Record**: Visual checklist sign-off and captured URLs with UTC timestamp.
- **Handling on Mismatch**: Pause announcements; fix broken Markdown formatting and re-check logged out.

### - [ ] `S1-5`: Zero Unresolved Tokens & Zero Personal Email Leakage Scan
- **Target**: Published HTML pages and repository Markdown documents.
- **Procedure**: Run an automated scan against fetched public content for `{{...}}` placeholders and personal email / `mailto:` strings.
- **Expected Result**: `0` unresolved `{{...}}` tokens and `0` `mailto:` / personal email occurrences.
- **Evidence to Record**: Scanner exit code `0` and matched-count output (`0` / `0`).
- **Handling on Mismatch**: Immediately abort rollout progression; purge leaked token or address and re-scan.

---

## 2. Release & Signed Feed Verification

### - [ ] `S2-1`: Anonymous Download of CLI Release & Executable
- **Target**: `{{CLI_RELEASE_DOWNLOAD_URL}}` and `{{CLI_EXE_URL}}` (`{{CLI_RELEASE_TAG}}`).
- **Procedure**: Fetch both URLs anonymously (`curl -fL` / logged-out browser) and save `pgextwin.exe`.
- **Expected Result**: Final HTTP 200 response after redirects and non-empty `pgextwin.exe` binary saved cleanly.
- **Evidence to Record**: HTTP redirect chain log and downloaded byte length.
- **Handling on Mismatch**: Do not proceed to `S3-*` or announcements; verify Release asset visibility and URL pins.

### - [ ] `S2-2`: Executable SHA-256 Checksum Match
- **Target**: Downloaded `pgextwin.exe` vs published `{{CLI_SHA256}}` / `{{CLI_SHA256_UPPER}}`.
- **Procedure**: Compute SHA-256 locally (`Get-FileHash -Algorithm SHA256` or `sha256sum`) and compare case-insensitively against the Release Notes and checksum file.
- **Expected Result**: Exact 64-hex SHA-256 match with `{{CLI_SHA256}}` / `{{CLI_SHA256_UPPER}}`.
- **Evidence to Record**: Command output showing computed hash and `MATCH` confirmation.
- **Handling on Mismatch**: Treat as release-integrity blocker; halt immediately, quarantine artifact, and escalate to owner/dot.

### - [ ] `S2-3`: Anonymous Signed Feed Fetch & Envelope Schema Check
- **Target**: `{{SIGNED_FEED_URL}}` and `{{SIGNED_FEED_ENDPOINT_URL}}`.
- **Procedure**: Perform anonymous HTTP GET and parse JSON envelope fields (version, timestamp, signature block, item count).
- **Expected Result**: HTTP 200, valid JSON envelope, and all required signed-feed metadata fields present.
- **Evidence to Record**: HTTP status, byte size, and sanitized envelope metadata summary.
- **Handling on Mismatch**: Halt rollout; inspect feed publishing pipeline and rollback if malformed.

### - [ ] `S2-4`: Positive Signed Feed Signature Verification
- **Target**: Fetched signed catalog feed from `{{SIGNED_FEED_ENDPOINT_URL}}`.
- **Procedure**: Run the CLI or offline verifier against the downloaded signed feed envelope.
- **Expected Result**: Signature verification returns `PASS` (exit code `0`).
- **Evidence to Record**: Verifier stdout/exit code log with UTC timestamp.
- **Handling on Mismatch**: Immediate stop; do not announce release until signing/trust root mismatch is resolved.

### - [ ] `S2-5`: Negative 1-Byte Tamper Rejection Test
- **Target**: Local copy of the fetched signed catalog feed.
- **Procedure**: Flip 1 byte in a local copy of the feed payload and re-run signature verification.
- **Expected Result**: Verifier strictly rejects the tampered copy (`FAIL`, exit code `5`).
- **Evidence to Record**: Negative-test verifier stderr and non-zero exit code (`5`).
- **Handling on Mismatch**: Critical security blocker; abort public announcement and escalate immediately.

---

## 3. Windows Fresh Install E2E Verification

### - [ ] `S3-1`: Clean Windows x64 Fresh Download & Hash Check
- **Target**: Clean Windows x64 host (`{{WINDOWS_E2E_HOST_OS_BUILD}}`) downloading `{{CLI_EXE_URL}}`.
- **Procedure**: Download `pgextwin.exe` into a fresh directory and verify `Get-FileHash` equals `{{CLI_SHA256}}`.
- **Expected Result**: Clean download and exact SHA-256 match with zero SmartScreen/corrupted-file errors.
- **Evidence to Record**: PowerShell transcript of download and `Get-FileHash` output.
- **Handling on Mismatch**: Stop E2E run; verify CDN/Release asset integrity before retrying on a clean host.

### - [ ] `S3-2`: CLI `--version` & Anonymous `list` Smoke Test
- **Target**: `pgextwin.exe --version` (`{{CLI_VERSION}}`) and `pgextwin.exe list`.
- **Procedure**: Execute `pgextwin.exe --version` and `pgextwin.exe list --pg 17 --json` against the public anonymous feed.
- **Expected Result**: `--version` outputs `{{CLI_VERSION}}`; `list` returns exit code `0` with valid `pgextwin.cli.result/v1` JSON.
- **Evidence to Record**: Sanitized stdout/exit codes for both commands.
- **Handling on Mismatch**: Halt E2E; inspect CLI version stamp or public feed reachability.

### - [ ] `S3-3`: Representative Extension Install Execution (Release Build Contract)
- **Target**: Representative extension package on disposable local PostgreSQL (`{{WINDOWS_E2E_PG_VERSION_TESTED}}`).
- **Procedure**: Run `pgextwin.exe install` per the final released CLI 1.0 contract (note: current pre-release candidate is plan-only until dot completes production apply enrollment).
- **Expected Result**: Exit code `0`, expected extension files placed, and journal state consistent.
- **Evidence to Record**: Command exit code, placed-file listing, and journal verification summary.
- **Handling on Mismatch**: Stop E2E and do not proceed to announcements; capture diagnostic code and revert disposable PG prefix.

### - [ ] `S3-4`: `pgextwin.exe verify` & `CREATE EXTENSION` Smoke Test
- **Target**: Installed extension in disposable PostgreSQL (`{{WINDOWS_E2E_PG_VERSION_TESTED}}`).
- **Procedure**: Run `pgextwin.exe verify` on the download directory and execute `CREATE EXTENSION` in PostgreSQL.
- **Expected Result**: `verify` exits `0` and `CREATE EXTENSION` succeeds without missing DLL or ABI errors.
- **Evidence to Record**: `verify` JSON output and PostgreSQL `CREATE EXTENSION` / `\dx` confirmation.
- **Handling on Mismatch**: Abort rollout progression; record exact PostgreSQL/DLL error and escalate for binary fix.

### - [ ] `S3-5`: `DROP EXTENSION` & Clean Uninstall / Rollback Verification
- **Target**: Disposable PostgreSQL instance (`{{WINDOWS_E2E_PG_VERSION_TESTED}}`) and filesystem prefix.
- **Procedure**: Run `DROP EXTENSION` followed by the released uninstall/cleanup path and inspect the PostgreSQL directory.
- **Expected Result**: Clean removal with exit code `0` and zero leftover orphan files or corrupted state.
- **Evidence to Record**: Post-cleanup directory diff and exit code `0` log.
- **Handling on Mismatch**: Flag uninstall regression; hold SEO/announcements until clean restoration is confirmed.
