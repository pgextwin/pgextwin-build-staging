# High Availability Guide

Practices for keeping primary and standby Windows PostgreSQL nodes binary-consistent when deploying extensions verified with `pgextwin` (`{{CLI_RELEASE_VERSION}}`).

> **Boundary Reminder:** `pgextwin` only downloads and verifies files into local directories; replication configuration, failover orchestration, and service restarts remain under administrator control.

## 1. Distribute One Verified Bundle Across All Nodes

1. Stage a single verified output folder for your cluster's PostgreSQL major version (`15`–`19`) and architecture (`x64`/`x86`):
   ```powershell
   pgextwin download --all --origin central --pg 17 --arch x64 --output ha_pg17_x64
   pgextwin verify ha_pg17_x64 --json
   ```
2. Copy that exact `ha_pg17_x64` folder (with its receipt and signed feed proof) to the primary and every standby node, and re-run `pgextwin verify ha_pg17_x64` locally on each node before deploying files.

## 2. Maintain Primary/Standby Parity

- Ensure every standby has the exact same extension DLL, `.control`, and `.sql` files and matching `shared_preload_libraries` configuration as the primary so failover never fails on missing libraries.
- When updating an extension, deploy verified files to standby nodes first (restarting standby services as needed and confirming replication catches up), then deploy to the primary, and run `ALTER EXTENSION <name> UPDATE;` once on the primary so SQL catalog updates replicate cleanly (see Upgrade & Uninstall Guide: `{{UPGRADE_UNINSTALL_GUIDE_URL}}` and Deployment Guide: `{{DEPLOYMENT_GUIDE_URL}}`).
