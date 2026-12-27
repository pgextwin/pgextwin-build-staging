# API Reference: JSON Output & Automation — pgextwin

- Language: English | [日本語](api-json-automation-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; CLI release version, JSON schema URI, exit-code spec URL, and website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1331` (`docs/clean-website-reference-api-cli-pack-v1/drafts/website/api-json-automation-en.md`)

Programmatic integration contract for invoking `pgextwin` CLI 1.0 (`pgextwin.catalog.feed/v1`, `{{CLI_RELEASE_VERSION}}`) from scripts, PowerShell automation, and CI/CD pipelines.

> **Interface Scope:** `pgextwin` exposes its automation interface strictly via local CLI invocations with `--json`. It does not run a background daemon, uses no custom `PGEXTWIN_*` environment variables or external config files, and never modifies PostgreSQL installations, Windows Registry, or databases.

## 1. JSON-Enabled Commands

All three operational commands accept `--json` for structured stdout output (inspect version and help anytime with `pgextwin --version` and `pgextwin COMMAND --help`):

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] --json
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] --json
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] --json
pgextwin verify DIR --json
```

## 2. Schema & Exit-Status Contract

- **JSON payload schema**: Canonical machine-readable schema URI is `{{JSON_SCHEMA_URL}}` (undetermined prior to Phase B; exact field names are not hard-coded in this draft prior to final schema lock).
- **Exit-status handling**: Treat exit code `0` as command success and any non-zero exit code as failure (`{{EXIT_CODE_SPEC_URL}}`, undetermined prior to Phase B). Never proceed to manual server deployment if `pgextwin verify DIR --json` exits non-zero.
- **Directory completeness guarantee**: Because the receipt and signed `pgextwin.catalog.feed/v1` proof are saved into `DIR` only when the entire `download` selection succeeds, automation can reliably treat `pgextwin verify DIR --json` as a single post-download gate covering the full directory with no architecture filter.

## 3. Automation Best Practices

- Always pass explicit `--origin`, `--pg`, and `--arch` values in scripts so results remain deterministic across environments.
- Generate a brand-new ASCII `--output DIR` name per pipeline run (excluding Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) rather than reusing an existing folder.

## 4. Related Documents

- Bilingual pair: [API リファレンス: JSON 出力・自動化連携 (JA)](api-json-automation-ja.md)
- Companion references: [Reference: Catalog & Signed Feed](reference-catalog-feed-en.md) | [CLI 1.0 Full Reference](cli-reference-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `examples-en.md` | `recipes-en.md` | `download-en.md` | `verify-en.md` | `VERSIONING_en.md`
