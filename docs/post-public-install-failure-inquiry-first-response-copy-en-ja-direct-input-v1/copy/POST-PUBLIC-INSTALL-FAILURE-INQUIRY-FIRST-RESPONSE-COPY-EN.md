# Post-Public Install-Failure Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). Installation troubleshooting is consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), reproducible package/CLI defects in public Issues (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`), and suspected tampering or security issues in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in install-failure inquiry copy).

---

### IF-01: Install-Failure Channel Routing & Initial Diagnostic Prompt

Thank you for reaching out about an installation issue with pgextwin.

We do **not** publish or accept support requests via personal email addresses. Please share the following minimal, sanitized details in GitHub Discussions (`{{DISCUSSIONS_URL}}`) — or in `{{PUBLIC_BUILD_ISSUES_URL}}` if you have a reproducible CLI or package bug — so we can help diagnose the failure quickly:

- **Environment**: Windows version/architecture (x64) and PostgreSQL major version
- **Target Extension & CLI Version**: Extension name on `{{PUBLIC_CATALOG_SITE_URL}}` and CLI release (`{{CLI_RELEASE_TAG}}`)
- **Command & Output**: Exact command run, exit code, and error message (please redact internal hostnames, passwords, or private paths)
- **Reference Docs**: `{{PUBLIC_TROUBLESHOOTING_URL}}` / `{{PUBLIC_DOCS_URL}}`

If you suspect archive tampering or a security vulnerability, please do not post details publicly and instead use **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### IF-02: Administrator Privileges, UAC & Target Directory Permission Failure Copy

Thank you for sharing the error details. Permission and file-lock errors during installation on Windows most commonly happen for one of three reasons:

1. **Non-Elevated Terminal**: Writing into `C:\Program Files\PostgreSQL\<major>\lib` or `share\extension` typically requires running PowerShell or Command Prompt as Administrator.
2. **PostgreSQL Service File Lock**: If an older version of the extension DLL is already loaded by the running PostgreSQL service, stop the PostgreSQL service briefly before replacing files, then restart it.
3. **Target Path Mismatch**: Confirm that the target PostgreSQL installation directory passed to the CLI (`{{CLI_RELEASE_TAG}}`) matches the active PostgreSQL instance.

Please see `{{PUBLIC_TROUBLESHOOTING_URL}}` for step-by-step checks and reply in `{{DISCUSSIONS_URL}}` with the updated result if the issue persists.

---

### IF-03: PostgreSQL Major Version / Architecture Mismatch & DLL Load Failure Copy

Thank you for the details. When files install cleanly but `CREATE EXTENSION` or server startup fails to load the DLL, please verify:

- **PostgreSQL Major Version Match**: Extension binaries are built for a specific Windows x64 PostgreSQL major version (for example, PG 16 binaries cannot be loaded into PG 17). Confirm the package entry on `{{PUBLIC_CATALOG_SITE_URL}}` matches your server's `SELECT version();` output.
- **`shared_preload_libraries` Requirement**: Some extensions require adding the library name to `shared_preload_libraries` in `postgresql.conf` and restarting the PostgreSQL service before running `CREATE EXTENSION`.
- **Runtime Dependencies**: Ensure the required Microsoft Visual C++ Redistributable (x64) and any extension-specific dependencies listed in `{{PUBLIC_DOCS_URL}}` are present.

If all of the above match and loading still fails, please share the sanitized PostgreSQL server log excerpt in `{{DISCUSSIONS_URL}}` or `{{PUBLIC_BUILD_ISSUES_URL}}`.

---

### IF-04: SHA-256 Checksum, Authenticode Signature & Signed Feed Verification Failure Copy

Thank you for reporting a verification failure. **Please do not bypass checksum or signature verification.**

Before assuming a corrupted release, please check:
1. **Clean Re-Download**: Re-run download and verification (`{{CLI_RELEASE_TAG}}`) to rule out an interrupted transfer or a corporate proxy modifying the response.
2. **System Clock & Root Certificates**: Confirm the Windows system clock is accurate and Windows root certificates are up to date so Authenticode and TLS validation can succeed.
3. **Catalog Baseline Check**: Cross-check the expected extension version and guidance on `{{PUBLIC_CATALOG_SITE_URL}}` and `{{PUBLIC_TROUBLESHOOTING_URL}}`.

If a clean re-download still fails signature or SHA-256 verification against the official release, please treat it as a potential integrity/security issue and report it privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### IF-05: Corporate Proxy, Firewall, TLS & Antivirus / SmartScreen Blocking Copy

Thank you for describing your Windows environment. In restricted corporate networks or freshly published releases (baseline `{{RELEASE_DATE}}`), installation may be blocked outside PostgreSQL itself:

- **Proxy / TLS Inspection**: Confirm `HTTPS_PROXY` / Windows proxy settings allow HTTPS access to GitHub Pages and GitHub Releases, and check whether TLS inspection proxies are replacing certificates.
- **SmartScreen / Endpoint Antivirus**: Newly signed binaries (`{{CLI_RELEASE_TAG}}`) can occasionally trigger heuristic warnings or quarantine in endpoint security tools. Check your antivirus quarantine log and verify the file's Authenticode signature and SHA-256 hash using the steps in `{{PUBLIC_DOCS_URL}}`.

If you need to report a broken download URL or catalog metadata error, please open an issue at `{{PUBLIC_CATALOG_ISSUES_URL}}` or `{{PUBLIC_BUILD_ISSUES_URL}}`.

---

### IF-06: Partial Install Cleanup & Escalation to Public Bug Report Copy

Thank you for following up after an interrupted installation.

To return your environment to a clean state before retrying:
1. Check `lib` and `share\extension` in your PostgreSQL directory for partially copied files from the failed extension and remove any incomplete leftovers (with the PostgreSQL service stopped if a DLL is locked).
2. Re-verify the downloaded archive using `{{CLI_RELEASE_TAG}}` and review `{{PUBLIC_TROUBLESHOOTING_URL}}`.
3. If the installation still fails reproducibly on a supported Windows x64 + PostgreSQL combination, please open a bug report at `{{PUBLIC_BUILD_ISSUES_URL}}` with your sanitized command, exit code, and environment versions so we can investigate and track a fix.
