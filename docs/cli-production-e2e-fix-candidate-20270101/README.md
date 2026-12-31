# CLI Production E2E Fix Candidate (2027-01-01)

- **Status**: Staging draft candidate only (not applied to `pgextwin/catalog`, not merged, not published)
- **Target Repository & Base Commit**: `pgextwin/catalog` @ `ea8a8715b4ecfb2584d6df335e077994287a4fce`
- **Target File**: `.github/workflows/cli-production-e2e.yml`

## 1. Aligning Workflow Description, Defaults, and Full-Catalog Checks with 369 Assets

Mechanical count from `pgextwin/catalog` `registry/current.json` (`ea8a8715b4ecfb2584d6df335e077994287a4fce`):
- Raw assets: `373` (`347` central + `23` external + `3` standalone)
- Official-first priority-deduped assets: **`369`** (`343` central + `26` external/standalone), excluding **`4`** `pg_show_plans` PG15–18 central overlaps where `cybertec` external (`priority: 10`) takes precedence over `pgextwin-build` central (`priority: 20`).

Changes in `cli-production-e2e.yml.patch`:
- Updates `download_all.description` from stale `322 assets` to `369 official-first assets: 343 central + 26 external/standalone, excluding 4 pg_show_plans PG15-18 overlaps`.
- Changes `download_all.default` from `false` to `true` so `workflow_dispatch` runs full 369-asset `download --all` + `verify` by default (while still allowing `download_all: false` for fast single-package `hypopg` PG18 smoke when explicitly requested).
- Adds JSON count assertions grounded in `tools/registry-v1/schema/cli-result-v1.schema.json`:
  - `list --origin all --pg all --arch all --json`: `status == 'ok'`, `count == 369`, central `343`, non-central `26`.
  - `download --all ... --json` and `verify ... --json`: `status == 'ok'`, `count == 369`.
- Preserves the existing repository guard (`github.repository == 'pgextwin/catalog' && github.repository_id == '1512723737'`).

## 2. Readiness Check for Versioned Download (dot's In-Progress Feature)

- **Current published CLI (`cli-v1.0.0`)**: `site/en/docs/cli-reference.md` confirms `pgextwin download` does **not** yet accept `--version` / `--revision`, and the existing workflow hardcodes `cli-v1.0.0` with no versioned-download inputs.
- **How the candidate prepares E2E without breaking `cli-v1.0.0`**:
  - Parameterizes `cli_version` (default `'1.0.0'`) so a subsequent CLI release containing dot's versioned-download feature can be targeted directly via dispatch input.
  - Adds opt-in inputs `versioned_package` (default `''`), `versioned_pg` (default `'19'`), `versioned_version` (default `''`), and `versioned_revision` (default `''`). Because `versioned_package` and `versioned_version` default to empty, current `cli-v1.0.0` runs are unaffected.
  - When populated, the workflow invokes `download <pkg> --pg <pg> --version <ver> [--revision <rev>] --output ... --json` + `verify`, and asserts `count == 1`, `items[0].version == <ver>`, and (if given) `items[0].packagingRevision == <rev>`.
  - **Pre-enable sync point with dot**: Verify that the final CLI flag names (`--version`, optional `--revision`) match dot's merged CLI implementation before enabling versioned E2E inputs on a post-`1.0.0` CLI tag.
