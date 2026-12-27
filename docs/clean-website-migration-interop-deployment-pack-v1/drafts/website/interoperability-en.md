# Interoperability Guide

Key compatibility and integration boundaries when combining `pgextwin` packages and CLI 1.0 (`{{CLI_RELEASE_VERSION}}`) with Windows PostgreSQL installations and automation tooling.

## 1. PostgreSQL Major-Version ABI Binding

PostgreSQL extension DLLs are compiled against a specific PostgreSQL major version (`15`–`19`). Always match `--pg MAJOR` to the exact major version of your target PostgreSQL server—never copy a DLL built for one major version into a different major version directory.

## 2. Architecture Alignment (`x64` vs. `x86`)

Match `--arch` (`x64` or `x86`) strictly to your PostgreSQL server binary architecture. When verifying a downloaded folder, note that `pgextwin verify DIR` checks the **entire directory** with **no architecture filter**, so keeping one architecture per output folder prevents accidental cross-architecture deployment.

## 3. Origin Boundaries (`central` / `external` / `standalone`)

- `central` and `external` PostgreSQL-bound packages require a numeric `--pg MAJOR` on single-package `pgextwin download NAME`.
- `standalone` tools are not bound to a PostgreSQL major version and are returned by `pgextwin list` / `pgextwin download` only when no numeric `--pg MAJOR` filter is specified.

## 4. Automation & CI Interoperability (`--json`)

PowerShell, CI/CD runners, and configuration management tools can integrate cleanly with `pgextwin` by passing `--json` to `pgextwin list`, `pgextwin download`, and `pgextwin verify DIR`, and gating deployment strictly on a zero exit code from `pgextwin verify DIR --json` (see API Reference: `{{API_REFERENCE_URL}}` and Compatibility: `{{COMPATIBILITY_URL}}`).
