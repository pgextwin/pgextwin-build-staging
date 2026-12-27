# pgextwin build

> Bilingual pair: [日本語 (`README_ja.md`)](README_ja.md) | Docs Hub: `docs-hub-en.md` (web slug undetermined: `{{SITE_BASE_URL}}`)  
> Pre-application draft for Phase B public cutover of `pgextwin/build-clean-candidate` (ID `1512723678`, snapshot HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`). Do not publish until Phase B cutover (`0/2`) completes.

## 1. Overview

`pgextwin` builds and verifies selected PostgreSQL `15`–`19` extensions for Windows `x64`, distributed alongside a signed `pgextwin.catalog.feed/v1` catalog and a non-invasive Windows CLI (`pgextwin`). Choose packages matching your PostgreSQL major version and verify every staged directory offline with `pgextwin verify DIR` before deploying into a PostgreSQL instance.

## 2. Quick CLI Orientation (CLI 1.0)

`pgextwin` is strictly non-invasive: it lists, downloads, and verifies packages into a brand-new `--output DIR` without modifying PostgreSQL installations, Windows services, the Windows Registry, external configuration files, or custom `PGEXTWIN_*` environment variables.

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

For full command syntax, `--all` bulk flags, `standalone` tools, and `--json` usage, see `docs-hub-en.md` (`#1374`), `quickstart-en.md` (`#1327`), and `cli-reference-en.md` (`#1331`), or run `pgextwin COMMAND --help`.

## 3. Scope and Verification Boundary

- **Central build target**: Windows `x64` for PostgreSQL `15`, `16`, `17`, `18`, and `19` (CLI catalog filtering also supports `--arch x64|x86|all` and `standalone` tools when no numeric `--pg MAJOR` is selected).
- **Atomic staging proof**: Each completed `pgextwin download` writes a completion receipt and signed `pgextwin.catalog.feed/v1` proof into `--output DIR`; `pgextwin verify DIR` validates the entire directory offline with no architecture filter.
- **Upstream stewardship**: Upstream projects maintain the extensions themselves; `pgextwin` packages and tests Windows builds while preserving upstream licenses and third-party notices.

## 4. Related Documentation

- **Release Notes**: `release-notes-en.md` (published release tag/URL undetermined: `{{BUILD_RELEASES_URL}}`)
- **Contributing Guide**: [CONTRIBUTING.md](CONTRIBUTING.md)
- **Security & Support Policies**: `SECURITY.md`, `SUPPORT.md` (`#1317`)
- **Documentation Hub**: `docs-hub-en.md` (`#1374`, public URL undetermined: `{{SITE_BASE_URL}}`)

## 5. License and Third-Party Notices

Original `pgextwin` build tooling and documentation are licensed under the PostgreSQL License (`LICENSE`). Third-party extensions, bundled libraries, and upstream-derived patches retain their own license terms and required notices; see `THIRD-PARTY-NOTICES.md` (detailed attribution policy is maintained in `#1340`).
