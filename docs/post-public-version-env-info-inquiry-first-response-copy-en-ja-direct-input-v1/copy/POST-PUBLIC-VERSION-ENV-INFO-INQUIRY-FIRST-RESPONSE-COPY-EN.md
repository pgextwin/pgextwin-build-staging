# Post-Public Version Check / Environment Info Collection Inquiry First-Response Copy (EN)

> Direct-input first-response copy for post-public version check and environment information collection inquiries.  
> Unconfirmed live values remain placeholder tokens (`null` in manifest) until formal release confirmation.  
> Release Date: `{{RELEASE_DATE}}` | GA ID: `{{GA_ID}}` | CLI Release Tag: `{{CLI_RELEASE_TAG}}`

---

## VE-01: Initial Acknowledgment & Diagnostics Purpose

Thank you for reaching out to pgextwin.

To help verify your setup or diagnose an issue accurately without guesswork, please collect the version and environment details outlined below (also summarized in our diagnostics guide `{{PUBLIC_DIAGNOSTICS_GUIDE_URL}}` and public docs `{{PUBLIC_DOCS_URL}}`).

---

## VE-02: Checking pgextwin CLI Version & Binary Path

Please confirm which pgextwin CLI binary is active on your machine and compare it against the current published release tag (`{{CLI_RELEASE_TAG}}`):

1. **CLI version output**: Run your installed `pgextwin` version command and copy the exact version line.
2. **Resolved executable path**: Run `where.exe pgextwin` (or `Get-Command pgextwin` in PowerShell) to confirm no older copy earlier on `PATH` is being invoked by mistake.

---

## VE-03: Checking PostgreSQL Major/Minor Version & Installed Extensions

Because Windows PostgreSQL extension binaries are built per PostgreSQL major version, please capture:

1. **PostgreSQL server version**: Output of `SELECT version();` or `postgres.exe --version` for the target instance.
2. **Installed extension versions**: Output of `SELECT extname, extversion FROM pg_extension ORDER BY extname;` for the affected database.
3. **Catalog reference**: Note the extension name and version listed on the public catalog site (`{{PUBLIC_CATALOG_SITE_URL}}`) if you are comparing against a published entry.

---

## VE-04: Checking Windows OS, Architecture & Runtime Environment

Please include a brief summary of your host environment:

1. **Windows version/build and architecture**: Confirm Windows 10/11 or Windows Server version/build and **x64 (64-bit)** architecture.
2. **Shell and privilege context**: Whether you ran commands in PowerShell or Command Prompt, and whether an elevated (Administrator) session was used.
3. **Installation path & network mode**: Whether PostgreSQL is installed in a custom directory or behind a corporate proxy/offline environment.

---

## VE-05: Redaction & Security Privacy Notice Before Sharing Logs

Before pasting command output into any public GitHub thread:

- **Redact sensitive values**: Remove database passwords, connection strings, API tokens, internal hostnames, and personal usernames/paths.
- **No personal email channel**: We do not accept diagnostic bundles or inquiries via personal email. Use only official GitHub channels.
- **Suspected security issues**: If your environment output reveals a suspected vulnerability in pgextwin or a packaged extension, do **not** post it publicly. Report it via GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`). We aim to provide an initial security response within **7 days (best effort)**.

---

## VE-06: Next Steps & Public Triage Submission

Please reply in your existing thread—or open a single new thread in `{{DISCUSSIONS_URL}}` (general setup/questions), `{{PUBLIC_BUILD_ISSUES_URL}}` (binary/install/runtime issues), or `{{PUBLIC_CATALOG_ISSUES_URL}}` (catalog/feed/docs issues)—with the redacted summary above.

Live documentation links and official release tags become active upon formal publication (`{{RELEASE_DATE}}`, GA `{{GA_ID}}`).
