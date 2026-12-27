# Fact-Verification Table, Duplicate Absorption Map & Cross-Link Matrix (Batch 01: README / Release Notes / CONTRIBUTING)

## 1. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Field Checked | Source Evidence | Verification Status | Pre-Apply Action Taken |
| --- | --- | --- | --- | --- |
| `readme-en`, `readme-ja`, `release-notes-en`, `release-notes-ja` | CLI subcommand list (`list`, `download`, `verify`, `--version`, `COMMAND --help`) | `pgextwin/catalog-clean-candidate/tools/registry-v1/README.md` (`74edabec2c13`) | **Mismatch found in `#1312`** (`#1312` listed unsupported `install` subcommand) | Removed `install` from README and Release Notes; aligned strictly to verified CLI 1.0 contract (`list`, `download`, `verify`, `--version`, `COMMAND --help`, `pgextwin.catalog.feed/v1`). |
| `readme-en`, `readme-ja`, `release-notes-en`, `release-notes-ja` | Clean repository IDs & baseline SHAs | `pgextwin/build-clean-candidate` (ID `1512723678`, HEAD `8ce2b5d943996cf4008f69a4dd7144426b5ef084`), `pgextwin/catalog-clean-candidate` (ID `1512723737`, HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`) | **Stale SHA in `#1312`** (`01b8be62...`) | Updated baseline notes to verified current clean-candidate HEAD SHAs and kept Phase B `0/2` caution explicit. |
| `readme-en`, `readme-ja`, `release-notes-en`, `release-notes-ja`, `contributing-en`, `contributing-ja` | Supported PostgreSQL major versions & CLI architecture scope | Verified CLI 1.0 contract (`--pg` `15`–`19` or `all`; `--arch` `x64`/`x86`/`all`; central build repo focuses on Windows `x64` PG `15`–`19`) | **Verified** | Clarified Windows `x64` central build focus vs. CLI `--arch x64|x86|all` and `standalone` tool support. |
| `readme-en`, `readme-ja`, `release-notes-en`, `release-notes-ja`, `contributing-en`, `contributing-ja` | Non-invasive staging rules (`--output DIR` brand-new ASCII folder, no external config or `PGEXTWIN_*` env vars, no DB/registry mutation) | Verified CLI 1.0 contract (`74edabec2c13`) | **Verified** | Stated explicitly across README and Release Notes. |
| `release-notes-en`, `release-notes-ja` | Public release tag, release date, published combination count, CLI binary URL/SHA-256, signed feed SHA-256 | Phase B `0/2` (no formal release cut yet) | **Undetermined** | Kept strictly as `{{RELEASE_TAG}}`, `{{RELEASE_DATE}}`, `{{CLI_RELEASE_TAG}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}`, `{{SIGNED_CATALOG_SHA256}}` (and `null` in apply index). |
| `readme-en`, `readme-ja`, `contributing-en`, `contributing-ja` | Public Website URL, final web slugs, GitHub Releases / Issues live URLs after Phase B rename | Phase B `0/2` (cutover `#1308` / `#1309` pending) | **Undetermined** | Replaced hardcoded pre-cutover URLs with explicit placeholders (`{{SITE_BASE_URL}}`, `{{BUILD_RELEASES_URL}}`, `{{BUILD_ISSUES_URL}}`) and noted undetermined web slugs. |
| `contributing-en`, `contributing-ja` | Repository contribution structure (`extensions/<name>/licenses/`, `extension.json`, `patches/`, `tests/smoke-test.ps1`, `test-contract.json`, `THIRD-PARTY-NOTICES.md`) | PR `#1317` (`faf1aca53ba08bfbdb4a1869d4d6d5cbcb6510a0`) | **Verified against `#1317`** | Preserved verbatim and added cross-links to README, Release Notes, SECURITY, SUPPORT, and CODE_OF_CONDUCT. |

## 2. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Duplicate / Secondary Side (重複側の扱い) | Resolution Applied in Batch 01 |
| --- | --- | --- | --- |
| Full CLI download/verify/upgrade instructions | `#1326` (`download-en/ja.md`, `verify-en/ja.md`), `#1327` (`quickstart-en/ja.md`), `#1331` (`cli-reference-en/ja.md`) | `README.md` / `README_ja.md` (`#1312`) | README keeps only a 3-command orientation pointer and directs readers to Docs Hub (`#1374`) and CLI guides. |
| Detailed third-party licensing & attribution inventory | `#1340` (Licensing / Attribution / Third-party Notices) & repo `THIRD-PARTY-NOTICES.md` | `README`, `Release Notes`, `CONTRIBUTING` | Each Batch 01 doc states only the top-level PostgreSQL License vs. third-party notice boundary and points to `THIRD-PARTY-NOTICES.md` / `#1340`. |
| Ongoing changelog, semantic versioning & deprecation lifecycle | `#1324` (`CHANGELOG`, `VERSIONING`, `DEPRECATION`) | `Release Notes` (`#1312`) | Release Notes stays scoped to the single-release launch announcement and delegates ongoing history/policy to `#1324`. |
| Legacy frozen `095ebfc6` release-notes template | Superseded (`#1123`) | `Release Notes` (`#1312`) | Noted cleanly in Release Notes header; no legacy frozen metrics copied. |
| Vulnerability disclosure & support channels | `#1317` (`SECURITY.md` / `SECURITY_ja.md`, `SUPPORT.md` / `SUPPORT_ja.md`) | `CONTRIBUTING.md` / `CONTRIBUTING_ja.md` | CONTRIBUTING prohibits public vulnerability reports and links directly to `SECURITY` / `SUPPORT`. |
| Code of Conduct & Issue/PR form templates | `#1321` (`CODE_OF_CONDUCT`, `ISSUE_TEMPLATE`, `PULL_REQUEST_TEMPLATE`) | `CONTRIBUTING.md` / `CONTRIBUTING_ja.md` | CONTRIBUTING summarizes the PR workflow and delegates detailed forms and conduct rules to `#1321`. |
| Combined EN+JA file format for Release Notes | Bilingual pair convention (`*-en.md` / `*-ja.md`) | `#1312` (`release-notes-en-ja.md`) | Split into separate `release-notes-en.md` and `release-notes-ja.md` with mutual EN↔JA links. |

## 3. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Document | EN↔JA Bilingual Pair Link | Batch 01 Cross-Links | Canonical Neighbor Links (Verified Filenames) |
| --- | --- | --- | --- |
| `drafts/clean-build/README.md` | `README_ja.md` | `release-notes-en.md`, `CONTRIBUTING.md` | `docs-hub-en.md` (`#1374`), `SECURITY.md` (`#1317`), `SUPPORT.md` (`#1317`), `LICENSE`, `THIRD-PARTY-NOTICES.md` |
| `drafts/clean-build/README_ja.md` | `README.md` | `release-notes-ja.md`, `CONTRIBUTING_ja.md` | `docs-hub-ja.md` (`#1374`), `SECURITY_ja.md` (`#1317`), `SUPPORT_ja.md` (`#1317`), `LICENSE`, `THIRD-PARTY-NOTICES.md` |
| `drafts/release-notes/release-notes-en.md` | `release-notes-ja.md` | `README.md`, `CONTRIBUTING.md` | `docs-hub-en.md` (`#1374`), `CHANGELOG_en.md` (`#1324`), `VERSIONING_en.md` (`#1324`), `verify-en.md` (`#1326`) |
| `drafts/release-notes/release-notes-ja.md` | `release-notes-en.md` | `README_ja.md`, `CONTRIBUTING_ja.md` | `docs-hub-ja.md` (`#1374`), `CHANGELOG_ja.md` (`#1324`), `VERSIONING_ja.md` (`#1324`), `verify-ja.md` (`#1326`) |
| `drafts/clean-build/CONTRIBUTING.md` | `CONTRIBUTING_ja.md` | `README.md`, `release-notes-en.md` | `docs-hub-en.md` (`#1374`), `SECURITY.md` (`#1317`), `SUPPORT.md` (`#1317`), `CODE_OF_CONDUCT.md` (`#1321`), `PULL_REQUEST_TEMPLATE_en.md` (`#1321`) |
| `drafts/clean-build/CONTRIBUTING_ja.md` | `CONTRIBUTING.md` | `README_ja.md`, `release-notes-ja.md` | `docs-hub-ja.md` (`#1374`), `SECURITY_ja.md` (`#1317`), `SUPPORT_ja.md` (`#1317`), `CODE_OF_CONDUCT_ja.md` (`#1321`), `PULL_REQUEST_TEMPLATE_ja.md` (`#1321`) |
