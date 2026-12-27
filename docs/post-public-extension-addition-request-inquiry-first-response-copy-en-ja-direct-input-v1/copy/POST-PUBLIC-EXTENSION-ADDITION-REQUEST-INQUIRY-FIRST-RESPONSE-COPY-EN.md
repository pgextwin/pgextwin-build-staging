# Post-Public Extension Addition Request Inquiry First-Response Copy (EN)

> Direct-input first-response copy for post-public PostgreSQL extension addition requests.  
> Unconfirmed live values remain placeholder tokens (`null` in manifest) until formal release confirmation.  
> Release Date: `{{RELEASE_DATE}}` | GA ID: `{{GA_ID}}` | CLI Release Tag: `{{CLI_RELEASE_TAG}}`

---

## EX-01: Initial Acknowledgment & Public Triage Intake

Thank you for suggesting a PostgreSQL extension for pgextwin.

We track new extension requests publicly through GitHub Discussions (`{{DISCUSSIONS_URL}}`) and the public catalog issue tracker (`{{PUBLIC_CATALOG_ISSUES_URL}}`). Every candidate is evaluated against Windows x64 buildability, upstream open-source redistribution eligibility, and ongoing maintenance feasibility.

Because each extension requires build verification and policy review before any inclusion decision is made, we cannot promise guaranteed inclusion or a specific delivery timeline at initial intake. Please review our extension request guide (`{{PUBLIC_EXTENSION_REQUEST_GUIDE_URL}}`) and share the details below so we can triage your request accurately.

---

## EX-02: Required Upstream & Build Information Checklist

To help us evaluate your extension request without unnecessary back-and-forth, please provide:

1. **Extension name and upstream repository URL** (including the latest stable release tag or version you need).
2. **Upstream license** (SPDX identifier and direct link to the upstream `LICENSE` or `COPYING` file).
3. **Target PostgreSQL major versions** on Windows x64 where you intend to use the extension.
4. **Build system and native dependencies** (for example, PGXS, CMake, Meson, Cargo/pgrx, or external C/C++ libraries) and whether an official Windows build or MSVC support already exists upstream.
5. **Catalog check result**: Confirm whether the extension is already listed on the public catalog site (`{{PUBLIC_CATALOG_SITE_URL}}`) or documented in the public docs (`{{PUBLIC_DOCS_URL}}`).

---

## EX-03: Already-Listed vs. Non-Included / Pending Upstream Review Triage

Before opening a new build task, we check three states:

- **Already published in the catalog**: If the extension already appears on `{{PUBLIC_CATALOG_SITE_URL}}`, please share the exact PostgreSQL major version or CLI release tag (`{{CLI_RELEASE_TAG}}`) you tested so we can treat it as a compatibility or version-coverage inquiry rather than a brand-new addition.
- **Tracked as non-included**: Some extensions are intentionally documented as non-included due to platform-specific dependencies, incompatible licenses, or unresolved Windows build constraints.
- **Pending upstream review or outreach**: Where upstream confirmation or maintainer alignment is required, that status is managed separately and never assumed or rushed. We do not claim upstream endorsement or approval unless it has been explicitly confirmed.

---

## EX-04: License, Redistribution & Security Gate Notice

pgextwin distributes prebuilt Windows x64 binaries only when upstream licensing clearly permits binary redistribution and builds can be reproduced and verified cleanly.

- **License or redistribution questions**: If an extension uses a dual license, copyleft terms, or non-standard notices, we review those terms before any packaging work begins.
- **Security vulnerabilities**: If your inquiry involves a suspected vulnerability in an extension, package, or pgextwin component, please do **not** post exploit details publicly. Report it through GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`). We aim to provide an initial security response within **7 days (best effort)**.
- **No personal email channel**: We do not accept requests via personal email. Please use only the official GitHub channels listed above.

---

## EX-05: Prioritization, Roadmap & Out-of-Scope Boundary

pgextwin focuses on prebuilt Windows x64 binaries for PostgreSQL extensions and the accompanying catalog and CLI (`{{CLI_RELEASE_TAG}}`).

- **Extension build/packaging issues** belong in the public build issue tracker (`{{PUBLIC_BUILD_ISSUES_URL}}`).
- **Catalog metadata or new extension suggestions** belong in `{{PUBLIC_CATALOG_ISSUES_URL}}` or `{{DISCUSSIONS_URL}}`.
- **Out-of-scope requests**: Feature changes inside an upstream extension itself, upstream bug fixes, or non-Windows platforms should be reported directly to the upstream project. General CLI or website feature requests (rather than adding a new PostgreSQL extension) are triaged separately as feature requests.

---

## EX-06: Next Steps & Public Status Tracking

Once your request includes the checklist details above, we will label and track it publicly in `{{PUBLIC_CATALOG_ISSUES_URL}}` or `{{DISCUSSIONS_URL}}`.

- Please subscribe to the thread to follow triage updates rather than opening duplicate requests.
- Do not include private credentials, internal hostnames, or personal contact details in public threads.
- Formal catalog inclusion occurs only after build verification, license review, and explicit maintainer approval following release (`{{RELEASE_DATE}}`, GA `{{GA_ID}}`).
