# Publishing Guide

How `pgextwin` coordinates builds, catalog updates, and signed feed publication across its two-repository public architecture (`{{CLI_RELEASE_VERSION}}`).

## 1. Two-Repository Publication Flow

1. **Build Repository (`{{BUILD_REPO_URL}}`)**: Produces and verifies Windows binaries per supported PostgreSQL major version (`15`–`19`) and architecture (`x64`/`x86`).
2. **Catalog & Website Repository (`{{CATALOG_REPO_URL}}` / `{{WEBSITE_BASE_URL}}`)**: Publishes updated catalog metadata, signed feed proofs, and synchronized EN/JA documentation.

## 2. Versioning & Non-Invasive Delivery

- All published updates follow the Versioning & Deprecation Policy (`{{VERSIONING_POLICY_URL}}`).
- Publishing a new catalog entry or CLI release **never** pushes automatic installations or upgrades to user servers—administrators explicitly run `pgextwin download` and `pgextwin verify DIR` before deploying files manually.

## 3. Post-Publication Verification

Immediately after publication, maintainers confirm end-to-end download and verification (`pgextwin list`, `pgextwin download`, `pgextwin verify DIR --json`) against the live signed feed. See also: Distribution Channels (`{{WEBSITE_DISTRIBUTION_CHANNELS_EN_URL}}`).
