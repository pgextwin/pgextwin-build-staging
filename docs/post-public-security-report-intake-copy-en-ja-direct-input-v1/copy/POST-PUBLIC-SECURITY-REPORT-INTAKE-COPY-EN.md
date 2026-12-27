# Post-Public Security Report Intake Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). All security vulnerability reports are consolidated in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`), non-security questions go to GitHub Discussions (`{{DISCUSSIONS_URL}}`), and initial security acknowledgment is targeted **within 7 days (best effort)**.  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in public or private security intake copy).

---

### SR-01: Private Vulnerability Reporting Intake Welcome & Non-Email Policy

Thank you for helping keep pgextwin safe. If you believe you have discovered a security vulnerability in pgextwin packaging, signing/verification, the CLI (`{{CLI_RELEASE_TAG}}`), the signed catalog feed, or the catalog website (`{{PUBLIC_CATALOG_SITE_URL}}`), please report it privately through **GitHub Private Vulnerability Reporting**:

- **Private Security Reporting Channel**: `{{SECURITY_ADVISORY_URL}}`
- **Security Policy Reference**: `{{PUBLIC_SECURITY_POLICY_URL}}`
- **Initial Response Target**: Within **7 days (best effort)**

Please note:
- We do **not** publish or accept security reports via personal email addresses. All vulnerability reports are handled exclusively through GitHub Private Vulnerability Reporting.
- Please do **not** post potential security vulnerabilities in public Issues or Discussions.
- For general questions, please use GitHub Discussions (`{{DISCUSSIONS_URL}}`), and for non-security bug reports, please use the public Issue trackers (`{{PUBLIC_BUILD_ISSUES_URL}}` or `{{PUBLIC_CATALOG_ISSUES_URL}}`) after checking our documentation (`{{PUBLIC_DOCS_URL}}`).

---

### SR-02: Initial Acknowledgment Copy (Within 7 Days Best Effort)

Thank you for submitting this report privately via GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`).

We have received your report and begun initial review. Our target for initial triage and follow-up is **within 7 days (best effort)**, in line with our published Security Policy (`{{PUBLIC_SECURITY_POLICY_URL}}`).

To keep coordination secure and traceable, please continue all communication within this private GitHub Security Advisory thread rather than via public Issues, Discussions (`{{DISCUSSIONS_URL}}`), or external email. We will follow up here as soon as we complete initial validation or if we need additional reproduction details.

---

### SR-03: Missing Technical Details & Safe Reproduction Request Copy

Thank you again for your private report. To help us reproduce and assess the impact accurately, could you share any of the following details that apply?

- **Affected Component**: CLI (`{{CLI_RELEASE_TAG}}`), specific Windows extension package/DLL, signed feed verification, or catalog site (`{{PUBLIC_CATALOG_SITE_URL}}`)
- **Environment**: Windows version/architecture and PostgreSQL major version
- **Minimal Safe Reproduction Steps**: Commands, configuration, or observed behavior (please omit any real credentials, private keys, or sensitive production data)
- **Verification Artifacts**: Relevant SHA-256 checksums, signature verification output, or error logs (if applicable)

Please reply directly in this private advisory thread (`{{SECURITY_ADVISORY_URL}}`). We will continue investigating on our 7-day best-effort response cadence.

---

### SR-04: Scope Boundary & Upstream Extension Vulnerability Triage Copy

Thank you for bringing this to our attention via GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`).

After initial review, here is how we are triaging the scope:
- **pgextwin Distribution / Build / CLI / Feed Scope**: Issues in our Windows build pipeline, packaging, Authenticode/feed verification, CLI (`{{CLI_RELEASE_TAG}}`), or catalog site (`{{PUBLIC_CATALOG_SITE_URL}}`) are investigated and remediated directly by pgextwin.
- **Upstream PostgreSQL Extension Scope**: If the root cause originates in an upstream extension's source code, we recommend reporting or coordinating with the upstream project's security channel as well. On the pgextwin side, we will track the upstream fix and, where warranted for user safety, evaluate pausing or updating affected Windows binary packages once a patched upstream release is available.

If your report turns out to be a non-security functional issue or general usage question, we may suggest continuing in GitHub Discussions (`{{DISCUSSIONS_URL}}`) or the appropriate public Issue tracker (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`) once we confirm no security impact exists.

---

### SR-05: Accidental Public Disclosure Mitigation & Channel Migration Copy

Thank you for flagging this. Because this report may involve a security vulnerability, we kindly ask that you **do not post further exploit details, proof-of-concept payloads, or sensitive logs publicly** in this thread.

To protect users while we investigate:
1. Please resubmit the details privately using **GitHub Private Vulnerability Reporting**: `{{SECURITY_ADVISORY_URL}}`
2. We have minimized or closed this public thread to avoid exposing actionable details prematurely.
3. Once submitted privately, we will acknowledge and triage your report **within 7 days (best effort)** in accordance with our Security Policy (`{{PUBLIC_SECURITY_POLICY_URL}}`).

Please note that we do not use personal email addresses for security intake; GitHub Private Vulnerability Reporting is our sole private channel. For non-security questions, GitHub Discussions (`{{DISCUSSIONS_URL}}`) remains open.

---

### SR-06: Remediation, Coordinated Disclosure & Security Advisory Closure Copy

Thank you for your responsible disclosure and cooperation throughout the investigation.

We have completed remediation for this issue:
- **Resolved Component / Release**: `{{CLI_RELEASE_TAG}}` (and/or updated catalog documentation at `{{PUBLIC_DOCS_URL}}`)
- **Launch / Effective Baseline Reference**: `{{RELEASE_DATE}}`
- **Security Policy & Advisories**: `{{PUBLIC_SECURITY_POLICY_URL}}` / `{{SECURITY_ADVISORY_URL}}`

Where urgent user protection is required (such as revoking or replacing a compromised or vulnerable artifact), pgextwin may apply an expedited security exception ahead of standard deprecation windows.

Before we publish or finalize this GitHub Security Advisory, please let us know in this thread whether you would like to be credited by your GitHub handle or remain anonymous. If you have any follow-up questions about the fix, feel free to reply here; for general post-release feedback unrelated to security, please use GitHub Discussions (`{{DISCUSSIONS_URL}}`).
