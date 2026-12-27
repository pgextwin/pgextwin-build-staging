# Architecture Overview — pgextwin

- Language: English | [日本語](architecture-overview-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; final repository URLs, CLI release version, and website URL/slug undetermined)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1328` (`docs/clean-website-concepts-architecture-glossary-pack-v1/drafts/website/architecture-overview-en.md`)

`pgextwin` separates binary production, catalog distribution, and local client verification into three distinct layers so administrators can audit and verify every package before touching a PostgreSQL server.

## 1. Three-Layer Separation

1. **Build Layer** (clean staging candidate: `pgextwin/build-clean-candidate`; public URL `{{BUILD_REPO_URL}}` undetermined prior to Phase B):
   - Produces Windows binaries per supported PostgreSQL major version (`15`–`19`) and target architecture (`x64` / `x86`).
2. **Catalog & Signed Feed Layer** (clean staging candidate: `pgextwin/catalog-clean-candidate`; public URLs `{{CATALOG_REPO_URL}}` / `{{SITE_BASE_URL}}` undetermined prior to Phase B):
   - Publishes package metadata across origins (`central`, `external`, `standalone`) and categories (`extensions`, `spatial`, `tools`, `drivers`), backed by the signed feed contract `pgextwin.catalog.feed/v1`.
3. **Local CLI Layer (`pgextwin`)** (`{{CLI_RELEASE_VERSION}}`, undetermined prior to Phase B):
   - Runs locally on Windows with a minimal, auditable CLI 1.0 command surface:
     - `pgextwin list` — queries catalog metadata (`--query`, `--origin`, `--pg`, `--arch`, `--category`, `--json`)
     - `pgextwin download` — fetches a single package (`NAME`) or bulk selection (`--all`), rechecking original bytes
     - `pgextwin verify DIR` — verifies the entire output directory with no architecture filter against the saved receipt and signed feed proof
     - `pgextwin COMMAND --help` / `pgextwin --version`

## 2. End-to-End Verification Flow

1. Administrator queries available slots via `pgextwin list`.
2. `pgextwin download` transfers and rechecks original file bytes into a brand-new `--output DIR` folder.
3. Only if the entire selection succeeds does `pgextwin` write the receipt and signed `pgextwin.catalog.feed/v1` proof into `DIR`.
4. `pgextwin verify DIR [--json]` can be re-run offline or in CI at any time to confirm directory integrity before deployment.

## 3. Operational Boundary (What pgextwin Does Not Touch)

`pgextwin` stops at a verified local directory. It never modifies `postgresql.conf`, `shared_preload_libraries`, PostgreSQL service state, installation directories, Windows Registry, external config files, or database schemas. Manual file placement (`install-en.md`) and SQL lifecycle operations (`ALTER EXTENSION` / `DROP EXTENSION`, see `upgrade-uninstall-en.md`) remain explicitly controlled by the database administrator.

## 4. Related Documents

- Bilingual pair: [アーキテクチャ概要 (JA)](architecture-overview-ja.md)
- Companion conceptual guides: [Core Concepts](concepts-en.md) | [Glossary](glossary-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `README.md` | `getting-started-en.md` | `download-en.md` | `verify-en.md` | `install-en.md` | `upgrade-uninstall-en.md` | `SECURITY.md`
