# Installation Guide — pgextwin (Windows x64)

[日本語](install-ja.md)

> Draft for Phase B public cutover (`{{SITE}}en/install/`). Grounded in `tools/registry-v1/README.md` (`74edabec2c13`).

## Prerequisites

- **OS**: Windows x64
- **PostgreSQL**: Installed PostgreSQL 15, 16, 17, 18, or 19 (Windows x64)
- **CLI**: `pgextwin.exe` (`{{CLI_VERSION}}`) downloaded from `{{CLI_EXE_URL}}` and verified against SHA-256 `{{CLI_SHA256}}`

## Step 1: Discover Matching Packages

List extensions for your PostgreSQL major version (for example, PostgreSQL 17):

```powershell
pgextwin list --pg 17 --arch x64
```

You can also filter by `--query TEXT`, `--origin central|external|standalone|all`, `--category extensions|spatial|tools|drivers`, or output machine-readable JSON with `--json`.

## Step 2: Download Verified Archives

Download a single extension into a new folder name under an existing parent directory:

```powershell
pgextwin download <extension_name> --pg 17 --arch x64 --output .\pgextwin-pg17
```

Or download a bulk selection (bulk requires explicit `--arch x64|x86|all` and `--origin`):

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\pgextwin-central-pg17
```

> **Note**: Per the CLI 1.0 contract, `pgextwin` never modifies your PostgreSQL installation or database automatically. Every download rechecks original bytes and writes its receipt and signed feed proof into the output directory upon full success.

## Step 3: Verify the Downloaded Directory

Verify all files, receipts, and feed proofs before copying anything into PostgreSQL:

```powershell
pgextwin verify .\pgextwin-pg17
```

## Step 4: Deploy to PostgreSQL and Enable

1. Review the package's `README`, license files, and third-party notices inside the verified archive.
2. Copy the extension files (`lib\`, `share\extension\`, etc.) into your matching PostgreSQL installation directory (restart PostgreSQL if the extension requires `shared_preload_libraries`).
3. Connect with `psql` and run `CREATE EXTENSION <extension_name>;`.
