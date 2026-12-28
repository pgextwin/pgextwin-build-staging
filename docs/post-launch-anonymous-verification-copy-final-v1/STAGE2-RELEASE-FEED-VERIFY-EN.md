# Stage 2: Anonymous Release Asset & Signed Feed Verification Guide (EN)

- **CLI Release**: `{{CLI_RELEASE_TAG}}` (Version `{{CLI_VERSION}}`)
- **CLI Binary URL**: `{{CLI_EXE_URL}}` | Expected SHA-256: `{{CLI_SHA256}}`
- **Signed Catalog Feed URL**: `{{SIGNED_FEED_URL}}` (`pgextwin.catalog.feed/v1`)

## Purpose

Verify from an unauthenticated client that the published Windows CLI executable and signed catalog feed are publicly downloadable, match their published SHA-256 checksums, pass cryptographic signature verification, and reject tampered input.

## Verification Steps (`S2-1` to `S2-5`)

1. **Anonymous Binary Fetch (`S2-1`)**: Download `{{CLI_EXE_URL}}` without authentication and confirm HTTP `200` and non-zero file size.
2. **SHA-256 Checksum Match (`S2-2`)**: Run `Get-FileHash .\pgextwin.exe -Algorithm SHA256` on Windows PowerShell and confirm an exact case-insensitive match against `{{CLI_SHA256}}`.
3. **Signed Feed Fetch & Schema Check (`S2-3`)**: Fetch `{{SIGNED_FEED_URL}}` anonymously and confirm HTTP `200` with valid `pgextwin.catalog.feed/v1` envelope metadata and signature fields.
4. **Positive Verification (`S2-4`)**: Run `pgextwin verify` against a clean downloaded staging directory and confirm exit code `0` (`PASS`).
5. **Negative Tamper Check (`S2-5`)**: Flip 1 byte in a copy of a staged archive or feed payload and re-run `pgextwin verify`. Confirm verification fails deterministically with exit code `5` (`FAIL`).

## Pass Criteria & Stop Conditions

- **Pass**: Anonymous HTTP `200` for both binary and feed, exact SHA-256 match, positive verification exit code `0`, and 1-byte tamper rejection exit code `5`.
- **Immediate Halt**: Any SHA-256 mismatch (`S2-2`) or failure to verify valid signatures / reject a 1-byte tampered copy (`S2-4` / `S2-5`) is a critical blocker—quarantine artifacts and halt all public announcements and SEO submissions.
