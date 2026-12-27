# Post-Public Out-of-Scope Inquiry First-Response Copy (EN)

> Direct-input first-response copy for post-public out-of-scope inquiries.  
> Unconfirmed live values remain placeholder tokens (`null` in manifest) until formal release confirmation.  
> Release Date: `{{RELEASE_DATE}}` | GA ID: `{{GA_ID}}` | CLI Release Tag: `{{CLI_RELEASE_TAG}}`

---

## OS-01: Polite Out-of-Scope Acknowledgment & Core Scope Summary

Thank you for reaching out to pgextwin.

Based on the details shared so far, this request falls outside the supported scope of pgextwin (documented in `{{PUBLIC_SCOPE_POLICY_URL}}` and `{{PUBLIC_DOCS_URL}}`). pgextwin focuses specifically on prebuilt **Windows x64** binaries for PostgreSQL extensions, the signed catalog feed, and the pgextwin CLI (`{{CLI_RELEASE_TAG}}`).

---

## OS-02: Non-Windows Platforms & Unsupported Architectures

pgextwin distributes binaries exclusively for **64-bit Windows (x64)**.

- **Linux / macOS / BSD**: Please use your operating system's PostgreSQL package repository (such as PGDG apt/yum or Homebrew) or build from the upstream extension source.
- **Windows ARM64 or 32-bit x86**: These architectures are not currently built or supported by pgextwin.

---

## OS-03: PostgreSQL Core, Upstream Extension Logic & End-of-Life Versions

Issues outside Windows packaging and distribution are best handled directly by the relevant upstream community:

- **PostgreSQL core behavior or server administration**: Please consult the official PostgreSQL documentation or community mailing lists.
- **Upstream extension SQL behavior or internal defects**: If the extension loads cleanly on Windows but exhibits a logic bug or missing SQL feature, please report it to the extension's upstream repository.
- **End-of-life (EOL) PostgreSQL versions**: pgextwin targets currently supported PostgreSQL major versions listed on the public catalog site (`{{PUBLIC_CATALOG_SITE_URL}}`).

---

## OS-04: Commercial SLA, Custom Consulting & Private Build Requests

pgextwin is maintained as a best-effort open-source project. We cannot provide:

- Commercial SLA guarantees, dedicated phone/email hotlines, or 24/7 incident response.
- Custom private builds, bespoke patches, or individual remote server troubleshooting.

---

## OS-05: Non-Included Extensions, License Exclusions & Security Exception

Extensions that are documented as non-included due to incompatible redistribution licenses or unresolved Windows build constraints remain out of scope unless upstream conditions change.

- **Security exception**: Suspected security vulnerabilities in any pgextwin binary, feed, signature check, or CLI component are **never** out of scope. Do **not** post exploit details publicly; report them through GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`). We aim to provide an initial security response within **7 days (best effort)**.
- **No personal email channel**: We do not accept inquiries via personal email. Please use only official GitHub channels.

---

## OS-06: Next Steps & Re-Opening If Within Scope

If you believe your issue actually involves a pgextwin Windows x64 package, CLI (`{{CLI_RELEASE_TAG}}`), or catalog metadata defect, please share the reproduction details in `{{DISCUSSIONS_URL}}`, `{{PUBLIC_BUILD_ISSUES_URL}}`, or `{{PUBLIC_CATALOG_ISSUES_URL}}` and we will gladly re-evaluate it.

Official scope policy links and public channels become active upon formal release (`{{RELEASE_DATE}}`, GA `{{GA_ID}}`).
