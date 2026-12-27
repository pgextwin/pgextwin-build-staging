# Operations Runbook

This guide describes a standard day-to-day operations runbook for administrators and operations teams using **pgextwin** to retrieve and verify PostgreSQL extension packages and standalone tools on Windows.

## Scope and Non-Invasive Boundary

`pgextwin` is strictly a non-invasive discovery, download, and verification CLI. Keep the following operational boundaries in mind when integrating it into your runbooks:

- Supported commands are `pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, and `pgextwin --version`.
- `pgextwin` never installs, upgrades, or uninstalls software, and never modifies a running PostgreSQL cluster, database, or Windows service.
- File placement into PostgreSQL directories, service restarts, and `CREATE EXTENSION` / `ALTER EXTENSION` steps remain under your organization's existing change-management procedures.

## Standard Operational Workflow

1. **Confirm CLI version and environment**
   Run `pgextwin --version` to record the CLI binary version used in the operational change ticket.

2. **Inspect available packages**
   Query the signed catalog feed before downloading artifacts:

   ```powershell
   pgextwin list --pg 17 --arch x64 --json
   ```

   Filter by `--origin` (`central`, `external`, `standalone`, or `all`) and `--category` (`extensions`, `spatial`, `tools`, or `drivers`) as needed. For single PostgreSQL-bound extensions, specify a numeric `--pg MAJOR` (`15`–`19`). Standalone tools are included only when no numeric major version is selected.

3. **Download into a fresh staging directory**
   Always download into a new folder inside an existing parent directory using ASCII letters, digits, hyphens (`-`), or underscores (`_`), avoiding Windows reserved device names:

   ```powershell
   pgextwin download <NAME> --pg 17 --arch x64 --output .\stage_pg17_x64 --json
   ```

   For bulk downloads with `--all`, always provide explicit `--origin` and `--arch` flags:

   ```powershell
   pgextwin download --all --origin central --pg 17 --arch x64 --output .\stage_central_pg17 --json
   ```

   Every download transfers and rechecks the original bytes. A receipt and signed feed proof are written into the target directory only when the entire selection succeeds.

4. **Verify the entire staging directory**
   Before handing artifacts over to deployment or change-control teams, run:

   ```powershell
   pgextwin verify .\stage_pg17_x64 --json
   ```

   `pgextwin verify` checks the entire directory with no architecture filter. Treat any non-zero exit status or verification mismatch as a hard stop.

5. **Record evidence and hand off**
   Archive the `--json` outputs from `list`, `download`, and `verify`, along with the target directory receipt, in your operational log before proceeding with your organization's deployment procedure.

## Routine Health Checks

- Re-run `pgextwin verify <DIR> --json` on archived staging bundles before reusing them in another environment.
- Confirm that `--pg MAJOR` matches the exact target PostgreSQL major version on each Windows host.
- Review `{{CHANGELOG_URL}}` and `{{RELEASE_NOTES_URL}}` before scheduling periodic package refreshes.

## Escalation and Related Guides

- For verification failures, broken downloads, or suspected security issues, switch immediately to `{{INCIDENT_RESPONSE_GUIDE_URL}}` and `{{SECURITY_POLICY_URL}}`.
- For planned PostgreSQL minor/major updates and staging cleanup, see `{{MAINTENANCE_GUIDE_URL}}`.
- For diagnostic tips and support channels, see `{{TROUBLESHOOTING_GUIDE_URL}}` and `{{SUPPORT_GUIDE_URL}}`.
