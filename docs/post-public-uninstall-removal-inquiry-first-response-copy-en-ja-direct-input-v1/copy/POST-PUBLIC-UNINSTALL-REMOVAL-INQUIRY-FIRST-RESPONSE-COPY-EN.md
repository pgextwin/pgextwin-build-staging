# Post-Public Uninstall / Removal Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens with resolution conditions until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). Uninstall and cleanup questions are consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), reproducible uninstall defects or documentation gaps in public Issues (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`), and security concerns in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in uninstall/removal inquiry copy).

---

### UN-01: Uninstall / Removal Channel Routing & Pre-Removal Safety Prompt

Thank you for reaching out about uninstalling a PostgreSQL extension or removing the pgextwin CLI.

**Before dropping any database extension, please confirm you have a current, verified database backup.** We do **not** publish or accept support requests via personal email addresses. For step-by-step assistance in GitHub Discussions (`{{DISCUSSIONS_URL}}`) — or to report a reproducible removal bug in `{{PUBLIC_BUILD_ISSUES_URL}}` — please share:

- **Target to Remove**: Extension name on `{{PUBLIC_CATALOG_SITE_URL}}` and/or CLI release (`{{CLI_RELEASE_TAG}}`)
- **Environment**: Windows x64 version and PostgreSQL major version
- **Current Symptom**: Exact SQL or file-removal error message (with credentials and private paths redacted)
- **Reference Guide**: `{{PUBLIC_UNINSTALL_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

If your inquiry involves a security vulnerability, please report it privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### UN-02: Database-Side Extension Removal (`DROP EXTENSION` & Dependent Object Check)

Thank you for checking how to remove an extension cleanly from PostgreSQL databases.

Before removing binary files from disk:
1. Check every database where the extension is installed using `SELECT extname, extversion FROM pg_extension;`.
2. Run `DROP EXTENSION <extension_name>;` in each database where it is enabled.
3. If PostgreSQL reports dependent objects (tables, views, indexes, or functions), inspect those dependencies carefully before deciding whether to run `DROP EXTENSION <extension_name> CASCADE;`, as `CASCADE` permanently drops dependent objects (`{{PUBLIC_UNINSTALL_GUIDE_URL}}`).

---

### UN-03: Removing Extension Files, `shared_preload_libraries` & Windows DLL Lock Errors

Thank you for sharing the file-removal or service-restart error.

On Windows, deleting extension files in the wrong order can cause file-in-use locks or prevent PostgreSQL from starting:
1. If the extension is listed in `shared_preload_libraries` in `postgresql.conf`, remove that entry first.
2. Stop the PostgreSQL Windows service so all loaded extension DLLs are released cleanly.
3. Remove the extension's files from `lib` and `share\extension` (using an elevated terminal if under `Program Files`), following `{{PUBLIC_UNINSTALL_GUIDE_URL}}` and `{{PUBLIC_DOCS_URL}}`.
4. Start the PostgreSQL service again and confirm it starts cleanly.

---

### UN-04: Uninstalling the `pgextwin` CLI Binary, Local Cache & Windows PATH Entries

Thank you for asking how to completely remove the `pgextwin` CLI (`{{CLI_RELEASE_TAG}}`).

- **CLI Executable**: Delete the `pgextwin.exe` binary from the folder where you placed it.
- **Local Cache / Downloads**: Remove any local signed-feed cache or downloaded `.zip` archive directories you created during use (`{{PUBLIC_UNINSTALL_GUIDE_URL}}`).
- **Windows PATH**: If you manually added the CLI folder to your User or System `PATH` environment variable, remove that entry in Windows Environment Variables.

Please note that deleting `pgextwin.exe` does **not** automatically uninstall PostgreSQL extensions that were already copied into your PostgreSQL directory (`{{PUBLIC_DOCS_URL}}`).

---

### UN-05: Verifying Clean Removal & PostgreSQL Service Health After Uninstall

Thank you for confirming you completed the removal steps.

To verify your PostgreSQL instance is clean after uninstalling (baseline `{{RELEASE_DATE}}`):
1. Confirm `SELECT extname FROM pg_extension;` no longer lists the removed extension in any database.
2. Confirm `SELECT name FROM pg_available_extensions;` no longer lists the removed control file.
3. Review the latest PostgreSQL startup log to ensure no missing shared-library warnings remain.

If you are looking for an alternative supported extension, you can browse `{{PUBLIC_CATALOG_SITE_URL}}`.

---

### UN-06: Escalating Stubborn File Locks, Permission Errors or Uninstall Documentation Gaps

If you still encounter Windows file locks, `Access denied` errors, or unclear file lists after following `{{PUBLIC_UNINSTALL_GUIDE_URL}}`:

- **Environment Troubleshooting**: Share your Windows version, PostgreSQL major version, and sanitized error message in GitHub Discussions (`{{DISCUSSIONS_URL}}`).
- **Reproducible CLI / Packaging or Docs Gaps**: Open an issue at `{{PUBLIC_BUILD_ISSUES_URL}}` (for CLI/package removal defects) or `{{PUBLIC_CATALOG_ISSUES_URL}}` (for missing uninstall instructions in documentation).
- **Security Concerns**: Use **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).
