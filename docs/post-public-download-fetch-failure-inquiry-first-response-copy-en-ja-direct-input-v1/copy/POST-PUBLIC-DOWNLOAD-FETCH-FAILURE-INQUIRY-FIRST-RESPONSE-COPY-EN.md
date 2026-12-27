# Post-Public Download / Fetch-Failure Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). Network and download troubleshooting is consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), broken asset links or reproducible fetch defects in public Issues (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`), and suspected redirect hijacking or payload tampering in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in download/fetch-failure inquiry copy).

---

### DF-01: Download / Fetch Failure Channel Routing & Minimal Diagnostic Prompt

Thank you for letting us know about a download or catalog feed fetch failure.

We do **not** publish or accept support requests via personal email addresses. To help us diagnose the issue quickly in GitHub Discussions (`{{DISCUSSIONS_URL}}`) — or in `{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}` for broken links — please share these sanitized details:

- **Method & CLI Version**: Browser download from `{{PUBLIC_CATALOG_SITE_URL}}` or CLI command (`{{CLI_RELEASE_TAG}}`)
- **Target Asset**: Extension name, extension version, and PostgreSQL major version
- **Error Details**: HTTP status code (e.g., 403, 404, 429, TLS/timeout), CLI exit code, and sanitized error message (please omit internal proxy credentials or private hostnames)
- **Reference Guide**: `{{PUBLIC_DOWNLOAD_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

If you suspect an unexpected redirect or archive tampering, please do not post exploit details publicly and report privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### DF-02: HTTP 404 / Missing Release Asset or Outdated Catalog Feed Cache Copy

Thank you for reporting a `404 Not Found` or missing asset error.

Before assuming a broken release, please check:
1. **Refresh the Catalog Feed**: Re-fetch the latest signed catalog feed using `{{CLI_RELEASE_TAG}}` so you are not referencing a superseded or cached URL.
2. **Confirm Live Entry**: Check the extension's current version and supported PostgreSQL major versions on `{{PUBLIC_CATALOG_SITE_URL}}` and review `{{PUBLIC_DOWNLOAD_GUIDE_URL}}`.

If an extension version currently listed on the live catalog still returns HTTP 404, please open an issue at `{{PUBLIC_CATALOG_ISSUES_URL}}` (or `{{PUBLIC_BUILD_ISSUES_URL}}` for CLI download resolution errors) with the exact extension name and version so we can fix the link promptly.

---

### DF-03: HTTP 403 / 429 GitHub Rate Limit & Shared Corporate NAT Retry Guidance Copy

Thank you for sharing the HTTP 403 / 429 response details.

Downloads hosted on GitHub Pages and GitHub Releases can occasionally return temporary rate-limit errors when many unauthenticated clients share a single corporate NAT IP address or CI runner pool:
- Wait briefly for the rate-limit window to reset before retrying, and avoid firing rapid parallel download loops.
- If you are provisioning multiple Windows machines behind the same office network, download and verify the archive once using `{{CLI_RELEASE_TAG}}`, then reuse that verified archive internally according to `{{PUBLIC_DOWNLOAD_GUIDE_URL}}` and `{{PUBLIC_DOCS_URL}}`.

---

### DF-04: TLS Handshake, Corporate Proxy, Allowlist & Redirect Rejection Copy

Thank you for describing the network error. For user safety, the pgextwin CLI (`{{CLI_RELEASE_TAG}}`) enforces strict HTTPS validation and an official redirect allowlist — **please do not attempt to bypass TLS or redirect checks**.

In restricted corporate environments, please check:
- **Proxy Configuration**: Verify `HTTPS_PROXY` / Windows system proxy settings allow HTTPS access to GitHub Pages and GitHub Releases domains.
- **TLS Inspection / Root Certificates**: Confirm Windows root certificates and system time are current, and check whether a corporate TLS-inspection proxy is rewriting URLs or replacing certificates.

If you need assistance narrowing down a proxy or firewall block, feel free to share sanitized details in GitHub Discussions (`{{DISCUSSIONS_URL}}`).

---

### DF-05: Truncated Download, Timeout & Resuming / Offline Mirror Guidance Copy

Thank you for reporting a download timeout or incomplete file transfer.

On slow or unstable connections:
1. Delete any partially downloaded `.zip` or temporary file before retrying so corrupt fragments are not reused.
2. Re-run the download with `{{CLI_RELEASE_TAG}}` and verify the SHA-256 checksum and Authenticode signature using the steps in `{{PUBLIC_DOWNLOAD_GUIDE_URL}}`.
3. For air-gapped or strictly firewalled Windows servers, you can download and verify the archive on an internet-connected workstation and transfer the verified package and checksum files offline (`{{PUBLIC_DOCS_URL}}`).

---

### DF-06: Suspected Unexpected Redirect / Tampered Payload Escalation Copy

Thank you for alerting us to an unexpected redirect or repeated payload integrity failure.

If an official link on `{{PUBLIC_CATALOG_SITE_URL}}` or a fetch via `{{CLI_RELEASE_TAG}}` (baseline `{{RELEASE_DATE}}`) redirects to an unexpected host or delivers an archive that fails verification even after ruling out local proxy interference:
1. Do **not** execute or install the downloaded file.
2. Preserve the observed URL, HTTP status/headers (with any private tokens removed), and SHA-256 hash of the received file.
3. Submit the details privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`), where we target an initial response **within 7 days (best effort)**.
