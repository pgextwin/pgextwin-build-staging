# Post-Public Feature Request Inquiry First-Response Copy (EN)

> Direct-input first-response copy for post-public feature request inquiries.  
> Unconfirmed live values remain placeholder tokens (`null` in manifest) until formal release confirmation.  
> Release Date: `{{RELEASE_DATE}}` | GA ID: `{{GA_ID}}` | CLI Release Tag: `{{CLI_RELEASE_TAG}}`

---

## FR-01: Initial Acknowledgment & Public Triage Intake

Thank you for sharing a feature suggestion for pgextwin.

We collect and triage feature ideas for the pgextwin CLI, catalog site, feed format, and documentation publicly through GitHub Discussions (`{{DISCUSSIONS_URL}}`) and our public issue trackers (`{{PUBLIC_CLI_ISSUES_URL}}` and `{{PUBLIC_CATALOG_ISSUES_URL}}`).

At initial intake, we review how the proposal fits existing workflows, compatibility commitments, and maintenance scope, so we cannot promise implementation or a target release date right away. Please review our feature request guide (`{{PUBLIC_FEATURE_REQUEST_GUIDE_URL}}`) and add any missing details from the checklist below.

---

## FR-02: Use-Case & Proposal Details Checklist

To help us evaluate your suggestion clearly, please share:

1. **Target component**: Whether your request applies to the CLI (`{{CLI_RELEASE_TAG}}`), the public catalog site (`{{PUBLIC_CATALOG_SITE_URL}}`), the catalog feed schema, or the public documentation (`{{PUBLIC_DOCS_URL}}`).
2. **Concrete problem or workflow friction**: What you are trying to accomplish and where the current behavior falls short.
3. **Proposed behavior or interface**: Expected command options, output format, UI behavior, or documentation improvement.
4. **Current workaround and environment**: Any workaround you use today, along with your Windows version and PostgreSQL major version.

---

## FR-03: Scope Separation — Feature Request vs. Extension Addition vs. Bug Report

To make sure your request reaches the right triage queue:

- **Requesting a new PostgreSQL extension**: Please submit it as an extension addition request in `{{PUBLIC_CATALOG_ISSUES_URL}}` or `{{DISCUSSIONS_URL}}` with the upstream repository and license details.
- **Reporting broken behavior or a regression**: Please open a bug report with reproduction steps and error output rather than a feature request.
- **Upstream extension features**: Enhancements to an individual PostgreSQL extension's SQL or internal behavior should be proposed directly to that extension's upstream repository.

---

## FR-04: Compatibility, Safety & Security Gate Notice

Any accepted change to the pgextwin CLI, feed, or tooling must preserve signature verification, deterministic installation behavior, and backward compatibility. When breaking changes or deprecations are unavoidable, we follow a **90-day deprecation notice** policy (except for urgent security fixes).

- **Security vulnerabilities**: If your request is motivated by a suspected security weakness in pgextwin or a packaged artifact, please do **not** describe exploit details publicly. Report it through GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`). We aim to provide an initial security response within **7 days (best effort)**.
- **No personal email channel**: We do not accept feature requests via personal email. Please use only the official GitHub channels above.

---

## FR-05: Prioritization, Community Feedback & Maintenance Sustainability

We prioritize feature proposals based on broad benefit for Windows PostgreSQL users, architectural simplicity, and long-term maintenance sustainability.

- Ideas that need community input or design exploration remain open in `{{DISCUSSIONS_URL}}` before any implementation issue is scheduled.
- Some requests may be deferred or politely declined if they fall outside pgextwin's core scope or introduce disproportionate maintenance overhead.

---

## FR-06: Next Steps & Public Tracking

Once your use-case details are complete, we will label and track the proposal publicly in `{{DISCUSSIONS_URL}}`, `{{PUBLIC_CLI_ISSUES_URL}}`, or `{{PUBLIC_CATALOG_ISSUES_URL}}`.

- Please subscribe to the thread for status updates instead of opening duplicate requests.
- Do not include private credentials, internal hostnames, or personal contact details in public threads.
- Accepted enhancements ship only after verification and explicit maintainer release following formal publication (`{{RELEASE_DATE}}`, GA `{{GA_ID}}`).
