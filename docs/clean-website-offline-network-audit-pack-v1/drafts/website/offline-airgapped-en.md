# Offline and Air-Gapped Usage Guide

This guide explains how to stage, transfer, and verify **pgextwin** packages for Windows PostgreSQL hosts operating in offline or air-gapped networks.

## Two-Stage Transfer Model

Because `pgextwin` is strictly a non-invasive discovery, download, and verification CLI, offline deployments follow a clean separation between an internet-connected staging workstation and the isolated target host:

1. **Stage on an internet-connected Windows machine**:
   - Inspect available packages with `pgextwin list --pg <MAJOR> --arch <ARCH> --json`.
   - Download into a brand-new ASCII folder name (letters, digits, `-`, `_`; no Windows reserved device names) inside an existing parent directory:

     ```powershell
     pgextwin download <NAME> --pg 17 --arch x64 --output .\offline_stage_pg17 --json
     ```

   - For bulk staging with `--all`, explicitly specify `--origin` (`central`, `external`, `standalone`, or `all`) and `--arch` (`x64`, `x86`, or `all`):

     ```powershell
     pgextwin download --all --origin central --pg 17 --arch x64 --output .\offline_central_pg17 --json
     ```

2. **Verify before transfer**:
   Run `pgextwin verify .\offline_stage_pg17 --json` on the staging machine. A receipt and signed feed proof are saved into the directory only when the entire selection succeeds.

3. **Transfer the complete staging directory**:
   Move the entire staging directory intact—including all downloaded package files, the receipt, and the signed feed proof—across your approved offline transfer medium.

4. **Re-verify inside the air-gapped network**:
   On the isolated Windows host, run:

   ```powershell
   pgextwin verify .\offline_stage_pg17 --json
   ```

   `pgextwin verify` checks the entire directory with no architecture filter. Treat any verification failure as a hard stop and do not deploy the files.

## Important Constraints for Offline Staging

- Specify a numeric `--pg MAJOR` (`15`–`19`) for single PostgreSQL-bound extensions. Standalone tools are included only when no numeric major version is selected.
- Do not edit, rename, or remove individual files inside the staging directory before verification, as modifying directory contents invalidates the bundle check.
- `pgextwin` never installs, upgrades, or uninstalls packages or alters PostgreSQL; apply verified files using your organization's internal deployment procedure.

## Related Guides

- Corporate proxy and firewall considerations: `{{PROXY_NETWORKING_GUIDE_URL}}`
- Supply-chain and audit verification: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- Standard download and verify workflow: `{{DOWNLOAD_VERIFY_GUIDE_URL}}`
- Day-to-day operational runbook: `{{OPERATIONS_RUNBOOK_URL}}`
