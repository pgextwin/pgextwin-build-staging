# Architecture Overview

`pgextwin` separates binary production, catalog distribution, and local client verification into three distinct layers so administrators can audit and verify every package before touching a PostgreSQL server.

## 1. Three-Layer Separation

1. **Build Layer** (`{{BUILD_REPO_URL}}`, final public URL confirmed post-G1):
   - Produces Windows binaries per supported PostgreSQL major version (`15`–`19`) and target architecture (`x64` / `x86`).
2. **Catalog & Signed Feed Layer** (`{{CATALOG_REPO_URL}}` / `{{WEBSITE_BASE_URL}}`, final public URLs confirmed post-G1):
   - Publishes package metadata across origins (`central`, `external`, `standalone`) and categories (`extensions`, `spatial`, `tools`, `drivers`), backed by a signed feed (`{{SIGNED_FEED_SPEC_URL}}`).
3. **Local CLI Layer (`pgextwin`)** (`{{CLI_RELEASE_VERSION}}`):
   - Runs locally on Windows with a minimal, auditable CLI 1.0 command surface:
     - `pgextwin list` — queries catalog metadata (`--query`, `--origin`, `--pg`, `--arch`, `--category`, `--json`)
     - `pgextwin download` — fetches a single package (`NAME`) or bulk selection (`--all`), rechecking original bytes
     - `pgextwin verify DIR` — verifies the entire output directory with no architecture filter against the saved receipt and signed feed proof
     - `pgextwin COMMAND --help` / `pgextwin --version`

## 2. End-to-End Verification Flow

1. Administrator queries available slots via `pgextwin list`.
2. `pgextwin download` transfers and rechecks original file bytes into a brand-new `--output DIR` folder.
3. Only if the entire selection succeeds does `pgextwin` write the receipt and signed feed proof into `DIR`.
4. `pgextwin verify DIR [--json]` can be re-run offline or in CI at any time to confirm directory integrity before deployment.

## 3. Operational Boundary (What pgextwin Does Not Touch)

`pgextwin` stops at a verified local directory. It never modifies `postgresql.conf`, `shared_preload_libraries`, PostgreSQL service state, installation directories, or database schemas. Manual file placement (`{{INSTALL_GUIDE_URL}}`) and SQL lifecycle operations (`ALTER EXTENSION` / `DROP EXTENSION`, see `{{UPGRADE_UNINSTALL_GUIDE_URL}}`) remain explicitly controlled by the database administrator.
