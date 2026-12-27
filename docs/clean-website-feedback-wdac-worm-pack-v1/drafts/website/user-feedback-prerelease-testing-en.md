# User Feedback & Pre-Release Testing Guide

Last updated: {{LAST_UPDATED_DATE}}

Early-adopter feedback helps catch Windows environment edge cases before general availability. This guide explains how to evaluate pre-release `pgextwin` builds safely and report actionable findings.

## Testing Pre-Release Builds Safely Side by Side

Because `pgextwin` requires no installer, external configuration files, or custom `PGEXTWIN_*` environment variables, you can evaluate a pre-release executable in a dedicated folder without touching your production binary:

1. Obtain pre-release builds only from official channels linked via {{DOWNLOAD_PAGE_URL}}.
2. Place the test binary in an isolated ASCII folder (for example `C:\pgextwin-preview\pgextwin.exe`) and invoke it by full path.
3. Stage test downloads into a brand-new disposable `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names) so production staging directories remain untouched.

```powershell
C:\pgextwin-preview\pgextwin.exe --version
C:\pgextwin-preview\pgextwin.exe list --origin central --pg 17 --arch x64 --json
C:\pgextwin-preview\pgextwin.exe download --all --origin standalone --pg all --arch x64 --output C:\pgextwin-preview\stage-test01
C:\pgextwin-preview\pgextwin.exe verify C:\pgextwin-preview\stage-test01 --json
```

## What to Include in a Feedback Report

To make feedback reproducible without sharing sensitive internal data, include:

- Exact `pgextwin --version` output.
- Exact command and filter flags (`--origin`, `--pg`, `--arch`, `--category`, `--json`).
- Windows OS version and console type (PowerShell 5.1, PowerShell 7+, or `cmd.exe`).
- Sanitized command output or `--json` result (redacting internal hostnames or private paths).

## Where to Submit Feedback

- Feedback & issue tracker: {{FEEDBACK_CHANNEL_URL}}
- General support: {{SUPPORT_CHANNEL_URL}}
- Official website: {{PUBLIC_WEBSITE_URL}}
