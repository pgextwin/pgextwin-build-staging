# Post-Public Update / Upgrade Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). Update and upgrade questions are consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), reproducible upgrade defects in public Issues (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`), and security-related concerns in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in update/upgrade inquiry copy).

---

### UU-01: Update / Upgrade Channel Routing & Pre-Check Prompt

Thank you for reaching out about updating or upgrading pgextwin packages or the CLI.

We do **not** publish or accept support requests via personal email addresses. To help us give you an accurate answer in GitHub Discussions (`{{DISCUSSIONS_URL}}`) — or in `{{PUBLIC_BUILD_ISSUES_URL}}` for a reproducible upgrade defect — please share:

- **Current & Target Versions**: Installed extension version, target version on `{{PUBLIC_CATALOG_SITE_URL}}`, and CLI version (`{{CLI_RELEASE_TAG}}`)
- **PostgreSQL & Windows Environment**: Current and target PostgreSQL major version on Windows x64
- **Observed Behavior**: Exact command or SQL (`ALTER EXTENSION ... UPDATE`) output, with credentials and private hostnames redacted
- **Reference Guide**: `{{PUBLIC_UPGRADE_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

If your inquiry involves a security vulnerability or compromised artifact, please report it privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### UU-02: Extension Minor / Patch Update & `ALTER EXTENSION ... UPDATE` Guidance Copy

Thank you for checking the extension update workflow. On Windows, updating an installed PostgreSQL extension generally requires two steps after taking a database backup:

1. **Replace Binary & SQL Files**: Download, verify, and install the newer package using the CLI (`{{CLI_RELEASE_TAG}}`). If the existing extension DLL is currently loaded by PostgreSQL, stop the PostgreSQL service briefly before replacing files, then restart it.
2. **Apply Database Upgrade Script**: In each database where the extension is installed, run `ALTER EXTENSION <extension_name> UPDATE;` (or specify `TO '<target_version>'` as documented by the upstream extension) to apply any SQL-level schema migrations.

Please check `{{PUBLIC_UPGRADE_GUIDE_URL}}` and the extension's page on `{{PUBLIC_CATALOG_SITE_URL}}` for extension-specific notes.

---

### UU-03: PostgreSQL Major Version Upgrade (`pg_upgrade`) & Extension Binary Compatibility Copy

Thank you for asking about upgrading PostgreSQL across major versions.

Because Windows x64 PostgreSQL extension DLLs are compiled against a specific PostgreSQL major version:
- **Install Matching Target Binaries First**: Before running `pg_upgrade`, install the extension binaries built for your **new** PostgreSQL major version into the new PostgreSQL installation directory (`{{PUBLIC_CATALOG_SITE_URL}}`).
- **Verify Extension Support Matrix**: Confirm that every extension used by your databases is available for the target PostgreSQL major version on `{{PUBLIC_CATALOG_SITE_URL}}` and test the upgrade in a staging environment before touching production.
- **Follow Upstream `pg_upgrade` Notes**: Some extensions require running `ALTER EXTENSION ... UPDATE` or recreating specific objects before or after `pg_upgrade`; review both the upstream extension release notes and `{{PUBLIC_UPGRADE_GUIDE_URL}}`.

---

### UU-04: CLI 1.0 Self-Update & Signed Catalog Feed Refresh Inquiry Copy

Thank you for asking about updating the pgextwin CLI (`{{CLI_RELEASE_TAG}}`) and refreshing the catalog feed.

- **Updating the CLI Binary**: Download the newer official Windows release, verify its SHA-256 checksum and Authenticode signature using the steps in `{{PUBLIC_DOCS_URL}}`, and replace your existing CLI executable.
- **Refreshing the Signed Feed**: Run the CLI's list/refresh flow so the latest signed catalog feed is fetched and verified against the live release catalog (`{{PUBLIC_CATALOG_SITE_URL}}`).

If a newly published release does not appear or feed verification fails after retrying, please report the exact sanitized CLI output in `{{PUBLIC_BUILD_ISSUES_URL}}` (or `{{PUBLIC_CATALOG_ISSUES_URL}}` for catalog page discrepancies).

---

### UU-05: Deprecation Notice Window, Breaking Changes & Safe Rollback / Pinning Copy

Thank you for asking about lifecycle stability and rollback options.

- **Deprecation Notice Policy**: Following launch baseline `{{RELEASE_DATE}}`, pgextwin aims to provide a standard 90-day advance notice for planned deprecations, with an exception for urgent security fixes where immediate action is necessary to protect users (`{{PUBLIC_UPGRADE_GUIDE_URL}}`).
- **Safe Rollback & Pinning**: Because `ALTER EXTENSION ... UPDATE` can modify database catalog objects in ways that are not automatically reversible, always take a full backup before upgrading. If you need to pin a specific verified package version for repeatable deployments, keep the verified archive and check `{{PUBLIC_CATALOG_SITE_URL}}` and `{{PUBLIC_DOCS_URL}}` for versioned download instructions.

---

### UU-06: Upstream Release Lag & New Extension Version Availability Inquiry Copy

Thank you for asking when a newly released upstream extension version will be available on pgextwin.

After an upstream project tags a new release, pgextwin builds, tests, verifies, and signs the Windows x64 binaries for supported PostgreSQL major versions before publishing them to the catalog (`{{PUBLIC_CATALOG_SITE_URL}}`).

- To check currently available versions, please view the extension's catalog page on `{{PUBLIC_CATALOG_SITE_URL}}`.
- To request prioritization or share Windows build compatibility notes for a newer upstream version, please start a thread in GitHub Discussions (`{{DISCUSSIONS_URL}}`).
- If an already-published upgrade package has a missing migration script or packaging error, please report it in `{{PUBLIC_BUILD_ISSUES_URL}}`.
