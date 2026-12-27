# Compliance and Regulatory Mapping Guide

This guide helps compliance, risk, and procurement teams evaluate **pgextwin** against internal software-supply-chain and operational control objectives without making unverified legal or certification claims.

## Scope Disclaimer and Responsibility Boundary

- This guide is informational only and does **not** constitute legal advice or a formal third-party compliance certification.
- Any regulatory applicability, industry standard mapping, or internal audit sign-off remains unconfirmed by `pgextwin` and must be evaluated by each organization's legal and compliance teams.
- `pgextwin` is strictly non-invasive: it never modifies PostgreSQL clusters, never accesses database records, and never installs or uninstalls software automatically.

## Verifiable Technical Controls Provided by CLI 1.0

When mapping `pgextwin` to internal security or change-control questionnaires, teams can reference the following factual capabilities:

| Control Area | Verifiable `pgextwin` Behavior | Organizational Responsibility |
| --- | --- | --- |
| Integrity & provenance | Signed catalog feed (`pgextwin.catalog.feed/v1`), original-byte recheck on download, whole-directory `pgextwin verify DIR` | Run `verify` before deployment and retain `--json` logs and receipts |
| Separation of duties | Retrieval (`download`) and verification (`verify`) are fully decoupled from PostgreSQL deployment | Enforce host permissions, change tickets, and deployment approvals |
| Air-gapped / network control | Two-stage offline transfer supported; `--origin central` restricts bulk retrieval to central-origin packages | Configure Windows firewall, proxy, and approved offline transfer media |
| Licensing & third-party notices | Packages with unresolved or conflicting licenses are held (`HOLD`) rather than published | Review package licenses and `NOTICE` / attribution requirements before redistribution |
| Data minimization | No database connection and no reading of PostgreSQL user tables | Redact internal paths/hostnames before sharing diagnostic logs externally |

## Pre-Adoption Review Checklist

1. Confirm license compatibility for each selected extension using `{{LICENSING_GUIDE_URL}}`.
2. Review security vulnerability disclosure procedures in `{{SECURITY_POLICY_URL}}`.
3. Define internal retention and audit-evidence rules using `{{DATA_RETENTION_PRIVACY_GUIDE_URL}}` and `{{AUDIT_LOGGING_EVIDENCE_GUIDE_URL}}`.

## Related Guides

- Licensing, attribution, and third-party notices: `{{LICENSING_GUIDE_URL}}`
- Data retention and privacy operations: `{{DATA_RETENTION_PRIVACY_GUIDE_URL}}`
- Audit logging and evidence guide: `{{AUDIT_LOGGING_EVIDENCE_GUIDE_URL}}`
- Supply-chain and audit verification: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
