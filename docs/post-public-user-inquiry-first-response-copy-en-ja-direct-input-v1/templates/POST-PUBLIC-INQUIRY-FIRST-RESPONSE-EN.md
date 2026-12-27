# Post-Public Launch User Inquiry First-Response Templates (EN)

- **Scope**: Polite, clear English first-response templates (`IQ-01` .. `IQ-08`) for public inquiries on GitHub Discussions / Issues after formal public launch.
- **Grounded Facts Only**: Windows x64, PostgreSQL 15–19, 63 extensions / 296 combinations, NOTICE 83/83, CLI 1.0 (`list`, `download`, `verify`, `install`), 29 non-included extensions on a dedicated page, personal email undisclosed (`mailto:` 0; GitHub Discussions & Private Vulnerability Reporting only), 7-day best-effort security initial response, 90-day deprecation notice (with security emergency exception).
- **Progress**: Inquiry first-response copy direct input **`0/1 -> 1/1` ready**; live response **`0/1`**, live announcement **`0/1`**, SEO **`0/6`**, upstream approval **`0/79`**, and upstream send **`0/79`** remain unchanged.

---

### IQ-01: General Usage & Installation Question
Hi `{{REPORTER_HANDLE}}`,

Thank you for reaching out about pgextwin. We currently provide Windows x64 binary builds for PostgreSQL 15–19 (63 extensions, 296 combinations) along with the `pgextwin` CLI 1.0 (`list`, `download`, `verify`, `install`).

You can browse available extensions at `{{PUBLIC_CATALOG_SITE_URL}}` and follow the installation guide at `{{PUBLIC_DOCS_URL}}`. If you run into a specific step that isn't clear, feel free to share your PostgreSQL version and the command you ran here on `{{INQUIRY_THREAD_URL}}`.

---

### IQ-02: Non-Included Extension Inquiry / Inclusion Request
Hi `{{REPORTER_HANDLE}}`,

Thank you for asking about this extension. Extensions that are currently not included in pgextwin (29 extensions) are documented with their public status and official upstream links at `{{PUBLIC_NON_INCLUDED_PAGE_URL}}`.

We review inclusion requests carefully based on Windows x64 buildability, licensing, and upstream permissions, so we cannot promise a specific timeline. Thank you for sharing your use case on `{{DISCUSSIONS_URL}}`.

---

### IQ-03: CLI 1.0 Error & Exit Code First Response
Hi `{{REPORTER_HANDLE}}`,

Thank you for reporting this CLI issue. To help us investigate accurately, could you share the following details (with any private paths or tokens removed)?

1. CLI version / release tag (`{{CLI_RELEASE_TAG}}`)
2. Exact command executed (`list`, `download`, `verify`, or `install`)
3. Exit code (`0`–`6` or `130`) and the `stderr` output
4. Windows x64 version and PostgreSQL version (15–19)

We will follow up on `{{INQUIRY_THREAD_URL}}` once we review the details.

---

### IQ-04: Security Vulnerability Report Routing
Hi `{{REPORTER_HANDLE}}`,

Thank you for raising a potential security concern. Please do not post exploit details or sensitive information in public issues or discussions.

Instead, please report security issues confidentially through GitHub Private Vulnerability Reporting at `{{SECURITY_ADVISORY_URL}}` (we do not publish personal email addresses). We aim to provide an initial response within 7 days on a best-effort basis.

---

### IQ-05: License, NOTICE & Upstream Attribution Inquiry
Hi `{{REPORTER_HANDLE}}`,

Thank you for checking on licensing and attribution. pgextwin includes full third-party license and NOTICE attributions (83/83 closed for the published binary set) and links back to each official upstream project.

If you are an upstream maintainer or notice any attribution wording or link that should be updated or removed, please let us know the exact details on `{{INQUIRY_THREAD_URL}}` so the project owner can review and address it promptly.

---

### IQ-06: Unsupported PostgreSQL Version / Platform Scope Inquiry
Hi `{{REPORTER_HANDLE}}`,

Thank you for your question. pgextwin currently targets **Windows x64** and **PostgreSQL 15–19**. Other operating systems, architectures, or PostgreSQL versions outside that range are not currently supported, and we do not publish unconfirmed release dates for future scope changes.

We appreciate your feedback on `{{DISCUSSIONS_URL}}`.

---

### IQ-07: Deprecation & Support Policy Inquiry
Hi `{{REPORTER_HANDLE}}`,

Thank you for asking about our support lifecycle. Under our published policy at `{{PUBLIC_DOCS_URL}}`, planned deprecations are announced at least **90 days** in advance, with exceptions only for urgent security issues.

Please let us know on `{{INQUIRY_THREAD_URL}}` if you have any questions about a specific extension or PostgreSQL version.

---

### IQ-08: Bug, Broken Link or Checksum Discrepancy First Acknowledgement
Hi `{{REPORTER_HANDLE}}`,

Thank you for flagging this issue. We take documentation accuracy and package integrity seriously and are looking into it now.

If you haven't already, please share the exact page URL (`{{PUBLIC_CATALOG_SITE_URL}}` / `{{PUBLIC_DOCS_URL}}`) or release tag (`{{CLI_RELEASE_TAG}}`) and what you observed so we can verify and update you on `{{INQUIRY_THREAD_URL}}`.

---

## Unconfirmed `null` Tokens Maintained in These Templates (8 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{REPORTER_HANDLE}}` | `null` | Public GitHub handle of the user asking the question. |
| `{{PUBLIC_CATALOG_SITE_URL}}` | `null` | Confirmed live public catalog website URL after Phase B cutover. |
| `{{PUBLIC_NON_INCLUDED_PAGE_URL}}` | `null` | Confirmed live URL of the dedicated non-included 29 extensions page. |
| `{{PUBLIC_DOCS_URL}}` | `null` | Confirmed live URL of the published EN or JA documentation index. |
| `{{DISCUSSIONS_URL}}` | `null` | Confirmed live GitHub Discussions URL after Phase B enablement. |
| `{{SECURITY_ADVISORY_URL}}` | `null` | Confirmed live GitHub Private Vulnerability Reporting URL. |
| `{{CLI_RELEASE_TAG}}` | `null` | Confirmed live CLI 1.0 GitHub Release tag. |
| `{{INQUIRY_THREAD_URL}}` | `null` | Public URL of the active Discussion or Issue thread. |
