# Operational Recipes

Repeatable end-to-end recipes combining `pgextwin` CLI 1.0 (`{{CLI_RELEASE_VERSION}}`) with safe Windows PostgreSQL administration practices.

## Recipe 1: Air-Gapped Transfer Bundle

1. On a connected workstation, download and verify into a new ASCII folder:
   ```powershell
   pgextwin download --all --origin central --pg 17 --arch x64 --output bundle_pg17_x64
   pgextwin verify bundle_pg17_x64 --json
   ```
2. Copy the entire `bundle_pg17_x64` directory (including its receipt and signed feed proof) to the offline Windows host.
3. On the offline host, re-run `pgextwin verify bundle_pg17_x64` to confirm no transfer corruption occurred.
4. Deploy verified files manually following the Install Guide (`{{INSTALL_GUIDE_URL}}`).

## Recipe 2: Pre-Staging Binaries Before a PostgreSQL Major Upgrade (PG 15–19)

1. Identify all extensions currently installed in your source cluster (`SELECT extname, extversion FROM pg_extension;`).
2. Stage target-major binaries in a dedicated new folder (for example, upgrading to PG 18):
   ```powershell
   pgextwin download NAME --pg 18 --arch x64 --output stage_pg18_x64
   pgextwin verify stage_pg18_x64
   ```
3. Complete file placement and SQL upgrade steps per the Upgrade & Uninstall Guide (`{{UPGRADE_UNINSTALL_GUIDE_URL}}`).

## Recipe 3: PowerShell Verification Gate in CI

```powershell
$verifyJson = pgextwin verify bundle_pg17_x64 --json
if ($LASTEXITCODE -ne 0) {
    Write-Error "pgextwin verify failed; aborting deployment."
    exit 1
}
$verifyJson | Out-File -Encoding utf8 verify-result.json
```

## Recipe 4: Recovering Safely From an Interrupted Download

Because `pgextwin` writes the receipt and signed feed proof into `DIR` only when the full selection succeeds, never deploy from a directory where `pgextwin verify DIR` fails or was interrupted. Choose a brand-new `--output NEW_DIR` folder name (ASCII letters/digits, `-`, `_`; no Windows reserved device names), re-run `pgextwin download`, and confirm `pgextwin verify NEW_DIR` succeeds.
