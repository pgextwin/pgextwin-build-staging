# Periodic Catalog Change Diffing & Release Watch Workflow

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

Operations teams managing Windows PostgreSQL fleets often want early visibility into catalog updates—such as newly published extension builds or expanded support across PostgreSQL majors `15`–`19`—without automatically downloading binaries on every check. This guide describes a lightweight, read-only catalog diffing workflow built on `pgextwin list --json`.

## 2. Capturing Scoped Catalog Snapshots

Use `pgextwin list --json` with explicit filter flags (`--origin`, `--pg`, `--arch`, and optional `--category` or `--query`) so each snapshot corresponds to an exact fleet profile:

```powershell
$stamp = Get-Date -Format "yyyyMMdd"
pgextwin list --origin central --pg 17 --arch x64 --json | Set-Content -Encoding utf8 ".\snapshots\central_pg17_x64_$stamp.json"
pgextwin list --origin standalone --pg all --arch x64 --json | Set-Content -Encoding utf8 ".\snapshots\standalone_x64_$stamp.json"
```

Because `pgextwin` reads no external config files and no custom `PGEXTWIN_*` environment variables, snapshot queries remain deterministic across hosts and scheduled runners. Note that `standalone` tools appear only when no numeric `--pg MAJOR` is specified.

## 3. Comparing Snapshots Deterministically

Before comparing two snapshots, store the `pgextwin --version` output alongside the snapshot directory so format changes across CLI upgrades are easy to spot. Then compare consecutive snapshots using `Compare-Object` in PowerShell or `jq -S` + `diff`:

```powershell
$prev = Get-Content -Encoding utf8 .\snapshots\central_pg17_x64_20261220.json
$curr = Get-Content -Encoding utf8 .\snapshots\central_pg17_x64_20261227.json
Compare-Object -ReferenceObject $prev -DifferenceObject $curr
```

If no differences appear, skip downloading altogether—saving bandwidth and avoiding unnecessary change tickets.

## 4. Promoting Approved Diffs to Scoped Staging

When a catalog diff surfaces a desired extension update or new package:

1. Review the changed entry with your DBA and change-advisory process (`{{CHANGE_APPROVAL_CHANNEL}}`).
2. Stage only the approved package (or approved `--all` scope with explicit `--origin` and `--arch`) into a brand-new `--output DIR` inside an existing parent directory (ASCII letters, digits, `-`, `_`; no Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`):

```powershell
pgextwin download postgis --origin central --pg 17 --arch x64 --output D:\staging\pg17_x64_diff_20261227 --json
pgextwin verify D:\staging\pg17_x64_diff_20261227 --json
```

3. Confirm the completion receipt and signed `pgextwin.catalog.feed/v1` proof exist inside `DIR`, and verify that `pgextwin verify DIR --json` validates the entire directory with zero errors.

## 5. Multi-Version Matrix Monitoring

Teams supporting multiple PostgreSQL majors (`15`–`19`) or both `x64` and `x86` architectures can run one `pgextwin list --json` command per `(origin, pg, arch)` cell and archive snapshots in version control or an internal artifact store (`{{SNAPSHOT_ARCHIVE_STORE}}`). Use `pgextwin list --help` to confirm supported filter flags (`--query`, `--origin`, `--pg`, `--arch`, `--category`, `--json`).

## 6. Operational Guardrails

- Keep catalog watching strictly read-only (`pgextwin list --json`) and separate from download credentials or staging approval.
- Never overwrite previous snapshot files; append the date stamp so historical diffs remain auditable.
- Gate every downstream deployment on `pgextwin verify DIR --json` after staging an approved diff.
