# WDAC & AppLocker Allowlist Readiness Guide

Last updated: {{LAST_UPDATED_DATE}}

Hardened Windows Server deployments often enforce Windows Defender Application Control (WDAC) or AppLocker policies that block unsigned or unapproved executables and DLLs. This guide explains how to prepare `pgextwin` and staged PostgreSQL extension binaries cleanly for allowlisted environments.

## Placing `pgextwin.exe` in an Approved Non-Writable Directory

Avoid running `pgextwin.exe` from user-writable temporary folders (`%TEMP%` or `Downloads`), which WDAC and AppLocker policies typically block by default:

- Place the verified `pgextwin.exe` obtained from {{DOWNLOAD_PAGE_URL}} in an administrator-owned read-only tools folder (for example `C:\tools\pgextwin\`).
- When creating publisher-based rules (where Authenticode signing is published), confirm the official publisher name: {{SIGNING_PUBLISHER_NAME}}.
- Where hash-based rules are preferred, record the SHA-256 hash of the verified `pgextwin.exe` alongside its `pgextwin --version` output.

## Evaluating Staged Extension DLLs Before Policy Approval

Because `pgextwin download` never installs binaries into PostgreSQL automatically, security teams can inspect and approve staged files in a quarantine staging folder before deployment:

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\pgextwin-intake\pg17-x64-review01
pgextwin verify C:\pgextwin-intake\pg17-x64-review01 --json
```

Only after `pgextwin verify DIR` confirms every file matches the completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) should your security team generate WDAC/AppLocker allowlist rules for the target PostgreSQL hosts.

## Keeping Audit Mode Testing Clean

Test new WDAC or AppLocker policies in Audit Mode on a staging Windows host matching your target PostgreSQL major (`15`–`19`) and architecture (`x64` or `x86`) before switching to Enforce Mode.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
