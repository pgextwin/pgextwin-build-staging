# Observability Guide

How to audit `pgextwin` CLI 1.0 (`{{CLI_RELEASE_VERSION}}`) acquisition/verification runs and monitor PostgreSQL extension health on Windows.

> **No Background Telemetry:** `pgextwin` runs strictly on demand during `list`, `download`, and `verify` invocations. It collects no background telemetry from your PostgreSQL servers.

## 1. Auditing CLI Runs With `--json` and Receipts

- Pass `--json` to `pgextwin list`, `pgextwin download`, and `pgextwin verify DIR` in automation to record structured logs (`{{API_REFERENCE_URL}}`):
  ```powershell
  pgextwin verify DIR --json
  ```
- Archive each output folder's saved **receipt** and **signed feed proof** (written into `DIR` only when the full download selection succeeds) as deployment audit evidence.
- Treat any non-zero exit code from `pgextwin verify DIR --json` as an immediate deployment blocker (`{{VERIFY_GUIDE_URL}}`).

## 2. Verifying Runtime State in PostgreSQL

After manual deployment and service restart, confirm active extensions and live session health using standard PostgreSQL views:

```sql
SELECT extname, extversion FROM pg_extension ORDER BY extname;
SELECT pid, usename, state, wait_event_type, wait_event FROM pg_stat_activity;
```

## 3. Checking Windows & PostgreSQL Logs

Inspect PostgreSQL server log files and the Windows Event Log immediately after restarting the PostgreSQL service to verify that preloaded extension DLLs initialized cleanly with no missing-dependency or ABI mismatch errors (see Troubleshooting: `{{TROUBLESHOOTING_URL}}`).
