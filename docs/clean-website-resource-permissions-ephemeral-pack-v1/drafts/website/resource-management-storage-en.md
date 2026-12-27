# Resource Management and Storage Planning Guide

This guide explains how to plan disk space, network bandwidth, and concurrency safely when staging and verifying **pgextwin** artifacts on Windows hosts.

## Scoping Downloads to Avoid Unnecessary Storage Use

`pgextwin` lets you narrow downloads cleanly so you only stage the binaries required by your Windows PostgreSQL hosts:

- **Targeted single-package downloads**: Prefer `pgextwin download <NAME> --pg <MAJOR> --arch <ARCH> --output <DIR> --json` when only specific extensions are needed.
- **Scoped bulk downloads**: When using `pgextwin download --all`, narrow scope explicitly with `--origin` (`central`, `external`, `standalone`, or `all`), `--pg` (`15`–`19` or `all`), `--arch` (`x64`, `x86`, or `all`), and `--category` (`extensions`, `spatial`, `tools`, or `drivers`).
- **Pre-check with `list`**: Run `pgextwin list ... --json` first to inspect the exact set of matching entries before allocating disk space for a bulk download.

## Staging Directory Allocation and Concurrency

- **Fresh folder per run**: `--output DIR` must be a new ASCII folder name (letters, digits, `-`, `_`; no Windows reserved device names) inside an existing parent directory. When running parallel jobs, give each job a unique directory name to prevent path collisions.
- **Keep parent paths short**: Place staging directories under a concise parent path (for example, `C:\pgextwin_stage`) to avoid Windows path-length limits.
- **Clean up partial runs**: Every download transfers and rechecks original bytes, writing the completion receipt and signed feed proof into `DIR` only when the entire selection succeeds. Delete incomplete folders after troubleshooting so failed runs do not accumulate on disk.

## Managing Staging Archive Retention

Because `pgextwin` never touches PostgreSQL data directories or background services, staging storage is completely isolated from database disks. Retain or prune older verified staging directories according to your organization's retention policy (see `{{DATA_RETENTION_PRIVACY_GUIDE_URL}}`).

## Related Guides

- Performance, tuning, and observability overview: `{{PERFORMANCE_OBSERVABILITY_GUIDE_URL}}`
- Windows permissions and least-privilege execution: `{{WINDOWS_PERMISSIONS_GUIDE_URL}}`
- Container, VM, and ephemeral environment usage: `{{CONTAINER_VM_EPHEMERAL_GUIDE_URL}}`
- Data retention and privacy operations: `{{DATA_RETENTION_PRIVACY_GUIDE_URL}}`
