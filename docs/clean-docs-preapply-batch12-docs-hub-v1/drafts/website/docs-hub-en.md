# pgextwin Documentation Hub

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}` | Japanese Edition: `docs-hub-ja.md`

## 1. Welcome to pgextwin Documentation

`pgextwin` is a non-invasive Windows CLI for listing, downloading, and verifying PostgreSQL extension packages and standalone tools from the signed `pgextwin.catalog.feed/v1` catalog. It stages files into a brand-new `--output DIR` without modifying PostgreSQL installations, Windows services, the Windows Registry, external configuration files, or custom `PGEXTWIN_*` environment variables.

This Documentation Hub is the canonical entry point and master table of contents for all **34 required public documentation themes** (EN/JA, 68 documents total). Final published web URLs (`{{SITE_BASE_URL}}/<slug>`) remain undetermined until formal publication; each entry below references its verified English draft filename, original staging source PR, and pre-application readiness PR.

## 2. Quick Command Orientation (CLI 1.0)

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
pgextwin download --help
```

Supported origins: `central`, `external`, `standalone`, `all`. Supported categories: `extensions`, `spatial`, `tools`, `drivers`. Supported PostgreSQL majors: `15`–`19` (or `all`; `standalone` tools appear only when no numeric `--pg MAJOR` is selected). Supported architectures: `x64`, `x86` (`--all` requires explicit `--origin` and `--arch`). For complete command syntax, see `cli-reference-en.md`; for compact day-to-day commands, see `cli-quick-reference-en.md`.

## 3. Start Here & Core Setup (Themes 1–10)

| # | Theme | Verified EN Draft File | Draft PR | Pre-Apply PR |
| --- | --- | --- | --- | --- |
| 1 | Documentation Hub (This Page) | `docs-hub-en.md` | `#1374` | Batch 12 (this pack) |
| 2 | Website Overview Copy | `website-copy-en.md` | `#1312` | `#1378` |
| 3 | Getting Started | `getting-started-en.md` | `#1327` | `#1389` |
| 4 | Quickstart | `quickstart-en.md` | `#1327` | `#1389` |
| 5 | Install Guide | `install-en.md` | `#1319` | `#1380` |
| 6 | Download Guide | `download-en.md` | `#1326` | `#1387` |
| 7 | Offline Verification Guide | `verify-en.md` | `#1326` | `#1387` |
| 8 | Upgrade & Uninstall Guide | `upgrade-uninstall-en.md` | `#1326` | `#1387` |
| 9 | Frequently Asked Questions (FAQ) | `faq-en.md` | `#1319` | `#1380` |
| 10 | Troubleshooting | `troubleshooting-en.md` | `#1319` | `#1380` |

## 4. Concepts, Reference & Practical Guides (Themes 11–20)

| # | Theme | Verified EN Draft File | Draft PR | Pre-Apply PR |
| --- | --- | --- | --- | --- |
| 11 | CLI Quick Reference | `cli-quick-reference-en.md` | `#1327` | `#1389` |
| 12 | CLI Reference | `cli-reference-en.md` | `#1331` | `#1393` |
| 13 | Catalog Feed Reference (`pgextwin.catalog.feed/v1`) | `reference-catalog-feed-en.md` | `#1331` | `#1393` |
| 14 | JSON Output & Automation Reference | `api-json-automation-en.md` | `#1331` | `#1393` |
| 15 | Core Concepts | `concepts-en.md` | `#1328` | `#1391` |
| 16 | Architecture Overview | `architecture-overview-en.md` | `#1328` | `#1391` |
| 17 | Glossary | `glossary-en.md` | `#1328` | `#1391` |
| 18 | Use Cases | `use-cases-en.md` | `#1329` | `#1392` |
| 19 | Examples | `examples-en.md` | `#1329` | `#1392` |
| 20 | Recipes | `recipes-en.md` | `#1329` | `#1392` |

## 5. Releases, Lifecycle & Repository Standards (Themes 21–31)

| # | Theme | Verified EN Draft File | Draft PR | Pre-Apply PR |
| --- | --- | --- | --- | --- |
| 21 | Repository README (`build` / `catalog`) | `README.md` (`README-header-en.md`) | `#1312` | `#1375` |
| 22 | Release Notes | `release-notes-en-ja.md` | `#1312` | `#1375` |
| 23 | Changelog | `CHANGELOG_en.md` | `#1324` | `#1386` |
| 24 | Versioning Policy | `VERSIONING_en.md` | `#1324` | `#1386` |
| 25 | Deprecation Policy | `DEPRECATION_en.md` | `#1324` | `#1386` |
| 26 | Contributing Guide | `CONTRIBUTING.md` | `#1317` | `#1375` |
| 27 | Security Policy | `SECURITY.md` | `#1317` | `#1378` |
| 28 | Support Policy | `SUPPORT.md` | `#1317` | `#1378` |
| 29 | Code of Conduct | `CODE_OF_CONDUCT.md` | `#1321` | `#1382` |
| 30 | Issue Templates (Bug Report / Feature Request) | `bug_report_en.md`, `feature_request_en.md` | `#1321` | `#1382` |
| 31 | Pull Request Template | `PULL_REQUEST_TEMPLATE_en.md` | `#1321` | `#1382` |

## 6. Legal, Privacy, Accessibility & Extended Guides (Themes 32–34)

| # | Theme | Verified EN Draft File | Draft PR | Pre-Apply PR |
| --- | --- | --- | --- | --- |
| 32 | Privacy Notice | `privacy-en.md` | `#1322` | `#1385` |
| 33 | Terms of Use | `terms-en.md` | `#1322` | `#1385` |
| 34 | Accessibility Statement | `accessibility-en.md` | `#1322` | `#1385` |

- **Bilingual Edition**: Switch to `docs-hub-ja.md` for the Japanese Documentation Hub covering the same 34 required themes.
- **Extended Operational Guides (Companion Packs `#1332`–`#1373`)**: Additional specialized operational guides (covering migration, CI/CD, air-gapped transfers, Windows permissions, bastion hosts, clean-room sandboxes, FIM baselines, BitLocker/NTFS/ReFS storage, and community webinars) are staged separately from the 34 required themes and will be linked under `{{SITE_BASE_URL}}` once publication slugs are finalized.
- **Offline Help**: Run `pgextwin COMMAND --help` at any time on Windows to confirm supported flags locally.
