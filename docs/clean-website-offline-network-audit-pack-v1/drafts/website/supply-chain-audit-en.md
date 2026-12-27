# Supply-Chain and Audit Verification Guide

This guide explains how security teams, auditors, and platform engineers can verify artifact provenance and maintain auditable evidence when using **pgextwin** on Windows.

## Integrity Guarantees in CLI 1.0

`pgextwin` is designed around verifiable, non-invasive artifact retrieval:

- **Signed catalog feed**: Package metadata is distributed inside a signed catalog feed envelope (`pgextwin.catalog.feed/v1`).
- **Original-byte verification on download**: Every `pgextwin download` transfers and rechecks original bytes before finalizing.
- **Complete-selection receipt and proof**: A receipt and signed feed proof are written into `--output DIR` only when the entire requested selection succeeds. Partial or interrupted downloads do not produce a valid completion receipt.
- **Whole-directory verification**: `pgextwin verify DIR --json` validates the entire directory with no architecture filter, enabling independent verification before deployment.

## Recommended Audit Evidence Package

For internal change-control or compliance audits, archive the following records for each staging bundle:

1. Output of `pgextwin --version` confirming the exact CLI binary used.
2. Machine-readable JSON logs from:
   - `pgextwin list ... --json` (catalog state observed before retrieval)
   - `pgextwin download ... --output <DIR> --json` (selection scope, origin, PG major version, and architecture)
   - `pgextwin verify <DIR> --json` (post-download and pre-deployment verification result)
3. The receipt and signed feed proof files stored inside `<DIR>`.
4. License and third-party notice review records corresponding to the selected packages (see `{{LICENSING_GUIDE_URL}}`).

## Handling Holds, Unverified Artifacts, and Security Reports

- **HOLD or unlisted packages**: If a package is held due to pending build, smoke, or license verification, do not bypass `pgextwin` with unverified binaries. Wait for an updated signed catalog entry or evaluate approved alternatives.
- **Verification failures**: Quarantine the staging directory immediately and follow `{{INCIDENT_RESPONSE_GUIDE_URL}}`.
- **Suspected tampering or vulnerabilities**: Report privately following `{{SECURITY_POLICY_URL}}` rather than posting sensitive details publicly.

## Related Guides

- Licensing, attribution, and third-party notices: `{{LICENSING_GUIDE_URL}}`
- Security vulnerability reporting policy: `{{SECURITY_POLICY_URL}}`
- Incident response procedures: `{{INCIDENT_RESPONSE_GUIDE_URL}}`
- Offline and air-gapped verification workflow: `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`
