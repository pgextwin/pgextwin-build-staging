# Governance

How `pgextwin` manages decisions, repository stewardship, and design invariants across its public build (`{{BUILD_REPO_URL}}`) and catalog (`{{CATALOG_REPO_URL}}`) repositories.

## 1. Stewardship & Decision Process

- **Maintainers**: Project direction, release verification, and catalog integrity are overseen by the project maintainers (`{{GOVERNANCE_MAINTAINER_LIST_URL}}`).
- **Transparent Change Review**: Proposals, bug reports, and documentation updates are discussed and reviewed through public Pull Requests and Issues (`{{CONTRIBUTING_URL}}`).

## 2. Protected Design Invariants

Changes proposed to `pgextwin` are evaluated against core project invariants:
1. **Non-Invasive Client Boundary**: `pgextwin` CLI commands (`list`, `download`, `verify`) never install, upgrade, or uninstall software and never modify PostgreSQL servers or databases.
2. **Verifiable Distribution**: Downloads recheck original bytes and write receipts and signed feed proofs only upon full completion.
3. **Clear Lifecycle & Compatibility Policy**: Breaking changes and deprecations follow the published Versioning & Deprecation Policy (`{{VERSIONING_POLICY_URL}}`).

## 3. Security & Conduct Enforcement

- Security vulnerabilities are handled privately under the Security Policy (`{{SECURITY_URL}}`).
- Community conduct expectations are governed by the Code of Conduct (`{{CODE_OF_CONDUCT_URL}}`).
- Governance inquiries: `{{GOVERNANCE_CONTACT_URL}}`.
