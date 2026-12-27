# Post-Public Rollback Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens with resolution conditions until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). Rollback and uninstall guidance is consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), regression reports that forced a rollback in public Issues (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`), and security-driven emergency concerns in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in rollback inquiry copy).

---

### RO-01: Rollback Inquiry Channel Routing & Backup-First Safety Prompt

Thank you for reaching out about rolling back a pgextwin extension package or CLI update.

**Before making further changes, please confirm you have a current, verified database backup.** We do **not** publish or accept support requests via personal email addresses. To help us guide you safely in GitHub Discussions (`{{DISCUSSIONS_URL}}`) — or to track a regression in `{{PUBLIC_BUILD_ISSUES_URL}}` — please share:

- **Previous & New Versions**: Extension name on `{{PUBLIC_CATALOG_SITE_URL}}`, previous working version, updated version, and CLI version (`{{CLI_RELEASE_TAG}}`)
- **State of Database Schema**: Whether `ALTER EXTENSION ... UPDATE` was already executed
- **Environment**: Windows x64 version and PostgreSQL major version (with credentials and private hostnames redacted)
- **Reference Guide**: `{{PUBLIC_UPGRADE_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

If the rollback was triggered by a suspected security vulnerability, please report privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### RO-02: Rolling Back Extension Binary Files After a Failed Update (Before `ALTER EXTENSION`)

Thank you for confirming that `ALTER EXTENSION ... UPDATE` has not been applied yet.

When only the Windows binary/SQL files were replaced:
1. Stop the PostgreSQL Windows service so any loaded DLLs are released cleanly.
2. Restore your previously verified archive files into `lib` and `share\extension` (re-verifying SHA-256 and Authenticode signature per `{{PUBLIC_UPGRADE_GUIDE_URL}}`).
3. Start the PostgreSQL service and verify `SELECT extname, extversion FROM pg_extension;` returns the expected prior state.

---

### RO-03: Database-Level Rollback After `ALTER EXTENSION ... UPDATE` (Backup Restore vs. Downgrade Script)

Thank you for letting us know `ALTER EXTENSION ... UPDATE` has already run.

Most upstream PostgreSQL extensions do **not** ship reverse/downgrade SQL scripts because schema or internal data-format changes may not be safely reversible in place:
- **Recommended Safe Path**: Restore your pre-upgrade database backup (or point-in-time recovery snapshot) onto an instance running the matching previous extension binary version (`{{PUBLIC_UPGRADE_GUIDE_URL}}`).
- **Avoid Mixing Versions**: Do not leave older DLL files paired with an already-upgraded extension catalog version in PostgreSQL, as this can cause runtime crashes or load errors (`{{PUBLIC_CATALOG_SITE_URL}}`).

---

### RO-04: Removing an Extension (`DROP EXTENSION` & `shared_preload_libraries` Cleanup)

Thank you for asking how to cleanly uninstall an extension when reverting an adoption.

To remove an extension cleanly on Windows:
1. In each database using the extension, inspect dependent objects first, then run `DROP EXTENSION <extension_name>;` (use `CASCADE` only after confirming you intend to drop dependent objects).
2. If the extension was added to `shared_preload_libraries` in `postgresql.conf`, remove that entry and restart the PostgreSQL service.
3. With the library unloaded (or the PostgreSQL service stopped), remove the extension's files from `lib` and `share\extension` following `{{PUBLIC_UPGRADE_GUIDE_URL}}` and `{{PUBLIC_DOCS_URL}}`.

---

### RO-05: Rolling Back the `pgextwin` CLI Binary & Pinning a Known-Good Version

Thank you for asking about reverting the `pgextwin` CLI (`{{CLI_RELEASE_TAG}}`) or pinning a known-good version.

- **Reverting the CLI**: Replace the executable with your previously verified official CLI binary after confirming its SHA-256 checksum and Authenticode signature (`{{PUBLIC_DOCS_URL}}`).
- **Deterministic Version Pinning**: For repeatable enterprise deployments (baseline `{{RELEASE_DATE}}`), keep verified extension archives and checksum records in your internal artifact store and follow the version-pinning steps in `{{PUBLIC_UPGRADE_GUIDE_URL}}` and `{{PUBLIC_CATALOG_SITE_URL}}`.

---

### RO-06: Reporting the Regression That Triggered a Rollback

We are sorry you had to roll back. Once your environment is stable again, sharing what went wrong helps us prevent the same regression for other Windows PostgreSQL users:

- **Reproducible Packaging / Runtime Regression**: Please open a public Issue at `{{PUBLIC_BUILD_ISSUES_URL}}` (or `{{PUBLIC_CATALOG_ISSUES_URL}}` for catalog metadata errors) with the previous working version, the failing version, PostgreSQL major version, and sanitized error output.
- **Security-Related Cause**: Please report privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).
