# Post-Public Documentation-Error Report Inquiry First-Response Copy (EN)

> Direct-input first-response copy for post-public documentation-error report inquiries.  
> Unconfirmed live values remain placeholder tokens (`null` in manifest) until formal release confirmation.  
> Release Date: `{{RELEASE_DATE}}` | GA ID: `{{GA_ID}}` | CLI Release Tag: `{{CLI_RELEASE_TAG}}`

---

## DE-01: Initial Acknowledgment & Public Triage Intake

Thank you for reporting a documentation issue in pgextwin.

We track typos, broken links, outdated command examples, and EN/JA discrepancies publicly through GitHub Discussions (`{{DISCUSSIONS_URL}}`) and our public issue trackers (`{{PUBLIC_CATALOG_ISSUES_URL}}` and `{{PUBLIC_BUILD_ISSUES_URL}}`).

At initial intake, we verify the affected page against the published documentation (`{{PUBLIC_DOCS_URL}}`) and current release behavior before committing to a fix timeline. Please share any missing details from the checklist below so we can reproduce and correct the issue accurately.

---

## DE-02: Required Page & Error Details Checklist

To help us locate and verify the issue quickly, please provide:

1. **Exact page URL or document path** on `{{PUBLIC_DOCS_URL}}` or `{{PUBLIC_CATALOG_SITE_URL}}`.
2. **Language and section heading** (EN or JA, plus the heading or quoted sentence where the issue appears).
3. **Nature of the error**: Broken link (404 or wrong target), typo, EN/JA translation mismatch, missing prerequisite, or inaccurate CLI/SQL example.
4. **Observed vs. expected wording or behavior**: If a command example does not match current behavior, include the CLI release tag (`{{CLI_RELEASE_TAG}}`) and PostgreSQL major version you tested.

---

## DE-03: Broken Links, EN/JA Parity & Outdated Command Triage

We triage documentation reports into three common categories:

- **Broken or misrouted links**: We verify both intra-site links and cross-repository references before updating the affected page.
- **EN/JA parity mismatches**: Because pgextwin maintains paired English and Japanese documentation, we check both versions together so technical constraints, links, and policy statements remain aligned.
- **Outdated commands or flags**: We confirm the actual CLI (`{{CLI_RELEASE_TAG}}`) or catalog feed behavior first so the corrected example matches verified runtime output.

---

## DE-04: Documentation Error vs. Product Bug vs. Security Issue Routing

To ensure each report goes to the right review path:

- **Product or packaging bug**: If the documentation accurately describes intended behavior but the CLI, catalog feed, or extension binary fails, we will re-route the report to `{{PUBLIC_BUILD_ISSUES_URL}}` or `{{PUBLIC_CATALOG_ISSUES_URL}}` as a product bug.
- **Security-sensitive documentation errors**: If a documentation mistake could mislead users into an insecure setup or involves a suspected vulnerability, please do **not** post exploit details publicly. Report it via GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`). We aim to provide an initial security response within **7 days (best effort)**.
- **No personal email channel**: We do not accept documentation reports via personal email. Please use only the official GitHub channels listed above.

---

## DE-05: Contribution & Pull Request Guidance

Clear issue reports with the affected quote and suggested correction are always welcome. If you also wish to submit a small documentation fix directly, please review our documentation contribution guide (`{{PUBLIC_DOCS_CONTRIB_GUIDE_URL}}`).

- Keep edits focused on the verified factual or link correction.
- Do not modify upstream license notices, unconfirmed release metadata, or third-party attributions without verifiable primary sources.

---

## DE-06: Next Steps & Public Resolution Tracking

Once we confirm the affected section, we will label and track the fix publicly in `{{PUBLIC_CATALOG_ISSUES_URL}}`, `{{PUBLIC_BUILD_ISSUES_URL}}`, or `{{DISCUSSIONS_URL}}`.

- Please subscribe to the thread for fix updates instead of opening duplicate reports.
- Do not include private credentials, internal hostnames, or personal contact details in public threads.
- Confirmed documentation fixes are published after review following formal release (`{{RELEASE_DATE}}`, GA `{{GA_ID}}`).
