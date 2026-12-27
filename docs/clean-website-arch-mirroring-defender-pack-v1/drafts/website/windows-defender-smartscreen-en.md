# Windows Defender, SmartScreen & Antivirus Handling

Last updated: {{LAST_UPDATED_DATE}}

When downloading native Windows binaries and PostgreSQL extension files, Microsoft Defender SmartScreen or endpoint antivirus software may inspect, delay, or quarantine files. This guide explains how to verify integrity safely without weakening endpoint security.

## Why SmartScreen or Antivirus Prompts Occur

Windows Defender SmartScreen evaluates executable reputation, Authenticode signature metadata, and download origin (Mark-of-the-Web). New releases of command-line tools or native extension DLLs may trigger a warning or deeper scan until reputation is established in your environment.

- Expected Authenticode publisher (when signed): {{SIGNING_PUBLISHER_NAME}}
- Reference certificate thumbprint (when published): {{SIGNING_CERT_THUMBPRINT}}

If either value is not yet published for your release channel, verify the CLI binary using the official checksums published on {{DOWNLOAD_PAGE_URL}} before executing it.

## Checking the CLI Binary Before First Run

Always obtain `pgextwin` from {{DOWNLOAD_PAGE_URL}} and confirm both its file integrity and CLI version before running download commands:

```powershell
pgextwin --version
pgextwin verify --help
```

Never bypass a SmartScreen or antivirus warning for a binary downloaded from an unverified mirror or third-party attachment.

## Detecting Antivirus Quarantine in a Staging Directory

Endpoint security products occasionally scan or quarantine freshly downloaded binaries inside your `--output DIR` folder. Because `pgextwin download` rechecks downloaded bytes and writes the completion receipt and signed feed proof (`pgextwin.catalog.feed/v1`) only when the entire selection succeeds, post-download interference is immediately detectable with `pgextwin verify DIR`:

```powershell
pgextwin verify .\stage-pg17-x64
pgextwin verify .\stage-pg17-x64 --json
```

If an antivirus product removed, quarantined, or altered a file after download completed, `pgextwin verify` will report the mismatch or missing file.

## Safe Endpoint Policy Recommendations

- **Avoid broad folder exclusions**: Do not exclude entire drives or user profile directories from antivirus scanning.
- **Verify first, then allowlist**: If your security team maintains application control or Defender allowlists, base approvals on verified file hashes and signed feed proofs rather than disabling real-time protection.
- **Re-stage into a clean directory**: After resolving a false positive with your security team, stage into a brand-new `--output DIR` folder and run `pgextwin verify DIR` again.

## Reporting Suspected False Positives or Tampering

If an official download triggers a persistent detection or fails `pgextwin verify` unexpectedly:

- For suspected tampering or security concerns, contact {{SECURITY_CONTACT_EMAIL}}.
- For general operational questions or false-positive tracking, use {{SUPPORT_CHANNEL_URL}}.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
