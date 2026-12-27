# Performance Guide

Practical guidance for keeping `pgextwin` CLI 1.0 (`{{CLI_RELEASE_VERSION}}`) acquisition and verification fast, and for evaluating extension performance safely on Windows PostgreSQL servers.

> **Boundary Reminder:** `pgextwin` only downloads and verifies files locally. It does not run background agents or change PostgreSQL runtime settings.

## 1. Keep Downloads and Verification Scoped

- **Prefer narrow filters**: When you only need specific extensions, use `pgextwin download NAME --pg MAJOR --arch x64 --output DIR` instead of downloading every origin and major version.
- **Scope bulk downloads explicitly**: When using `pgextwin download --all`, narrow `--origin`, `--pg MAJOR`, `--arch`, and `--category` so `pgextwin verify DIR` (which checks the entire directory with no architecture filter) only hashes the files you actually intend to deploy.
- **Stage once, verify everywhere**: Download once on a staging workstation, distribute the verified output folder internally, and run `pgextwin verify DIR` locally on each target host to avoid redundant internet transfers.

## 2. Isolate Staging I/O From Live PostgreSQL Storage

Run `pgextwin download` and `pgextwin verify DIR` on a separate staging volume rather than the volume hosting PostgreSQL `PGDATA` or WAL files so byte-verification reads do not compete with production database I/O.

## 3. Benchmark Extensions Before Production Rollout

1. Measure baseline query latency and throughput on a staging Windows PostgreSQL instance before enabling a new extension.
2. Deploy verified files manually (`{{DEPLOYMENT_GUIDE_URL}}`) and enable the extension (`CREATE EXTENSION` / `shared_preload_libraries`).
3. Re-run representative workloads and compare metrics before promoting to production (see Tuning Guide: `{{WEBSITE_TUNING_EN_URL}}`).
