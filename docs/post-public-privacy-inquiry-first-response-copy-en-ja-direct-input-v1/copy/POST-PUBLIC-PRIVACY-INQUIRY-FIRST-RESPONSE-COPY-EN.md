# Post-Public Privacy Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens until Phase B cutover, official launch (`{{RELEASE_DATE}}`), and W5 SEO activation (`{{GA_ID}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). General privacy questions are consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), factual disclosure corrections in public Issues (`{{PUBLIC_CATALOG_ISSUES_URL}}` / `{{PUBLIC_BUILD_ISSUES_URL}}`), and security or credential-exposure concerns in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### PR-01: Privacy Inquiry Channel Routing & Non-Email Intake Policy

Thank you for reaching out regarding privacy and data handling for pgextwin.

We do **not** publish or accept inquiries via personal email addresses. Please use the appropriate GitHub channel so we can respond accurately while keeping handling transparent:

- **Privacy Policy Reference**: `{{PUBLIC_PRIVACY_POLICY_URL}}` (full documentation: `{{PUBLIC_DOCS_URL}}`)
- **General Privacy Questions**: GitHub Discussions (`{{DISCUSSIONS_URL}}`)
- **Privacy Disclosure Corrections or Public Thread Cleanup Requests**: `{{PUBLIC_CATALOG_ISSUES_URL}}` or `{{PUBLIC_BUILD_ISSUES_URL}}`
- **Security Vulnerabilities or Sensitive Credential Exposure**: GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort)

---

### PR-02: Catalog Website Analytics, Cookies & Hosting (GitHub Pages / GA4) Inquiry Copy

Thank you for asking about analytics, cookies, and hosting on the pgextwin catalog website (`{{PUBLIC_CATALOG_SITE_URL}}`).

- **Static Site Hosting**: The catalog site is served as a static website on GitHub Pages. Standard web server/network logs are processed by GitHub under GitHub's own Privacy Statement.
- **Aggregated Site Analytics**: Our published Privacy Policy (`{{PUBLIC_PRIVACY_POLICY_URL}}`) documents whether aggregated traffic analytics (Google Analytics 4, measurement ID `{{GA_ID}}` when enabled in the post-launch SEO phase) is active on the catalog site, along with how visitors can opt out via browser settings or standard content blockers.
- **No User Accounts**: The catalog site does not require registration, login, or personal profile submission to browse extensions or documentation (`{{PUBLIC_DOCS_URL}}`).

If you notice any discrepancy between the live site behavior and `{{PUBLIC_PRIVACY_POLICY_URL}}`, please report it via `{{PUBLIC_CATALOG_ISSUES_URL}}`.

---

### PR-03: CLI 1.0 & Extension Download Telemetry / Network Behavior Inquiry Copy

Thank you for checking the network and telemetry behavior of the pgextwin CLI (`{{CLI_RELEASE_TAG}}`).

- **No Account or Personal Profile Telemetry**: The pgextwin CLI does not require login or send personal user profiles. Its network requests are limited to fetching the signed catalog feed and official release archives over HTTPS to verify and install selected PostgreSQL extensions.
- **Standard Transport Metadata**: As with any HTTPS download hosted on GitHub Releases / GitHub Pages, standard transport metadata (such as IP address and request headers) is handled by GitHub's infrastructure according to GitHub's Privacy Statement.

For full technical details, please review our documentation (`{{PUBLIC_DOCS_URL}}`) and Privacy Policy (`{{PUBLIC_PRIVACY_POLICY_URL}}`).

---

### PR-04: GitHub Public Threads, Issues & Discussions Personal Data Handling Copy

Thank you for your question about information shared in GitHub Issues and Discussions.

Please keep in mind that posts made in public GitHub Discussions (`{{DISCUSSIONS_URL}}`) or public Issue trackers (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`) are publicly visible and governed by GitHub's Terms of Service and Privacy Statement.

When asking questions or sharing diagnostic logs, please remove any personal contact details, internal hostnames, private keys, tokens, or sensitive database contents before posting. If a report involves a security vulnerability or sensitive data exposure, please use GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`) instead.

---

### PR-05: Accidental Personal Data Exposure in Public Thread & Removal/Redaction Request Copy

Thank you for alerting us right away.

If personal information or sensitive environment details were accidentally included in a public Issue or Discussion comment:
1. You can edit or delete your own comment immediately using GitHub's built-in comment controls.
2. If you need maintainer assistance to minimize/hide a comment or close the thread, please note the specific comment link in `{{PUBLIC_CATALOG_ISSUES_URL}}` or `{{PUBLIC_BUILD_ISSUES_URL}}` (without repeating the sensitive data).
3. If credentials, secrets, or exploitable security details were exposed, please rotate those credentials immediately and notify us privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

Note that GitHub retains edit history according to GitHub's platform rules; for platform-level removal requests, please also refer to GitHub Support.

---

### PR-06: Data Subject Access / Deletion Scope & Third-Party Processor Boundary Copy

Thank you for your privacy request regarding access, correction, or deletion of personal information.

To clarify the operational boundary (effective from launch baseline `{{RELEASE_DATE}}`, as documented in `{{PUBLIC_PRIVACY_POLICY_URL}}`):
- **No pgextwin User Database**: pgextwin does not operate user accounts, mailing lists, or a private database storing visitor personal data.
- **Third-Party Platform Controls**: Account data, access logs, or analytics data handled by GitHub (Pages, Releases, Issues, Discussions) or external analytics providers (such as GA4 `{{GA_ID}}`, if enabled) are controlled through those providers' own privacy settings and support processes.
- **Repository Content Corrections**: If your request concerns publicly displayed text maintained by pgextwin on `{{PUBLIC_CATALOG_SITE_URL}}` or `{{PUBLIC_DOCS_URL}}` (for example, correcting a factual contributor or attribution entry), please submit a concise request via `{{PUBLIC_CATALOG_ISSUES_URL}}` or `{{DISCUSSIONS_URL}}` so we can review and update the repository record promptly.
