# Post-Public Enterprise Procurement / Security Review Inquiry First-Response Copy (EN)

> Status: Staging draft direct-input copy (placeholder tokens remain unpopulated until formal public release verification).

## EP-01: Initial Acknowledgment & Open-Source Distribution Model

Thank you for contacting pgextwin regarding enterprise procurement, vendor onboarding, or internal security evaluation. Starting with GA release {{GA_ID}} (release date: {{RELEASE_DATE}}), pgextwin is maintained as a free, public open-source distribution project providing Windows builds of PostgreSQL extensions, signed catalog metadata ({{PUBLIC_CATALOG_SITE_URL}}), and the pgextwin CLI ({{CLI_RELEASE_TAG}}). Please review our published Enterprise Procurement overview at {{PUBLIC_PROCUREMENT_GUIDE_URL}} once live.

## EP-02: No Commercial Vendor Registration, Billing or Custom SLA

Because pgextwin is a community open-source project rather than a commercial software vendor, we do not complete paid vendor-portal registrations, issue quotes or invoices, sign custom Master Services Agreements (MSAs), NDAs, or Data Processing Agreements (DPAs), or offer contractual SLAs. Similarly, we do not fill out bespoke private security questionnaires or claim third-party certifications (such as SOC 2 or ISO 27001) that the project does not hold.

## EP-03: Public Security, Verification & Provenance Evidence for Internal Review

Organizations evaluating pgextwin for internal adoption can inspect our publicly verifiable materials directly:

- Public documentation portal and architecture references: {{PUBLIC_DOCS_URL}}
- Enterprise procurement and internal review guidance: {{PUBLIC_PROCUREMENT_GUIDE_URL}}
- Public Security Policy and verification workflow: {{PUBLIC_SECURITY_POLICY_URL}}
- Signed release artifacts, checksums, and catalog metadata for {{GA_ID}} / {{CLI_RELEASE_TAG}}: {{PUBLIC_CATALOG_SITE_URL}}

All binaries and catalog feeds are intended to be verified independently by your internal security team before deployment.

## EP-04: Required Information Checklist for Public Review Clarifications

If your security or procurement team has a factual technical question not already covered in our public docs, please share in a public GitHub thread:

1. The specific technical topic (for example: artifact signature verification, offline/air-gapped staging, or license notice locations).
2. The target PostgreSQL major version and pgextwin release or CLI tag ({{GA_ID}} / {{CLI_RELEASE_TAG}}).
3. Links to the relevant public documentation sections you have already reviewed.

Please do not post confidential internal policies, private vendor-portal credentials, or personal contact details in public threads.

## EP-05: No Personal Email, Official GitHub Channels & Security Reporting Boundary

pgextwin does not publish or accept inquiries via personal email addresses. Please use our official GitHub channels so factual clarifications benefit all organizations equally:

- General procurement & architecture Q&A: {{DISCUSSIONS_URL}}
- Build, CLI, and artifact verification issues: {{PUBLIC_BUILD_ISSUES_URL}}
- Public Security Policy: {{PUBLIC_SECURITY_POLICY_URL}}

If your security review uncovers a potential vulnerability or artifact integrity concern, please report it confidentially via GitHub Private Vulnerability Reporting at {{SECURITY_ADVISORY_URL}} (initial response target: within 7 days on a best-effort basis).

## EP-06: Follow-Up Flow, Self-Assessment Scope & Post-Release Availability

Questions posted in GitHub Discussions ({{DISCUSSIONS_URL}}) are answered publicly on a best-effort basis, and missing documentation details may be incorporated into {{PUBLIC_DOCS_URL}} or {{PUBLIC_PROCUREMENT_GUIDE_URL}}. Final compliance and risk acceptance remain the responsibility of the adopting organization. Live links and published release references apply starting on {{RELEASE_DATE}}.
