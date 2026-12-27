# GPO-Restricted Corporate Workstation Usage Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Overview

Enterprise Windows workstations frequently enforce Group Policy Objects (GPOs) that block local administrator elevation, restrict script execution, lock down system directories, and limit outbound network access. This guide explains how standard (non-admin) users can run `pgextwin` safely within those policy boundaries.

## 2. Why pgextwin Fits Non-Admin Environments

- **No administrator privileges required**: `pgextwin` stages files into a user-writable `--output DIR` and does not install services, edit the Windows Registry, or write to `Program Files`.
- **No PostgreSQL mutation**: `pgextwin` never alters a local PostgreSQL installation or database instance; it only lists, downloads, and verifies packages.
- **No external config files or custom env vars**: `pgextwin` does not require user-profile config files or custom `PGEXTWIN_*` environment variables, avoiding roaming-profile or GPO environment-policy conflicts.

## 3. Selecting Policy-Compliant Paths

When GPO locks down system drives or blocks execution from `%TEMP%` and `Downloads`, coordinate with your IT team (`{{INTERNAL_IT_CONTACT}}`) to use approved user-writable paths:

1. **CLI binary location**: Place `pgextwin.exe` in an IT-approved executable folder (for example, `C:\Tools\pgextwin\` or a signed-binary allowlisted path).
2. **Staging parent directory**: Use a short, ASCII-only, user-writable parent folder outside restricted system paths (for example, `C:\Users\<user>\pgextwin_stage\`).
3. **Output folder naming**: Always pass a brand-new folder name to `--output DIR` using only ASCII letters, digits, hyphens (`-`), or underscores (`_`), and never use Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).

## 4. Running Without PowerShell Script Execution Rights

If GPO enforces `Restricted` PowerShell execution policy and blocks `.ps1` scripts, invoke `pgextwin.exe` directly from Command Prompt (`cmd.exe`) or interactively without script files:

```cmd
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\Users\%USERNAME%\pgextwin_stage\pg17_x64_run01
pgextwin verify C:\Users\%USERNAME%\pgextwin_stage\pg17_x64_run01
```

For machine-readable logs that do not require PowerShell helper scripts, append `--json` and redirect stdout to a log file in a writable folder. Use `pgextwin COMMAND --help` whenever you need to confirm flags offline.

## 5. Handling Common GPO Restrictions

- **Software Restriction Policies / AppLocker / WDAC**: If execution of `pgextwin.exe` is blocked by policy, submit the exact binary hash and version (`pgextwin --version` from an approved staging host) to your IT allowlist workflow rather than bypassing policy.
- **Removable media and network share blocks**: Stage locally into an approved user-writable folder first, verify with `pgextwin verify DIR --json`, and hand off the verified folder through your organization's approved file-transfer channel.
- **Corporate proxy / TLS inspection**: If outbound HTTPS fails due to GPO-enforced proxy or TLS rules, verify that the corporate root certificate is trusted in the Windows certificate store and follow your IT network proxy settings.

## 6. Verification Before Handoff

Before passing staged extensions to a DBA or deployment pipeline:

1. Confirm `pgextwin verify DIR --json` succeeds on the complete staging directory (no architecture filter is applied by `verify`).
2. Confirm the completion receipt and signed `pgextwin.catalog.feed/v1` proof exist inside `DIR`.
3. Keep the staging directory unmodified until handoff is complete.
