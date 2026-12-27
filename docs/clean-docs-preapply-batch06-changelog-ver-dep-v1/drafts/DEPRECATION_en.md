# Deprecation & End-of-Life Policy — pgextwin

- Language: English | [日本語](DEPRECATION_ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; notice window `{{DEPRECATION_NOTICE_WINDOW}}` undetermined)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1324` (`docs/clean-2repo-changelog-versioning-deprecation-pack-v1/drafts/DEPRECATION_en.md`)

## 1. PostgreSQL Major Version Lifecycle

- pgextwin builds and verifies Windows extension packages for supported PostgreSQL major versions (`15`, `16`, `17`, `18`, `19`) under the `pgextwin.catalog.feed/v1` contract.
- When a PostgreSQL major version reaches upstream PostgreSQL Global Development Group End-of-Life (EOL), new builds for that major version will be deprecated and discontinued after an advance notice period (`{{DEPRECATION_NOTICE_WINDOW}}`, undetermined prior to Phase B).

## 2. Upstream Extension Discontinuation or License Changes

- If an upstream extension is discontinued, archived, or changes its license or redistribution terms so that clean Windows binary distribution can no longer be verified, it is removed from active inclusion and documented transparently in the catalog's **Non-included** list (see `website-copy-en.md`) with factual reasons and official upstream references.

## 3. CLI Flag & Feed Format Deprecation

- Deprecated CLI flags (within the verified `pgextwin list` / `pgextwin download` / `pgextwin verify` / `pgextwin --version` / `pgextwin COMMAND --help` surface) or catalog feed schema versions (`pgextwin.catalog.feed/v1`) are announced in [Changelog](CHANGELOG_en.md) and `RELEASE_NOTES_en.md` at least `{{DEPRECATION_NOTICE_WINDOW}}` before removal in a subsequent major release per [Versioning Policy](VERSIONING_en.md).

## 4. Published Archive Integrity & Emergency Withdrawal

- Previously published SHA-256 digests and release records are never silently altered.
- If an emergency withdrawal is required due to a verified security vulnerability (handled under `SECURITY.md`) or licensing defect, the withdrawal and its factual rationale are recorded explicitly in [Changelog](CHANGELOG_en.md) and catalog metadata.

## 5. Related Documents

- Bilingual pair: [非推奨・サポート終了方針 (JA)](DEPRECATION_ja.md)
- Companion lifecycle documents: [Changelog](CHANGELOG_en.md) | [Versioning Policy](VERSIONING_en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `README.md` | `RELEASE_NOTES_en.md` | `website-copy-en.md` | `SECURITY.md` | `SUPPORT.md` | `terms-en.md`
