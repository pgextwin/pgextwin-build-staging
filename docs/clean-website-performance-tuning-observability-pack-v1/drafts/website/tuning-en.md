# Tuning Guide

Safe manual configuration and tuning guidelines for Windows PostgreSQL servers running extensions deployed from verified `pgextwin` packages (`{{CLI_RELEASE_VERSION}}`).

> **Reminder:** `pgextwin` never edits `postgresql.conf` or `postgresql.auto.conf`. Every configuration change below is applied and validated manually by the administrator.

## 1. Managing `shared_preload_libraries`

- Only add extensions that explicitly require preloading to `shared_preload_libraries`.
- Back up `postgresql.conf` before editing, verify the target extension DLL matches your PostgreSQL major version (`15`–`19`) and architecture (`x64`/`x86`), and schedule a controlled PostgreSQL Windows service restart.
- Keep the list minimal: unnecessary preloaded libraries increase startup time and per-backend memory footprint.

## 2. Memory and Worker Budgets

- Review `shared_buffers`, `work_mem`, and `max_worker_processes` against your Windows host RAM and CPU capacity when enabling extensions that allocate shared memory or spawn background workers.
- Avoid applying arbitrary universal numbers; adjust one parameter at a time in staging and verify behavior under representative load.

## 3. Staging Folder Hygiene for Repeatability

Keep separate verified `--output DIR` folders per PostgreSQL major version and architecture (following ASCII naming rules: letters, digits, `-`, `_`; no Windows reserved device names) so configuration rollbacks and re-verification via `pgextwin verify DIR` remain fast and unambiguous.

See also: Observability Guide (`{{WEBSITE_OBSERVABILITY_EN_URL}}`) and Troubleshooting (`{{TROUBLESHOOTING_URL}}`).
