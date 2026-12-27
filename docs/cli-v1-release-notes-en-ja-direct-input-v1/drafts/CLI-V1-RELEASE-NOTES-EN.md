# pgextwin CLI {{CLI_RELEASE_VERSION}} (`{{CLI_RELEASE_TAG}}`)

- **Release date**: `{{RELEASE_DATE}}`
- **CLI version**: `{{CLI_VERSION}}`
- **Target platform**: Windows x64 (`PostgreSQL 15–19`)
- **Download**: `{{CLI_RELEASE_DOWNLOAD_URL}}`
- **Executable URL**: `{{CLI_EXE_URL}}`
- **SHA-256 (`pgextwin.exe`)**: `{{CLI_SHA256}}`

## 1. Overview

`pgextwin` is a Windows x64 command-line tool for querying, downloading, and verifying PostgreSQL extension archives published through the fixed signed Catalog feed (`{{SIGNED_FEED_ENDPOINT_URL}}`).

- **Catalog scope**: 63 extensions across 296 build slots for PostgreSQL 15–19 on Windows x64.
- **License & NOTICE coverage**: 83/83 NOTICE items closed.
- **Non-included items**: 29 non-included items and their review reasons are published separately on the Non-included page.

## 2. Commands & Verified Contract

- **`pgextwin list`**: Queries the fixed signed Catalog with `--query`, `--origin` (`central|external|standalone|all`), `--pg` (`MAJOR|all`), `--arch` (`x64|x86|all`), `--category` (`extensions|spatial|tools|drivers`), `--parity` (`all` or distinct comma-separated `upstream, noted, custom-port, limited`), `--json`, and `--verbose` (`--json` and `--verbose` cannot be combined).
- **`pgextwin download`**: Downloads verified original archives for a single package (`NAME`) or bulk selection (`--all --origin ... --pg ... --arch ...`) into `--output DIR` (never overwrites existing files; exits with code `6` / `output_exists` on conflict) and writes a `pgextwin.download.receipt/v1` receipt. (`--cache DIR` is available only in `PGEXTWIN_INSTALL_PLAN` builds.)
- **`pgextwin verify DIR`**: Verifies downloaded archives in `DIR` against `pgextwin.download.receipt/v1` and the fixed signed Catalog. JSON output reports `verificationLevel: "INTEGRITY_ONLY"` and `artifactSignatureVerified: false`.
- **`pgextwin install` (Plan-Only Boundary)**: Available only in `PGEXTWIN_INSTALL_PLAN` builds (`--version`, `--revision`, `--pg-config`, `--proof-dir`, optional `--offline` with `--cache | --bundle`, `--json`). It generates an install plan only and **does not modify PostgreSQL files or databases**. `--apply` is not available in this release candidate and exits with code `5` (`install_apply_not_available`).

## 3. Fixed Feed Verification, JSON Output & Exit Codes

- **JSON result schema**: `pgextwin.cli.result/v1` (`stdout` on success, `stderr` on error).
- **Exit codes**: `0` (success), `1` (`internal_error`), `2` (`invalid_argument` / `ambiguous_target`), `3` (`no_match`), `4` (`network_error`), `5` (verification / trust / policy / `install_apply_not_available`), `6` (`local_io_error` / `output_exists` / `unsupported_install_target`), `130` (`cancelled`).

## 4. Verify the Downloaded Executable (PowerShell)

```powershell
(Get-FileHash .\pgextwin.exe -Algorithm SHA256).Hash.ToLowerInvariant()
# Compare against: {{CLI_SHA256}}
```

## 5. Known Boundaries

- `pgextwin` does not overwrite existing download directories (`exit 6`).
- `install --apply` is intentionally disabled in the current candidate (`exit 5`); do not expect automated PostgreSQL file installation from this build.
- No runtime locale-switching CLI flag is included in this release.

## 6. Support, Deprecation & Security Policy

- **Deprecation notice**: At least 90 days advance notice before deprecating supported paths (security emergencies excepted).
- **Community support & questions**: GitHub Discussions (`{{DISCUSSIONS_URL}}`).
- **Security reports**: GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`) — best-effort initial response within 7 days. Personal email addresses are not published.

## 7. References

- Release page: `{{CLI_RELEASE_DOWNLOAD_URL}}`
- Fixed signed Catalog feed: `{{SIGNED_FEED_ENDPOINT_URL}}`
