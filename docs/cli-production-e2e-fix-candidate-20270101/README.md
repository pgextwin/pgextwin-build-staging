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
- Preserves manual `workflow_dispatch`-only trigger, `permissions: contents: read`, and repository guard (`github.repository == 'pgextwin/catalog' && github.repository_id == '1512723737'`).

## 2. Readiness Check for Versioned Download (Aligned with PR #2106 CLI Spec)

- **Current published CLI (`cli-v1.0.0`)**: `site/en/docs/cli-reference.md` confirms `pgextwin download` does **not** yet accept `--version` / `--revision`.
- **Fail-closed versioned-download E2E hook (updated per review)**:
  - Parameterizes `cli_version` (default `'1.0.0'`) and adds `versioned_package`, `versioned_pg`, `versioned_version`, and `versioned_revision` (all empty by default except `versioned_pg: '19'`, so default `cli-v1.0.0` runs are unaffected).
  - **Fail-closed input guard**: If **any** of `versioned_package`, `versioned_version`, or `versioned_revision` is non-empty, **all three are required**. Partial inputs (package only, version only, revision omitted, or revision only) explicitly fail (`throw`) instead of silently skipping and passing, matching the `#2106` CLI contract where both `--version` and `--revision` are required.
  - When all three are provided, the workflow runs `download <pkg> --pg <pg> --arch x64 --version <ver> --revision <rev> --output ... --json` + `verify` and asserts `status == 'ok'`, `count == 1`, `items[0].version == <ver>`, and `items[0].packagingRevision == <rev>`.
