# Extension Adoption Case-Study Interview & Testimonial Consent Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

Real-world adoption stories help Windows PostgreSQL teams understand how `pgextwin` fits into production staging, offline verification, and multi-version upgrade workflows. This guide defines a clear, respectful process for conducting case-study interviews, collecting written publication consent, and keeping technical claims strictly accurate.

## 2. Eligibility and Grounded Technical Scope

Any individual operator, engineering team, or organization using `pgextwin` may submit an adoption story through the designated project channel (`{{CASE_STUDY_SUBMISSION_CHANNEL}}`). To keep public case studies accurate and trustworthy:

- Describe actual workflows built on the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`, and `pgextwin.catalog.feed/v1`).
- Clearly distinguish between what `pgextwin` performs (non-invasive package staging and offline directory verification) and what your internal tooling performs (PostgreSQL installation, extension activation, or database migrations).
- Avoid publishing unverified benchmark claims, internal credentials, or private server hostnames.

## 3. Core Interview Questions

During a written or live interview, focus on concrete operational context:

1. **Environment profile**: Which Windows edition, PostgreSQL major versions (`15`–`19`), and architectures (`x64` or `x86`) does your team stage for?
2. **Previous pain points**: What manual download, verification, or offline-transfer challenges prompted adopting `pgextwin`?
3. **Staging workflow**: How do you combine `pgextwin list --json`, `pgextwin download` (single package or `--all` with explicit `--origin` and `--arch`), and `pgextwin verify DIR --json` in your change process?
4. **Operational impact**: How did self-contained `--output DIR` staging directories, completion receipts, and signed feed proofs simplify audits or handoffs?

## 4. Written Consent and Attribution Levels

No organization name, logo, individual name, or direct quote is published without explicit written approval from an authorized representative (`{{CONSENT_RECORD_SYSTEM}}`). Contributors may select one of three attribution levels:

- **Full attribution**: Organization name, approved logo, contributor name/role, and approved quotes.
- **Role-only attribution**: Organization name and team role without personal names.
- **Anonymous profile**: Industry sector and operational pattern only, with all identifying details removed.

## 5. Technical Review and Pre-Publication Sign-Off

Before publishing on `{{SITE_BASE_URL}}`:

1. Verify that every CLI snippet in the draft uses valid flags (`--origin`, `--pg`, `--arch`, `--category`, `--output`, `--json`) and follows `--output DIR` naming rules (brand-new ASCII folder name inside an existing parent directory, no Windows reserved device names).
2. Share the exact EN and JA final drafts with the contributor for written sign-off.
3. Record the `pgextwin --version` active at the time of the interview so future readers know the exact release context.

## 6. Updates, Corrections, and Withdrawal Requests

Contributors may request factual updates, attribution adjustments, or complete removal of their published case study or testimonial at any time via `{{CASE_STUDY_CONTACT_CHANNEL}}`. Maintain a clear review date (`{{REVIEW_DATE}}`) on every published story so outdated workflow references are promptly flagged.
