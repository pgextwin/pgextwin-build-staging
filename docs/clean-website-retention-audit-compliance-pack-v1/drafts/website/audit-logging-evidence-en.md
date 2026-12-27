# Audit Logging and Evidence Guide

This guide explains how organizations can build a tamper-evident audit trail around **pgextwin** staging, verification, and change-management workflows on Windows.

## Capturing Structured Evidence with `--json`

`pgextwin` does not maintain a hidden background daemon or centralized log server. Instead, administrators capture deterministic, machine-readable evidence directly from CLI invocations:

- **CLI binary version**: Record `pgextwin --version` at the start of every change ticket or CI job.
- **Catalog discovery snapshot**: Save `pgextwin list --pg <MAJOR> --arch <ARCH> --json` to document available packages and origins (`central`, `external`, `standalone`) before download.
- **Download record**: Save `pgextwin download ... --output <DIR> --json` alongside exit code `0`.
- **Whole-directory verification record**: Save `pgextwin verify <DIR> --json` before deployment. `pgextwin verify` validates the entire directory with no architecture filter.

## Preserving Bundle Receipts and Signed Feed Proofs

- A completion receipt and signed feed proof are saved inside `--output DIR` **only** when the entire `pgextwin download` selection succeeds.
- Store the staging directory read-only or in immutable artifact storage until your change-review window closes.
- Never alter, rename, or remove files inside a verified staging directory, as any modification invalidates subsequent `pgextwin verify <DIR>` checks.

## Integrating with Organizational Change Logs

Pair `pgextwin` evidence with your existing Windows and PostgreSQL operational logs (change ticket ID, operator identity, deployment timestamp, and PostgreSQL post-change smoke checks) so auditors can trace a deployed extension back to its verified staging receipt.

## Related Guides

- Supply-chain and audit verification overview: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- Signed feed, receipts, and proof format: `{{SIGNED_FEED_PROOFS_GUIDE_URL}}`
- Exit status and JSON output contract: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
- Data retention and privacy operations: `{{DATA_RETENTION_PRIVACY_GUIDE_URL}}`
