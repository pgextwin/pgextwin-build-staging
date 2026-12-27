# Step 5: Clean Catalog Initial Commit — Live Seed Verification & Reconciliation Audit Pack (`0/1 -> 1/1`)

## Overview
This pack records the live `gh api` seed verification and `#1186` reconciliation audit for **Step 5 (Clean Catalog Initial Commit)** targeting `pgextwin/catalog-clean-candidate` (repository ID `1512723737`, `private: true`).

### Key Live Finding (2026-12-27 JST)
Prior tracking listed `pgextwin/catalog-clean-candidate` as empty (`0` commits, `size: 0`). Live read-only verification via `gh api` on **2026-12-27 JST** confirmed that **the parentless initial root commit has already landed on `main`**:

| Field | Live Verified Value |
| --- | --- |
| Repository | `pgextwin/catalog-clean-candidate` (ID `1512723737`, `private: true`, `default_branch: main`) |
| Companion Clean Repo | `pgextwin/build-clean-candidate` (ID `1512723678`, `private: true`, root commit `aadcc6230ae7fe091911a60e540c5bc1b0620034`) |
| Live `main` HEAD | `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7` |
| Commit Parents | `0` (parentless root commit) |
| Author / Timestamp | `Muse` — committed `2026-12-27T00:59:23Z`, pushed `2026-12-27T00:59:27Z` (`2026-12-27 09:59:27 JST`) |
| Commit Message | `Initial clean catalog repository for PostgreSQL 15-19 extensions` |
| Tree Size / Diff | `57` blobs, `+12093 / -0` lines, `0` tags, `0` open PRs |
| Forbidden Paths | `0` (`workflow`, `.github/`, `catalog-latest`, `current.json`, `secret`, `token`, `staging`, `private`, `.sig`, `.asc`) |
| `site/data/not-included.json` | `17801` bytes, `29` items, SHA-256 `9e39d0033bba85bccb5da6ac75f4a769be854312259c1e0b03474a6da5cc0f8c` (exact match with `#1073` projection) |

## Reconciliation Against Prerequisite PR `#1186`
Prerequisite draft PR `#1186` (`muse/clean-pair-catalog-seed`, HEAD `21ed25cdaec66757631df97301deeadb342410fe`, `manifest.json` SHA-256 `1bb6103f93b9763f19d12f4775beebd0b984637c9cd155caf14e533b23bb9cbd`) defined a 58-file allowlist. Live comparison against `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7` (`57` blobs) shows:

- **51 / 57** live blobs match `#1186` `manifest.json` SHA-256 bit-for-bit.
- **6 / 57** live blobs carry updated content relative to `#1186` (`.gitignore`, `README.md`, `dotnet/src/PgExtWin.Cli/PgExtWin.Cli.csproj`, `dotnet/tests/PgExtWin.Contract.Tests/InstallCandidateTests.cs`, `tools/registry-v1/ACCEPTANCE.md`, `tools/registry-v1/README.md`).
- **1 / 58** `#1186` allowlist entry is omitted in live: `docs/cli-install-candidate-ja.md`.
- **0** extra/unexpected files exist in live (`ONLY IN LIVE: []`).

## Numerator & Abort Guard
- **Step 5 Clean Catalog Initial Commit**: **`0/1 -> 1/1`** (verified live at `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`).
- **NO-OVERWRITE / ABORT GUARD**: Because `pgextwin/catalog-clean-candidate` `main` is no longer empty, do **NOT** re-run `git init` + push or force-push an initial commit against `pgextwin/catalog-clean-candidate`.

## Pack Contents
1. `README.md` — Summary of live verification, `#1186` reconciliation, and abort guard.
2. `clean-catalog-initial-commit-seed-audit.json` — Machine-readable cryptographic audit and governance pins.
3. `verification-and-abort-runbook.md` — Read-only `gh api` re-verification commands and no-overwrite abort criteria.
4. `test_clean_catalog_initial_commit_seed_audit.py` — Offline `unittest` verification suite (`4/4 PASS`).

## Governance
- Draft PR to `pgextwin/pgextwin-build-staging` (base `main`) only.
- Zero pushes to `pgextwin/catalog-clean-candidate`, zero repo creation/renaming/visibility changes, zero formal inclusion/publication/signing/merging/mark-ready/workflow dispatch/external or upstream submission, and no `#930` NOTICE-bound ready restart.
