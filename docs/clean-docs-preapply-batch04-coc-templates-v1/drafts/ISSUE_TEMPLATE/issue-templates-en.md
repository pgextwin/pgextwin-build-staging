# Issue Templates — English (Bug Report & Feature / Extension Request)

> Bilingual pair: [日本語 (`issue-templates-ja.md`)](issue-templates-ja.md) | Docs Hub: `docs-hub-en.md` (web slug undetermined: `{{SITE_BASE_URL}}`)  
> Pre-application draft consolidating PR `#1321` (`bug_report_en.md` and `feature_request_en.md`) for `.github/ISSUE_TEMPLATE/` in `pgextwin/build-clean-candidate` and `pgextwin/catalog-clean-candidate` (Phase B `0/2` maintained).

## 1. Template A: Bug Report (`.github/ISSUE_TEMPLATE/bug_report_en.md`)

> **Security notice**: Do NOT report security vulnerabilities here. Follow `SECURITY.md` (`#1378`).  
> Before filing, review `troubleshooting-en.md` (`#1380`) and `SUPPORT.md` (`#1378`).

- **Summary**: Concise description of the build, packaging, CLI, or `pgextwin.catalog.feed/v1` catalog issue.
- **Environment**:
  - Windows version and architecture (`x64` / `x86`)
  - PostgreSQL major and minor version (`15` / `16` / `17` / `18` / `19`)
  - `pgextwin --version` (`{{CLI_RELEASE_TAG}}`, if applicable)
  - Extension name, version, and package origin (`central` / `external` / `standalone`)
- **Reproduction Steps**:
  1. Exact command run (`pgextwin list` / `pgextwin download` / `pgextwin verify` / `CREATE EXTENSION ...`)
  2. Observed error output and exit code
  3. Expected behavior
- **Verification Status**: Did `pgextwin verify DIR --json` pass? (`Yes` / `No` / `N/A`)

## 2. Template B: Feature / Extension Request (`.github/ISSUE_TEMPLATE/feature_request_en.md`)

- **Pre-Check**:
  - [ ] I checked the catalog's **Non-included** list (29 reviewed items; see `website-copy-en.md`, `#1378`) to confirm this item is not already documented as excluded.
- **Summary**: Describe the requested extension, CLI capability, or catalog improvement.
- **Upstream & License Details (for Extension Requests)**:
  - Upstream repository / official URL
  - Upstream license (SPDX identifier and license file path)
  - Target PostgreSQL major versions (`15` / `16` / `17` / `18` / `19`)
  - Known Windows `x64` / MSVC build requirements or bundled dependencies
- **Motivation**: Why this addition helps Windows PostgreSQL users.

## 3. Related Documentation

- **Code of Conduct & Pull Request Template**: `CODE_OF_CONDUCT.md`, `PULL_REQUEST_TEMPLATE_en.md`
- **Contributing, Security & Support**: `CONTRIBUTING.md` (`#1375`), `SECURITY.md`, `SUPPORT.md` (`#1378`), `troubleshooting-en.md` (`#1380`)
- **Documentation Hub**: `docs-hub-en.md` (`#1374`, web slug undetermined: `{{SITE_BASE_URL}}`)
