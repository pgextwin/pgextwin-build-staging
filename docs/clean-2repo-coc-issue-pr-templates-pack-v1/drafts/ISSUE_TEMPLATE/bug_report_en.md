---
name: Bug Report (EN)
about: Report a Windows x64 build, packaging, CLI, or catalog bug
title: "[Bug]: "
labels: bug
---

> **Security notice**: Do NOT report security vulnerabilities here. Follow `SECURITY.md`.

## Summary
A concise description of the bug.

## Environment
- **Windows version**: (e.g. Windows 11 x64 / Windows Server 2022 x64)
- **PostgreSQL version**: (15 / 16 / 17 / 18 / 19, exact minor version)
- **pgextwin CLI version**: `{{CLI_VERSION}}` (if applicable)
- **Extension name & version**:
- **Package origin**: `central` / `external` / `standalone`

## Reproduction Steps
1. Exact command run (`pgextwin list` / `pgextwin download` / `pgextwin verify` / `CREATE EXTENSION ...`)
2. Observed error output and exit code
3. Expected behavior

## Verification Status
- Did `pgextwin verify <DIR>` pass? (Yes / No / N/A)
