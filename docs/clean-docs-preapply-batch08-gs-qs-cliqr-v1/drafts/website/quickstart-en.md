# Quickstart Guide — pgextwin

- Language: English | [日本語](quickstart-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; CLI release version, download URL, and final website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1327` (`docs/clean-website-getting-started-quickstart-pack-v1/drafts/website/quickstart-en.md`)

Go from zero to a verified local package folder in four steps using the `pgextwin` CLI and `pgextwin.catalog.feed/v1`.

> **Reminder:** `pgextwin` only downloads and verifies files into your chosen folder. It never modifies PostgreSQL, Windows Registry, or your databases.

## 1. Confirm the CLI Binary

Place the `pgextwin` executable (`{{CLI_RELEASE_VERSION}}`, download URL: `{{CLI_RELEASE_DOWNLOAD_URL}}`) in a folder on your `PATH` (or run it directly) and confirm it responds:

```powershell
pgextwin --version
pgextwin list --help
```

## 2. Find a Package for Your PostgreSQL Major Version

List available packages matching your PostgreSQL major version (for example, `17`) and architecture (`x64`):

```powershell
pgextwin list --pg 17 --arch x64
```

Narrow results as needed with `--query TEXT`, `--origin central|external|standalone|all`, or `--category extensions|spatial|tools|drivers`.

## 3. Download Into a New Output Folder

Download a single PostgreSQL-bound package by specifying its name, numeric `--pg MAJOR`, and a **brand-new** `--output DIR` folder name inside an existing parent directory:

```powershell
pgextwin download NAME --pg 17 --arch x64 --output my_ext_pg17
```

- `my_ext_pg17` must not already exist and may use only ASCII letters/digits, hyphens (`-`), and underscores (`_`) (no Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).
- During download, `pgextwin` transfers and rechecks original bytes and writes the receipt and signed `pgextwin.catalog.feed/v1` proof into `my_ext_pg17` only when the full selection succeeds.

## 4. Verify the Downloaded Folder

Verify the entire output folder (no architecture filter) before deploying any files:

```powershell
pgextwin verify my_ext_pg17
```

Add `--json` to `list`, `download`, or `verify` for machine-readable output in scripts or CI pipelines.

## 5. Next Steps & Related Documents

- Bilingual pair: [クイックスタートガイド (JA)](quickstart-ja.md)
- Companion onboarding guides: [Getting Started](getting-started-en.md) | [CLI Quick Reference](cli-quick-reference-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `download-en.md` | `verify-en.md` | `install-en.md` | `faq-en.md` | `troubleshooting-en.md`
