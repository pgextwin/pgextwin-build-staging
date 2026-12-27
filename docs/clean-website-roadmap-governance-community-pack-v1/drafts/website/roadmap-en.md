# Roadmap

High-level direction for `pgextwin` (`{{CLI_RELEASE_VERSION}}`). Specific release dates and milestone schedules are announced only when verified and ready (`{{ROADMAP_NEXT_MILESTONE_DATE}}`).

## 1. Established Foundation

- **Supported PostgreSQL Major Versions**: Windows packages targeting PostgreSQL majors `15` through `19` (`x64` / `x86`).
- **Non-Invasive CLI 1.0**: Minimal, auditable command set (`pgextwin list`, `pgextwin download`, `pgextwin verify DIR`, `pgextwin COMMAND --help`, `pgextwin --version`, plus `--json` automation output) that downloads and verifies original bytes without modifying PostgreSQL installations or databases.
- **Signed Feed & Receipt Integrity**: Download receipts and signed feed proofs written into `--output DIR` only when the full selection succeeds, verified offline via `pgextwin verify DIR`.

## 2. Ongoing Priorities

- **PostgreSQL Major Release Alignment**: Tracking supported PostgreSQL major releases and maintaining clean Windows builds per major version and architecture.
- **Catalog Coverage**: Expanding verified package entries across `central`, `external`, and `standalone` origins and `extensions`, `spatial`, `tools`, and `drivers` categories.
- **Bilingual Documentation Parity**: Maintaining 1:1 English and Japanese documentation across Website guides and repository docs.

For completed changes and versioning rules, see the Changelog (`{{CHANGELOG_URL}}`), Release Notes (`{{RELEASE_NOTES_URL}}`), and Versioning & Deprecation Policy (`{{VERSIONING_POLICY_URL}}`).
