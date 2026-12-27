# Contributing to pgextwin Catalog

[日本語](CONTRIBUTING_ja.md)

Thank you for your interest in `pgextwin/catalog`. pgextwin provides a single CLI (`list`, `download`, `verify`, `install`) and a signed catalog so Windows x64 users can locate, verify, and install PostgreSQL 15–19 extensions reliably.

## Core Requirements for Every Contribution

1. **License & Provenance Integrity (Mandatory)**
   - Original pgextwin CLI code, catalog tooling, and documentation are under the [PostgreSQL License](LICENSE).
   - Keep central builds (`pgextwin/build`) and external original packages clearly distinguished, and never omit or alter upstream license attributions or non-included reasons.
2. **CLI Contract & Bilingual Parity**
   - Preserve the CLI contract in `tools/registry-v1/README.md` (command behavior, JSON output schema, and exit codes).
   - Keep English and Japanese user-facing documentation (`README.md` / `README_ja.md`, `site/en/` / `site/ja/`) accurate and aligned, without fabricating unverified URLs, hashes, or version numbers.
3. **Explicit Upstream Difference Disclosure**
   - Clearly note any differences from upstream packaging or installation assumptions in documentation and pull request descriptions.

## Pull Request Workflow

1. Discuss new CLI features, catalog schema updates, or non-included status updates at `{{CATALOG_ISSUES_URL}}` or `{{DISCUSSIONS_URL}}`.
2. Run local unit/verification checks before opening a pull request.
3. Do not report security vulnerabilities in public issues or pull requests; see [SECURITY.md](SECURITY.md).
