# Post-Public License Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). License questions are consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`) and public Issue trackers (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`), while any security concern is directed to GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort). pgextwin provides factual license and attribution references only, not individualized legal advice.  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in license inquiry copy).

---

### LI-01: License Inquiry Channel Routing & Non-Email Intake Guidance

Thank you for reaching out regarding licensing or attribution for pgextwin.

To keep all licensing records transparent and traceable, please use our public GitHub channels rather than personal email (we do **not** publish or accept inquiries via personal email addresses):

- **General License & Attribution Questions**: GitHub Discussions (`{{DISCUSSIONS_URL}}`)
- **Notice / Attribution Correction or Build Package Metadata Reports**: `{{PUBLIC_BUILD_ISSUES_URL}}` or `{{PUBLIC_CATALOG_ISSUES_URL}}`
- **License & Attribution Reference Guide**: `{{PUBLIC_LICENSE_GUIDE_URL}}` (full docs: `{{PUBLIC_DOCS_URL}}`)
- **Security Vulnerabilities Only**: GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort)

Please note that pgextwin maintainers can share factual information about bundled notices and upstream references, but cannot provide formal legal advice.

---

### LI-02: pgextwin Components vs. Upstream Extension License Boundary

Thank you for your question about which license applies to pgextwin deliverables.

pgextwin separates licensing into two distinct layers:
1. **pgextwin Tooling & Catalog**: The CLI (`{{CLI_RELEASE_TAG}}`), build recipes, catalog metadata, and documentation (`{{PUBLIC_DOCS_URL}}`) are governed by the repository licenses documented at `{{PUBLIC_LICENSE_GUIDE_URL}}`.
2. **Upstream PostgreSQL Extensions**: Each Windows extension binary package distributed through pgextwin remains governed by its **respective upstream extension's license**.

Because upstream licenses vary by extension, please check the specific extension's catalog entry on `{{PUBLIC_CATALOG_SITE_URL}}` and the `LICENSE` / `NOTICE` files bundled alongside that package before deployment.

---

### LI-03: Third-Party License Text, NOTICE & Source Reference Pointer Copy

Thank you for checking third-party license and compliance details.

For each included extension package, pgextwin aims to provide clear pointers to:
- The bundled `LICENSE` and `NOTICE` files distributed with the Windows archive
- The upstream project repository, version/commit reference, and stated license metadata on `{{PUBLIC_CATALOG_SITE_URL}}`
- Our overview of packaging and attribution practices at `{{PUBLIC_LICENSE_GUIDE_URL}}` (effective from launch baseline `{{RELEASE_DATE}}`)

If you are reviewing a specific package for internal compliance, please verify the exact archive and upstream license text directly with your organization's legal or compliance team. If a specific package's notice link appears broken or incomplete, please open an issue at `{{PUBLIC_BUILD_ISSUES_URL}}` or `{{PUBLIC_CATALOG_ISSUES_URL}}`.

---

### LI-04: Attribution, Notice Correction & Missing License Metadata Intake Copy

Thank you for reporting a potential attribution, `NOTICE`, or license metadata discrepancy.

To help us verify and correct the factual record promptly, please share:
- **Extension Name & Package Version**: Exact name on `{{PUBLIC_CATALOG_SITE_URL}}` and archive/CLI version (`{{CLI_RELEASE_TAG}}` if relevant)
- **Observed Discrepancy**: Missing or outdated copyright notice, license text, SPDX identifier, or upstream URL
- **Authoritative Upstream Reference**: Link to the upstream repository's `LICENSE` / `NOTICE` file or release tag

We track factual attribution and notice corrections transparently in `{{PUBLIC_BUILD_ISSUES_URL}}` and `{{PUBLIC_CATALOG_ISSUES_URL}}` and will update the entry once verified.

---

### LI-05: Upstream Maintainer / Rights Holder Inquiry & Removal Request Copy

Thank you for contacting pgextwin as an upstream maintainer or rights holder.

We respect upstream licensing terms and maintainer preferences. Upon receiving a licensing question, redistribution condition clarification, or package removal request via `{{PUBLIC_BUILD_ISSUES_URL}}`, `{{PUBLIC_CATALOG_ISSUES_URL}}`, or `{{DISCUSSIONS_URL}}`:
1. We will immediately review the affected extension's catalog entry (`{{PUBLIC_CATALOG_SITE_URL}}`), bundled `LICENSE`/`NOTICE` files, and redistribution status.
2. If you are requesting removal or suspension of binary distribution, please specify the extension name and desired action in the thread so we can prioritize processing and document the status clearly.
3. Because we do not publish personal email addresses, all coordination is handled through GitHub so the status remains auditable. (If the inquiry involves a security vulnerability rather than licensing, please use `{{SECURITY_ADVISORY_URL}}` instead.)

---

### LI-06: Non-Included Extension License Exclusion & Commercial Use Question Copy

Thank you for asking about non-included extensions and commercial or organizational use.

- **Non-Included Extensions**: Extensions shown as non-included on `{{PUBLIC_CATALOG_SITE_URL}}` may be excluded due to redistribution constraints, unverified license compatibility, or pending upstream confirmation. See `{{PUBLIC_LICENSE_GUIDE_URL}}` and `{{PUBLIC_DOCS_URL}}` for our documented inclusion criteria.
- **Commercial / Internal Use Questions**: Whether a specific upstream PostgreSQL extension's license permits your intended commercial, SaaS, or internal distribution use depends on that upstream license and your organization's obligations. pgextwin cannot issue legal opinions; please review the upstream license text directly and consult your legal counsel.

For general community discussion about extension packaging or documentation, feel free to continue in GitHub Discussions (`{{DISCUSSIONS_URL}}`).
