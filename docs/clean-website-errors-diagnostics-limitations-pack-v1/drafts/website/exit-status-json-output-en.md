# Exit Status and JSON Output Guide

This guide describes how automation scripts, PowerShell pipelines, and CI jobs should check **pgextwin** exit statuses and consume structured `--json` output reliably.

## Exit Status Contract

Treat process exit codes strictly as a success/failure gate in scripts:

- **Exit code `0`**: Command completed cleanly. For `pgextwin download`, every requested item succeeded and the receipt and signed feed proof were saved into `--output DIR`. For `pgextwin verify DIR`, the entire directory passed verification.
- **Non-zero exit code**: Command failed (invalid arguments, network/feed failure, incomplete download, or verification mismatch). Halt downstream steps immediately. Individual non-zero numeric mappings beyond zero vs. non-zero are subject to CLI release confirmation (to be confirmed in `{{CLI_REFERENCE_GUIDE_URL}}`).

## Using `--json` for Automation

`pgextwin list`, `pgextwin download`, and `pgextwin verify` accept `--json` to emit machine-readable output:

```powershell
pgextwin list --pg 17 --arch x64 --json > list_pg17.json
if ($LASTEXITCODE -ne 0) { throw "pgextwin list failed" }

pgextwin verify .\stage_pg17 --json > verify_pg17.json
if ($LASTEXITCODE -ne 0) { throw "pgextwin verify failed" }
```

- Always inspect `$LASTEXITCODE` (PowerShell) or `%ERRORLEVEL%` (Command Prompt) before parsing JSON files.
- Do not rely on human-readable console wording in automation; parse `--json` output and retain it as an audit record.
- Ensure UTF-8 encoding is preserved when redirecting `--json` output in Windows shells.

## Proof and Receipt Semantics

- A receipt and signed feed proof are written into `--output DIR` **only** when the entire `pgextwin download` selection succeeds.
- `pgextwin verify DIR --json` checks the entire directory with no architecture filter, making it safe to use as a single gate before deployment.

## Related Guides

- Error categories and diagnostic steps: `{{ERROR_MESSAGES_GUIDE_URL}}`
- Known limitations and Windows constraints: `{{KNOWN_LIMITATIONS_GUIDE_URL}}`
- Full CLI and API reference: `{{CLI_REFERENCE_GUIDE_URL}}`
- Supply-chain and audit evidence: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
