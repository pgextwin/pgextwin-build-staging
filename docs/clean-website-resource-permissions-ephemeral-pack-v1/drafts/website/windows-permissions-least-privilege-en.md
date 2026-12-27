# Windows Permissions and Least-Privilege Execution Guide

This guide describes how to run **pgextwin** under standard, non-elevated Windows accounts and keep staging permissions cleanly separated from PostgreSQL service privileges.

## Running Without Administrator Elevation

Because `pgextwin` is strictly non-invasive (`list`, `download`, `verify`, `COMMAND --help`, `--version`), it never writes to `Program Files`, never modifies the Windows Registry, and never controls Windows services:

- **No UAC elevation required**: Run `pgextwin` under a standard Windows user or dedicated non-privileged automation account.
- **Minimal file-system permissions**:
  - `pgextwin list`: Read/execute access to the `pgextwin` binary (and outbound HTTPS access for online catalog queries).
  - `pgextwin download`: Write/create-folder permission only inside the existing parent directory of `--output DIR`.
  - `pgextwin verify DIR`: Read-only access across the entire target directory `DIR` (`verify` checks the entire directory with no architecture filter).

## Separating Staging from PostgreSQL Service Accounts

1. **Dedicated staging parent directory**: Grant write access to your staging operator or CI runner account only on the staging parent folder, not on PostgreSQL installation or data directories.
2. **Read-only handoff**: After `pgextwin verify <DIR> --json` exits with `0`, mark `<DIR>` read-only or transfer it to an immutable artifact location before privileged deployment personnel apply files into PostgreSQL.
3. **Never share credentials**: `pgextwin` never connects to PostgreSQL, so never pass database superuser credentials into the staging environment.

## Related Guides

- Resource management and storage planning: `{{RESOURCE_MANAGEMENT_GUIDE_URL}}`
- Supply-chain and audit verification: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- Operations runbook: `{{OPERATIONS_RUNBOOK_URL}}`
- Compliance and regulatory mapping: `{{COMPLIANCE_MAPPING_GUIDE_URL}}`
