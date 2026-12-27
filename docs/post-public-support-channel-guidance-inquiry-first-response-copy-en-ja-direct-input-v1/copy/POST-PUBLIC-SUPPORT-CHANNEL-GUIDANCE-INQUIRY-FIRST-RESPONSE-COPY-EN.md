# Post-Public Support Channel Guidance Inquiry First-Response Copy (EN)

> Direct-input first-response copy for post-public support channel guidance inquiries.  
> Unconfirmed live values remain placeholder tokens (`null` in manifest) until formal release confirmation.  
> Release Date: `{{RELEASE_DATE}}` | GA ID: `{{GA_ID}}` | CLI Release Tag: `{{CLI_RELEASE_TAG}}`

---

## SC-01: Official Support Channel Overview & Routing Matrix

Thank you for reaching out to pgextwin. To help your question or report reach the right triage queue quickly, please use the official GitHub channel that matches your topic (also summarized in `{{PUBLIC_SUPPORT_GUIDE_URL}}`):

- **General questions, setup help, and ideas**: GitHub Discussions (`{{DISCUSSIONS_URL}}`)
- **Extension binary build, packaging, or installation defects**: Public Build Issues (`{{PUBLIC_BUILD_ISSUES_URL}}`)
- **Catalog site, feed metadata, documentation errors, or extension addition requests**: Public Catalog Issues (`{{PUBLIC_CATALOG_ISSUES_URL}}`)
- **Suspected security vulnerabilities**: GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`)

---

## SC-02: Why Personal Email & Private DMs Are Not Used

pgextwin does not disclose personal email addresses and does not handle support inquiries via personal email or private direct messages.

Keeping non-security support in public GitHub Discussions and Issues ensures that troubleshooting steps, compatibility notes, and resolutions remain searchable and transparent for all Windows PostgreSQL users.

---

## SC-03: Security Vulnerability Channel & Response Policy

If your inquiry involves a suspected security vulnerability in a packaged extension, signature verification, catalog feed, or the CLI (`{{CLI_RELEASE_TAG}}`), please do **not** post exploit details in public Issues or Discussions.

Report it exclusively through GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`). We aim to provide an initial security response within **7 days (best effort)**.

---

## SC-04: What to Prepare Before Posting to a Support Channel

Before opening a new thread, please check the public documentation (`{{PUBLIC_DOCS_URL}}`) and catalog site (`{{PUBLIC_CATALOG_SITE_URL}}`) to see if the topic is already covered. When posting, including the following details speeds up first response:

1. **pgextwin CLI release tag** (`{{CLI_RELEASE_TAG}}`) and target extension name/version.
2. **Windows version/architecture** (x64) and **PostgreSQL major version**.
3. **Exact command and error output** (with passwords, tokens, internal hostnames, and personal details redacted).

---

## SC-05: Community Best-Effort Support Scope & Upstream Boundary

pgextwin is an open-source project maintained on a **best-effort** basis. We do not offer commercial SLA contracts, guaranteed response times for general inquiries, or phone/chat hotlines.

- **pgextwin scope**: Prebuilt Windows x64 binaries, catalog metadata, feed verification, and CLI tooling.
- **Upstream scope**: Issues inside PostgreSQL core or an individual extension's SQL/internal logic should be reported directly to the corresponding upstream project.

---

## SC-06: Next Steps & Following Public Updates

Please open your inquiry in the single best-matching official channel above (`{{DISCUSSIONS_URL}}`, `{{PUBLIC_BUILD_ISSUES_URL}}`, or `{{PUBLIC_CATALOG_ISSUES_URL}}`) and subscribe to the thread for updates rather than cross-posting duplicates.

Official support channels and documentation links become active upon formal public release (`{{RELEASE_DATE}}`, GA `{{GA_ID}}`).
