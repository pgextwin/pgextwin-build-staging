# Fact-Verification Table, Duplicate Absorption Map & Cross-Link Matrix (Batch 03: Install / FAQ / Troubleshooting)

## 1. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Field Checked | Source Evidence | Verification Status | Pre-Apply Action Taken |
| --- | --- | --- | --- | --- |
| `install-en`, `install-ja`, `faq-en`, `faq-ja`, `troubleshooting-en`, `troubleshooting-ja` | CLI 1.0 commands (`list`, `download`, `verify`, `--version`, `COMMAND --help`), feed format (`pgextwin.catalog.feed/v1`), `--pg` (`15`–`19`/`all`), `--arch` (`x64`/`x86`/`all`), `--origin` (`central`/`external`/`standalone`/`all`), `--category` (`extensions`/`spatial`/`tools`/`drivers`) | `pgextwin/catalog-clean-candidate/tools/registry-v1/README.md` (`74edabec2c13`) & PR `#1319` (`e707f34676e870b7c93085ada1f987dd0205c68d`) | **Verified** | Confirmed zero unsupported `install` subcommand; added explicit `pgextwin.catalog.feed/v1`, `pgextwin --version`, `pgextwin COMMAND --help`, and full reserved device name list (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`). |
| `install-en`, `install-ja`, `faq-en`, `faq-ja`, `troubleshooting-en`, `troubleshooting-ja` | Non-invasive boundary (no automatic PG mutation, no external config files, no custom `PGEXTWIN_*` env vars, receipt + signed feed proof written only on full success, `verify DIR` checks full dir with no arch filter) | `tools/registry-v1/README.md` (`74edabec2c13`) | **Verified** | Stated consistently across Install, FAQ, and Troubleshooting. |
| `faq-en`, `faq-ja` | 29 reviewed non-included items documented separately | PR `#1312` / Batch 02 `#1378` (`website-copy-en/ja.md`) | **Verified** | Cross-referenced to `website-copy-en/ja.md` (`#1378`). |
| All 6 docs | Website URLs & page slugs (`{{SITE}}en/install/`, `{{SITE}}en/faq/`, `{{SITE}}en/troubleshooting/` in `#1319`), CLI release tag, CLI binary URL/SHA-256, GitHub Issues/Discussions URLs | Phase B `0/2` (not yet published) | **Undetermined** | Standardized to `{{SITE_BASE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}`, `{{BUILD_ISSUES_URL}}`, `{{CATALOG_ISSUES_URL}}`, `{{DISCUSSIONS_URL}}` with explicit "web slug undetermined" notes (`null` in apply index). |

## 2. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Duplicate / Secondary Side (重複側の扱い) | Resolution Applied in Batch 03 |
| --- | --- | --- | --- |
| Detailed download/verify/upgrade-uninstall flags | `#1326` (`download-en/ja.md`, `verify-en/ja.md`, `upgrade-uninstall-en/ja.md`), `#1331` (`cli-reference-en/ja.md`) | `install-en/ja.md` (`#1319`) | Install keeps the concise 4-step end-to-end onboarding sequence and links to `#1326`/`#1327`/`#1331` for exhaustive option references. |
| Support escalation channels & required ticket fields | `#1378` (`SUPPORT.md` / `SUPPORT_ja.md`, Batch 02) | `troubleshooting-en/ja.md` (`#1319`) | Troubleshooting keeps self-service diagnosis steps and delegates issue-reporting templates/channels to `SUPPORT.md` / `SUPPORT_ja.md` (`#1378`). |
| Security vulnerability reporting | `#1378` (`SECURITY.md` / `SECURITY_ja.md`, Batch 02) | `troubleshooting-en/ja.md`, `faq-en/ja.md` | Both redirect security reports exclusively to `SECURITY.md` / `SECURITY_ja.md`. |
| Non-included 29-item list & overview copy | `#1378` (`website-copy-en/ja.md`, Batch 02) | `faq-en/ja.md` (`#1319`) | FAQ explains the policy briefly and points to `website-copy-en/ja.md` for the separate list. |
| Detailed third-party licensing & attribution inventory | `#1340` (Licensing / Attribution / Third-party Notices) | `faq-en/ja.md`, `install-en/ja.md` | Keep top-level PostgreSQL License vs. upstream notice summary and delegate full catalog to `#1340`. |
| Exhaustive error/exit codes & Windows Defender exclusions | `#1347` (Error Messages / Exit Status), `#1356` (Windows Defender & SmartScreen) | `troubleshooting-en/ja.md` (`#1319`) | Troubleshooting covers top CLI & PG loading failures and points to `#1347` / `#1356` for deep dives. |

## 3. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Document | EN↔JA Bilingual Pair Link | Batch 03 Cross-Links | Batch 01/02 & Docs Hub Links (Verified Filenames) |
| --- | --- | --- | --- |
| `drafts/website/install-en.md` | `install-ja.md` | `faq-en.md`, `troubleshooting-en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `website-copy-en.md` (`#1378`), `SUPPORT.md` (`#1378`) |
| `drafts/website/install-ja.md` | `install-en.md` | `faq-ja.md`, `troubleshooting-ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `website-copy-ja.md` (`#1378`), `SUPPORT_ja.md` (`#1378`) |
| `drafts/website/faq-en.md` | `faq-ja.md` | `install-en.md`, `troubleshooting-en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `website-copy-en.md` (`#1378`), `SECURITY.md` (`#1378`), `SUPPORT.md` (`#1378`) |
| `drafts/website/faq-ja.md` | `faq-en.md` | `install-ja.md`, `troubleshooting-ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `website-copy-ja.md` (`#1378`), `SECURITY_ja.md` (`#1378`), `SUPPORT_ja.md` (`#1378`) |
| `drafts/website/troubleshooting-en.md` | `troubleshooting-ja.md` | `install-en.md`, `faq-en.md` | `docs-hub-en.md` (`#1374`), `README.md` (`#1375`), `SECURITY.md` (`#1378`), `SUPPORT.md` (`#1378`) |
| `drafts/website/troubleshooting-ja.md` | `troubleshooting-en.md` | `install-ja.md`, `faq-ja.md` | `docs-hub-ja.md` (`#1374`), `README_ja.md` (`#1375`), `SECURITY_ja.md` (`#1378`), `SUPPORT_ja.md` (`#1378`) |
