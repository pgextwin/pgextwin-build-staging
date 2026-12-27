# Data Retention and Privacy Operations Guide

This guide describes operational practices for data minimization, local artifact retention, and clean disposal when running **pgextwin** on Windows.

## Local-Only Data Boundary

Under the CLI 1.0 contract, `pgextwin` operates strictly as a non-invasive command-line tool (`list`, `download`, `verify`, `COMMAND --help`, `--version`):

- `pgextwin` never connects to PostgreSQL databases and never reads, copies, or transmits database contents or end-user personal data.
- Downloaded binaries, completion receipts, and signed feed proofs are written solely into the local `--output DIR` specified by the administrator.
- Exact Website hosting log retention schedules (if any exist on the public hosting platform) are unconfirmed prior to public release and are governed by `{{PRIVACY_POLICY_URL}}`.

## Staging Directory Retention and Disposal

Because `pgextwin download` always writes into a new ASCII folder name inside an existing parent directory, administrators control the entire local retention lifecycle:

1. **Define organizational retention windows**: Set retention periods for archived staging bundles and `--json` logs according to your internal change-management and regulatory policies (no fixed universal retention period is mandated by `pgextwin`).
2. **Quarantine and discard failed runs**: Partial or interrupted downloads do not write a completion receipt; remove failed staging folders promptly once diagnostics are captured.
3. **Redact diagnostics before external sharing**: Before attaching command lines or `--json` outputs to public issue reports or support inquiries, strip internal hostnames, local user account names, and private directory paths.

## Privacy Requests and Policy Reference

- For Website privacy commitments and contact channels once published, refer to `{{PRIVACY_POLICY_URL}}` and `{{SUPPORT_GUIDE_URL}}`.
- For security-sensitive privacy incidents, follow `{{SECURITY_POLICY_URL}}`.

## Related Guides

- Privacy policy: `{{PRIVACY_POLICY_URL}}`
- Audit logging and evidence handling: `{{AUDIT_LOGGING_EVIDENCE_GUIDE_URL}}`
- Compliance and regulatory mapping: `{{COMPLIANCE_MAPPING_GUIDE_URL}}`
- Maintenance and staging cleanup: `{{MAINTENANCE_GUIDE_URL}}`
