# API Reference: JSON Output & Automation

Programmatic integration contract for invoking `pgextwin` CLI 1.0 (`{{CLI_RELEASE_VERSION}}`) from scripts, PowerShell automation, and CI/CD pipelines.

> **Interface Scope:** `pgextwin` exposes its automation interface via local CLI invocations with `--json`. It does not run a background daemon and never modifies PostgreSQL installations or databases.

## 1. JSON-Enabled Commands

All three operational commands accept `--json` for structured stdout output:

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] --json
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] --json
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] --json
pgextwin verify DIR --json
```

## 2. Schema & Exit-Status Contract

- **JSON payload schema**: Canonical machine-readable schema URI is `{{JSON_SCHEMA_URL}}` (published post-G1; exact field names are not hard-coded in this draft prior to final schema lock).
- **Exit-status handling**: Treat a zero exit code as command success and any non-zero exit code as failure (`{{EXIT_CODE_SPEC_URL}}`). Never proceed to manual server deployment if `pgextwin verify DIR --json` exits non-zero.
- **Directory completeness guarantee**: Because the receipt and signed feed proof are saved into `DIR` only when the entire `download` selection succeeds, automation can reliably treat `pgextwin verify DIR --json` as a single post-download gate covering the full directory with no architecture filter.

## 3. Automation Best Practices

- Always pass explicit `--origin`, `--pg`, and `--arch` values in scripts so results remain deterministic across environments.
- Generate a fresh ASCII `--output DIR` name per pipeline run rather than reusing an existing folder.

See also: CLI Reference (`{{WEBSITE_CLI_REFERENCE_EN_URL}}`) and Catalog & Signed Feed Reference (`{{WEBSITE_REFERENCE_EN_URL}}`).
