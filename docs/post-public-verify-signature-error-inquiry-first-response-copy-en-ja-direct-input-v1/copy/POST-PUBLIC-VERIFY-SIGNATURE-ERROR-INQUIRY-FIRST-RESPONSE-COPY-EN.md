# Post-Public Verify / Signature Error Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens with resolution conditions until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). Verification and certificate environment questions are consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), reproducible verifier bugs in public Issues (`{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`), and persistent hash/signature mismatches or suspected tampering in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in verify/signature error inquiry copy).

---

### VS-01: Verification / Signature Error Channel Routing & Do-Not-Bypass Warning

Thank you for contacting pgextwin about a verification or signature error. **Please do not bypass SHA-256, Authenticode, or signed-feed verification.**

We do **not** publish or accept support requests via personal email addresses. Please use the matching channel below:
- **Certificate / Environment Troubleshooting**: GitHub Discussions (`{{DISCUSSIONS_URL}}`)
- **Reproducible CLI Verifier or Catalog Metadata Bugs**: `{{PUBLIC_BUILD_ISSUES_URL}}` / `{{PUBLIC_CATALOG_ISSUES_URL}}`
- **Persistent Hash/Signature Mismatch or Suspected Tampering**: **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort)
- **Verification Reference Guide**: `{{PUBLIC_VERIFY_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

---

### VS-02: SHA-256 Checksum Mismatch First-Response Copy

Thank you for reporting a SHA-256 checksum mismatch.

To rule out transfer or filename mix-ups first:
1. Confirm the downloaded filename and PostgreSQL major version match the exact entry listed on `{{PUBLIC_CATALOG_SITE_URL}}`.
2. Re-download the archive cleanly (deleting any partial file first) and run `Get-FileHash -Algorithm SHA256 <file>` or `pgextwin verify` (`{{CLI_RELEASE_TAG}}`) following `{{PUBLIC_VERIFY_GUIDE_URL}}`.
3. Check whether a corporate proxy or antivirus scanner modified or replaced the downloaded file.

If a clean re-download of an official release still fails SHA-256 verification, stop using the file and report it privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### VS-03: Authenticode Signature Invalid, Unknown Publisher & SmartScreen Status Copy

Thank you for sharing the Authenticode or SmartScreen output.

Please run `Get-AuthenticodeSignature <file>` in PowerShell (see `{{PUBLIC_VERIFY_GUIDE_URL}}`) to distinguish two different cases:
- **Valid Signature + SmartScreen Warning**: Newly published releases (`{{CLI_RELEASE_TAG}}`, baseline `{{RELEASE_DATE}}`) may briefly show a Windows SmartScreen prompt even when `Status` is `Valid`. Verify the signer details and SHA-256 hash against `{{PUBLIC_DOCS_URL}}`.
- **Invalid Signature (`HashMismatch`, `NotSigned`, `UnknownError`)**: Do **not** run or install the binary. Re-download cleanly once; if the status remains invalid, escalate privately via `{{SECURITY_ADVISORY_URL}}`.

---

### VS-04: Windows Certificate Chain, Root CA Update, Timestamp & System Clock Error Copy

Thank you for reporting a certificate chain or trust-store verification error.

On isolated or long-running Windows Server machines, `NotTrusted` or timestamp chain errors are often caused by local environment state rather than a corrupted binary:
1. Verify that the Windows system clock and time zone are accurate.
2. Confirm that Windows Root Certificates (CTL / Trusted Root Certification Authorities) are up to date.
3. Check whether offline/air-gapped policies block CRL/OCSP revocation checks and review the offline verification notes in `{{PUBLIC_VERIFY_GUIDE_URL}}` and `{{PUBLIC_DOCS_URL}}`.

If you want help diagnosing a Windows Server certificate store issue, please share sanitized `Get-AuthenticodeSignature` status fields in GitHub Discussions (`{{DISCUSSIONS_URL}}`).

---

### VS-05: Signed Catalog Feed Envelope Verification Failure Copy

Thank you for reporting a signed catalog feed verification error in `{{CLI_RELEASE_TAG}}`.

When the CLI rejects the signed feed envelope:
1. Clear any locally cached feed files and retry fetching from the official catalog endpoint (`{{PUBLIC_CATALOG_SITE_URL}}`).
2. Confirm no corporate TLS-inspection proxy or captive portal is returning an HTML error page in place of the signed JSON envelope.
3. Confirm you are running the current CLI release (`{{CLI_RELEASE_TAG}}`) documented in `{{PUBLIC_VERIFY_GUIDE_URL}}`.

If a fresh fetch on an unmodified network still fails envelope signature verification, please report sanitized CLI output to `{{PUBLIC_BUILD_ISSUES_URL}}` (or privately to `{{SECURITY_ADVISORY_URL}}` if tampering is suspected).

---

### VS-06: Persistent Signature / Hash Mismatch Security Escalation Copy

Thank you for completing the initial checks. Because a persistent signature or SHA-256 mismatch on an official release artifact (baseline `{{RELEASE_DATE}}`) is treated as a potential supply-chain or integrity incident:

1. **Do not install or execute** the mismatched file.
2. Collect the exact download URL, target extension/CLI version (`{{CLI_RELEASE_TAG}}`), `Get-FileHash -Algorithm SHA256` output, and `Get-AuthenticodeSignature` output (with any private paths or tokens removed).
3. Submit those details privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`). We target an initial response **within 7 days (best effort)** and do not accept security reports via personal email.
