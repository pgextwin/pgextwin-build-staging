# Quality Assurance Guide

How `pgextwin` CLI 1.0 (`{{CLI_RELEASE_VERSION}}`) supports verifiable artifact quality and how operations teams structure pre-release QA gates on Windows.

## 1. Built-In Client Integrity Controls

1. **Byte-level recheck on download**: Every `pgextwin download` transfers and rechecks original file bytes before finalizing.
2. **All-or-nothing receipt generation**: The download **receipt** and **signed feed proof** are written into `DIR` **only when the entire requested selection succeeds**.
3. **Full-directory verification**: `pgextwin verify DIR [--json]` inspects the entire output folder with **no architecture filter**, detecting missing, truncated, or modified files prior to deployment (`{{VERIFY_GUIDE_URL}}`).
4. **Non-invasive execution**: `pgextwin` never installs, upgrades, or uninstalls software or modifies PostgreSQL files or databases, keeping QA boundaries clean.

## 2. Pre-Release QA Checklist

- [ ] Verified CLI binary version with `pgextwin --version`.
- [ ] Confirmed PostgreSQL major version (`15`–`19`) and architecture (`x64`/`x86`) match target hosts.
- [ ] Confirmed `pgextwin verify DIR --json` passed with exit code `0`.
- [ ] Completed manual install, SQL smoke test, and upgrade/uninstall rehearsal in staging (`{{INSTALL_GUIDE_URL}}`, `{{UPGRADE_UNINSTALL_GUIDE_URL}}`).
