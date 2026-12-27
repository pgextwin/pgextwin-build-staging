# Single-Package vs. Bulk Download (`--all`) Decision Guide

Last updated: {{LAST_UPDATED_DATE}}

`pgextwin download` supports two distinct acquisition modes: single-package staging (`download NAME`) and bulk selection staging (`download --all`). Choosing the right mode keeps staging folders minimal, predictable, and easy to verify.

## Comparing the Two Modes

- **Single-package mode**:
  `pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]`
  - Requires a numeric `--pg MAJOR` (`15`–`19`) for PostgreSQL-bound packages.
  - Best for developer workstations, targeted hotfix validation, or minimal production servers that need only one or two known extensions.
- **Bulk mode (`--all`)**:
  `pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]`
  - Requires explicit `--origin` (`central`, `external`, `standalone`, `all`) and `--arch` (`x64`, `x86`, `all`).
  - Best for internal mirrors, offline media creation, or fleet-wide baseline bundles.

## Examples of Both Workflows

```powershell
# Single-package staging
pgextwin download postgis --pg 17 --arch x64 --output .\stage-pg17-x64-postgis
pgextwin verify .\stage-pg17-x64-postgis

# Bulk category-scoped staging
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output .\stage-pg17-x64-central-ext
pgextwin verify .\stage-pg17-x64-central-ext
```

## Atomic Completion & `standalone` Selection Rules

In both modes, `pgextwin download` rechecks downloaded bytes and writes the completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) into `--output DIR` only when the **entire** selection succeeds. If a single item fails during a wide `--all` run, narrow the scope with `--origin` and `--category` (or switch to `download NAME`) and stage into a brand-new `--output DIR`.

Remember that `standalone` tools are included only when no numeric `--pg MAJOR` is selected; stage `standalone` tools separately from numeric PostgreSQL major bundles.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
