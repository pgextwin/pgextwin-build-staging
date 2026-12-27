# Post-Public Launch Bug Report Intake Copy (EN)

- **Scope**: Human-facing English bug-report intake guidance and response copy (`BR-01` .. `BR-06`) for pgextwin after formal public launch (`{{RELEASE_DATE}}`).
- **Policy Commitments**: Personal email addresses are NOT disclosed (`mailto:` 0); general questions go to GitHub Discussions (`{{DISCUSSIONS_URL}}`), bugs go to GitHub Issues (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`), and security vulnerabilities go exclusively to GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`) with an initial response target of **within 7 days (best effort)**. Planned deprecations carry a **90-day** notice (with security emergency exception). Site analytics token `{{GA_ID}}` remains `null` until W5 SEO.
- **Progress**: Bug report intake copy direct input **`0/1 -> 1/1` ready**; live intake/sending **`0/1`**, SEO **`0/6`**, upstream approval **`0/79`**, and upstream send **`0/79`** remain unchanged.

---

### BR-01: Bug Report Intake Welcome & Channel Routing (Security Diversion Included)
Thank you for helping improve pgextwin. To ensure your report reaches the right place quickly:
- **Build or extension binary bugs** (Windows x64, PostgreSQL 15–19): Open an issue at `{{PUBLIC_BUILD_ISSUES_URL}}`.
- **CLI 1.0, catalog feed, or website/docs bugs**: Open an issue at `{{PUBLIC_CATALOG_ISSUES_URL}}`.
- **Usage questions or extension requests**: Start a thread at `{{DISCUSSIONS_URL}}`.
- **Security vulnerabilities**: Please **do not** open a public issue. Report confidentially via GitHub Private Vulnerability Reporting at `{{SECURITY_ADVISORY_URL}}` (no personal email addresses are published; initial response is within 7 days best effort).

---

### BR-02: CLI 1.0 Bug Report Intake Copy & Diagnostic Prompts
When reporting an issue with `pgextwin` CLI 1.0 (`list`, `download`, `verify`, `install`), please include (removing any personal paths or credentials):
1. CLI release tag (`{{CLI_RELEASE_TAG}}`) and SHA-256 verification status
2. Windows x64 version/build and PostgreSQL version (15–19)
3. Exact command executed and observed exit code (`0`–`6` or `130`)
4. Sanitized `stderr` JSON output (`pgextwin.cli.result/v1`) and steps to reproduce

---

### BR-03: Extension Binary & PostgreSQL Load Issue Intake Copy
When reporting a binary load or runtime issue for one of the 63 included extensions (296 combinations across PostgreSQL 15–19 on Windows x64), please include:
1. Extension name, version, and target PostgreSQL major version (15–19)
2. Installation method (`pgextwin install` or manual copy) and whether `verify` passed
3. Exact `CREATE EXTENSION` or PostgreSQL server log error message
4. Confirmation that the extension is not listed on the non-included 29 page (`{{PUBLIC_CATALOG_SITE_URL}}`)

---

### BR-04: Catalog Website, Docs & Broken Link Intake Copy
When reporting a broken link, display defect, or EN/JA wording issue on `{{PUBLIC_CATALOG_SITE_URL}}` or `{{PUBLIC_DOCS_URL}}`, please share:
1. Exact page URL and language (`EN` or `JA`)
2. Browser/device and whether accessed anonymously
3. Observed defect vs. expected display or target link

---

### BR-05: Initial Triage & Missing-Info Follow-Up Copy
Thank you for submitting this bug report. We have received it and started initial triage.

To reproduce this reliably on Windows x64, could you share the missing environment or command details listed above? We cannot commit to a fixed turnaround date, and we will post updates directly in this issue as investigation progresses.

---

### BR-06: Resolution & Upstream-Boundary Closure Copy
Thank you again for reporting this issue.
- **If fixed in pgextwin**: The fix has been verified and published; please test with the updated release (`{{CLI_RELEASE_TAG}}`) and reopen if the issue persists.
- **If upstream extension behavior**: Because pgextwin provides Windows x64 packaging without altering upstream extension semantics, this behavior is best tracked with the official upstream project linked from `{{PUBLIC_CATALOG_SITE_URL}}`.

---

## Unconfirmed `null` Tokens Maintained in This Copy Pack (9 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{RELEASE_DATE}}` | `null` | Confirmed official public launch date (YYYY-MM-DD). |
| `{{GA_ID}}` | `null` | GA4 measurement ID issued in W5 SEO phase (ledger-tracked, not embedded in intake copy). |
| `{{PUBLIC_BUILD_ISSUES_URL}}` | `null` | Confirmed live GitHub Issues URL for pgextwin/build. |
| `{{PUBLIC_CATALOG_ISSUES_URL}}` | `null` | Confirmed live GitHub Issues URL for pgextwin/catalog. |
| `{{PUBLIC_CATALOG_SITE_URL}}` | `null` | Confirmed live public catalog website URL. |
| `{{PUBLIC_DOCS_URL}}` | `null` | Confirmed live EN/JA documentation index URL. |
| `{{DISCUSSIONS_URL}}` | `null` | Confirmed live GitHub Discussions URL after Phase B enablement. |
| `{{SECURITY_ADVISORY_URL}}` | `null` | Confirmed live GitHub Private Vulnerability Reporting URL. |
| `{{CLI_RELEASE_TAG}}` | `null` | Confirmed live CLI 1.0 GitHub Release tag. |
