# Pull Request Template — English

> Bilingual pair: [日本語 (`PULL_REQUEST_TEMPLATE_ja.md`)](PULL_REQUEST_TEMPLATE_ja.md) | Docs Hub: `docs-hub-en.md` (web slug undetermined: `{{SITE_BASE_URL}}`)  
> Pre-application draft sourced from PR `#1321` (`46dcba6561066d221f3047c923b445aad23b63b6`) for `.github/PULL_REQUEST_TEMPLATE.md` (Phase B `0/2` maintained).

## 1. Summary

Briefly describe the change and link any related issue (see `issue-templates-en.md`).

## 2. Target Scope

- [ ] `pgextwin/build` (extension recipe / Windows `x64` patch / workflow / smoke test)
- [ ] `pgextwin/catalog` (CLI 1.0 / signed `pgextwin.catalog.feed/v1` tooling / bilingual website / docs)

## 3. Mandatory Checklist

- [ ] License files and third-party notices are verified and included (PostgreSQL License for original `pgextwin` files; upstream terms preserved per `CONTRIBUTING.md`, `#1375`).
- [ ] Upstream tag or commit pins and Windows `x64` compatibility patches are explicitly documented.
- [ ] Local unit tests or smoke tests pass for the affected PostgreSQL major versions (`15`–`19`) or CLI 1.0 commands (`pgextwin list` / `pgextwin download` / `pgextwin verify` / `pgextwin --version` / `pgextwin COMMAND --help`).
- [ ] No fabricated URLs, SHA-256 hashes, credentials, or private local paths are introduced.
- [ ] Security vulnerabilities are NOT disclosed in this PR (follow `SECURITY.md`, `#1378`).
- [ ] Participation follows `CODE_OF_CONDUCT.md`.

## 4. Related Documentation

- **Code of Conduct & Issue Templates**: `CODE_OF_CONDUCT.md`, `issue-templates-en.md`
- **Repository README & Contributing**: `README.md`, `CONTRIBUTING.md` (`#1375`), `SECURITY.md` (`#1378`)
- **Documentation Hub**: `docs-hub-en.md` (`#1374`, web slug undetermined: `{{SITE_BASE_URL}}`)
