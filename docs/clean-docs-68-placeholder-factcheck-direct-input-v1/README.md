# 68 Public Documents Placeholder Fact-Check & Finalized Direct-Input Pack (`0/68 → 14/68` Finalized Input)
# 公開ドキュメント68文書 プレースホルダ事実照合・clean直接適用入力確定パック（確定済み直接入力 `0/68 → 14/68`）

## Summary (EN) / 概要 (JA)
- **Numerator moved / 分子の変化**: Fully finalized applicable direct input moves from **`0/68 → 14/68` documents** (7 themes × EN/JA, 14 staged files, 16 unique repo write-slots). The remaining **54/68 documents** (68 write-slots) remain blocked by 24 undetermined placeholders. The live clean-application count stays **`0/68`** and public pages remain unchanged.
- **Base pack / 基準パック**: Staging draft PR `#1413` (`HEAD df7e60aa11728517bea389bf0d23a64e0954ce72`, 30 placeholder types across 68 documents / 70 files / 84 write-slots).
- **Policy / 方針**: Public facts and existing canonical repositories only (`pgextwin/catalog`, `pgextwin/build`, `pgextwin/pgextwin.github.io`, `pgextwin/.github`, Phase B `#1308`). Zero fabrication and zero private-master transcription.

## (a) Determined Placeholders Now (6 / 30) / 現時点で確定できたプレースホルダ（6/30種）
| Token | Determined Value | Files | Public Evidence (Verified 2026-12-27) |
|---|---|---:|---|
| `{{BUILD_ISSUES_URL}}` | `https://github.com/pgextwin/build/issues` | 6 | gh api orgs/pgextwin/repos -> pgextwin/build (has_issues=true); pgextwin/build/README.md -> https://github.com/pgextwin/build/issues |
| `{{BUILD_RELEASES_URL}}` | `https://github.com/pgextwin/build/releases` | 2 | gh api repos/pgextwin/build/releases -> active public releases; pgextwin/.github/profile/README.md & pgextwin/build/README.md -> https://github.com/pgextwin/build/releases |
| `{{BUILD_REPO_URL}}` | `https://github.com/pgextwin/build` | 2 | gh api orgs/pgextwin/repos -> pgextwin/build (private=false, archived=false); pgextwin/.github/profile/README.md -> https://github.com/pgextwin/build |
| `{{CATALOG_ISSUES_URL}}` | `https://github.com/pgextwin/catalog/issues` | 6 | gh api orgs/pgextwin/repos -> pgextwin/catalog (has_issues=true) |
| `{{CATALOG_REPO_URL}}` | `https://github.com/pgextwin/catalog` | 2 | gh api orgs/pgextwin/repos -> pgextwin/catalog (private=false, archived=false); pgextwin/.github/profile/README.md -> https://github.com/pgextwin/catalog |
| `{{SITE_BASE_URL}}` | `https://pgextwin.github.io/catalog` | 70 | gh api repos/pgextwin/catalog/pages -> html_url=https://pgextwin.github.io/catalog/; pgextwin/pgextwin.github.io/index.html -> <link rel="canonical" href="https://pgextwin.github.io/catalog/"> |

## (b) Undetermined Placeholders (24 / 30 — Kept `null` / `{{...}}`) / 未確定プレースホルダ（24/30種・`null`維持）
| Token | Value | Files | Co-Resolution Group | Why Undetermined & Resolution Condition |
|---|---|---:|---|---|
| `{{ACCESSIBILITY_CONTACT_EMAIL}}` | `null` | 2 | — | No public accessibility contact email exists in pgextwin/.github, pgextwin/build, or pgextwin/catalog. **Resolves when:** Owner provisions and confirms the public accessibility feedback contact email address. |
| `{{CLI_EXE_URL}}` | `null` | 6 | `co_resolve_cli_download_url` | Signed formal CLI 1.0 executable release asset has not been published yet. **Resolves when:** Publish signed pgextwin.exe release asset and record its exact HTTPS download URL (co-resolves with {{CLI_RELEASE_DOWNLOAD_URL}}). |
| `{{CLI_RELEASE_DOWNLOAD_URL}}` | `null` | 6 | `co_resolve_cli_download_url` | Signed formal CLI 1.0 executable release asset has not been published yet (co-resolution synonym of {{CLI_EXE_URL}}). **Resolves when:** Publish signed pgextwin.exe release asset and assign the exact same URL as {{CLI_EXE_URL}}. |
| `{{CLI_RELEASE_TAG}}` | `null` | 12 | `co_resolve_release_tag` | Formal CLI 1.0 Git release tag has not been created or published yet. **Resolves when:** Tag and publish the formal clean CLI 1.0 release (co-resolves with {{RELEASE_TAG}}). |
| `{{CLI_RELEASE_VERSION}}` | `null` | 24 | `co_resolve_cli_version` | Formal CLI 1.0 release has not been published yet (only legacy prerelease cli-v0.3.3 exists on pgextwin/catalog). **Resolves when:** Publish formal clean CLI 1.0 release and confirm exact SemVer version (co-resolves with {{CLI_VERSION}}). |
| `{{CLI_SHA256}}` | `null` | 6 | — | Signed formal CLI 1.0 executable has not been built/signed/published yet, so its SHA-256 does not exist. **Resolves when:** Compute and publish the 64-hex SHA-256 checksum of the final signed pgextwin.exe release asset. |
| `{{CLI_VERSION}}` | `null` | 4 | `co_resolve_cli_version` | Formal CLI 1.0 release has not been published yet (co-resolution synonym of {{CLI_RELEASE_VERSION}}). **Resolves when:** Publish formal clean CLI 1.0 release and assign the exact same SemVer version as {{CLI_RELEASE_VERSION}}. |
| `{{CONDUCT_CONTACT_EMAIL}}` | `null` | 2 | — | No public Code of Conduct contact email exists in pgextwin/.github, pgextwin/build, or pgextwin/catalog. **Resolves when:** Owner provisions and confirms the public Code of Conduct contact email address. |
| `{{DEPRECATION_NOTICE_WINDOW}}` | `null` | 2 | — | No public deprecation notice period policy has been formally approved in public repos. **Resolves when:** Owner approves the official deprecation notice window (e.g., N days/months). |
| `{{DISCUSSIONS_URL}}` | `null` | 4 | — | GitHub Discussions is currently disabled (has_discussions=false verified live on both pgextwin/build and pgextwin/catalog). **Resolves when:** Owner enables GitHub Discussions on the canonical repository and confirms the target Discussions URL. |
| `{{EFFECTIVE_DATE}}` | `null` | 4 | — | Effective date for Privacy Policy and Terms of Use is not yet decided. **Resolves when:** Owner sets the official policy effective date (YYYY-MM-DD) for public launch. |
| `{{EXIT_CODE_SPEC_URL}}` | `null` | 2 | — | Public URL for CLI 1.0 exit-code specification is not yet published. **Resolves when:** Publish the CLI 1.0 exit-code specification page after Phase B cutover and record its canonical URL. |
| `{{GA_ID}}` | `null` | 2 | — | No Google Analytics Measurement ID (G-*) exists in public pgextwin/catalog or pgextwin/pgextwin.github.io. **Resolves when:** Owner decides whether to enable Google Analytics (provide G-XXXXXXXXXX) or disable analytics and remove GA text from privacy docs. |
| `{{JSON_SCHEMA_URL}}` | `null` | 2 | — | Public URL for CLI 1.0 / feed v1 JSON Schema docs is not yet published on public GitHub Pages. **Resolves when:** Publish feed-v1 / cli-result-v1 schemas on the public site or clean catalog repo after Phase B cutover. |
| `{{PRIVACY_CONTACT_EMAIL}}` | `null` | 2 | — | No public privacy contact email exists in pgextwin/.github, pgextwin/build, or pgextwin/catalog. **Resolves when:** Owner provisions and confirms the public privacy contact email address. |
| `{{PUBLISHED_COMBINATION_COUNT}}` | `null` | 2 | — | Exact published extension x PG-major combination count is not finalized until formal publication. **Resolves when:** Freeze and publish the formal catalog feed v1 and record the exact published combination count. |
| `{{RELEASE_DATE}}` | `null` | 4 | — | Public release date is not yet decided. **Resolves when:** Owner / Release Engineering sets the formal public release date (YYYY-MM-DD) upon publication approval. |
| `{{RELEASE_TAG}}` | `null` | 4 | `co_resolve_release_tag` | Formal Git release tag has not been created or published yet (co-resolution synonym of {{CLI_RELEASE_TAG}}). **Resolves when:** Tag and publish the formal clean release and assign the exact same tag as {{CLI_RELEASE_TAG}}. |
| `{{REVIEW_DATE}}` | `null` | 2 | — | Final Docs Hub publication review date is not yet fixed. **Resolves when:** Owner / Docs Maintainer confirms the Docs Hub review date (YYYY-MM-DD) at cutover. |
| `{{SECURITY_ADVISORY_URL}}` | `null` | 2 | — | GitHub Private Vulnerability Reporting is currently disabled (enabled=false verified live on both pgextwin/build and pgextwin/catalog) and no public SECURITY.md exists yet. **Resolves when:** Owner enables Private Vulnerability Reporting on the canonical repository and confirms the advisory reporting URL. |
| `{{SECURITY_CONTACT_EMAIL}}` | `null` | 2 | — | No public security contact email exists in pgextwin/.github, pgextwin/build, or pgextwin/catalog. **Resolves when:** Owner provisions and confirms the public security contact email address. |
| `{{SECURITY_RESPONSE_SLA}}` | `null` | 2 | — | No public security response SLA has been formally approved in public repos. **Resolves when:** Owner approves the official initial acknowledgement SLA for vulnerability reports. |
| `{{SIGNED_CATALOG_SHA256}}` | `null` | 2 | — | Formal signed catalog feed v1 artifact has not been signed/published yet. **Resolves when:** Sign and publish the formal catalog feed v1 and record its verified 64-hex SHA-256 checksum. |
| `{{SIGNED_FEED_ENDPOINT_URL}}` | `null` | 2 | — | Clean pgextwin.catalog.feed/v1 endpoint is not yet published on public GitHub Pages. **Resolves when:** Publish formal signed catalog feed v1 after Phase B cutover and record its live HTTPS URL. |

## Fully Finalized Documents (14 / 68 — 0 Remaining Blockers) / 適用入力が完全確定した文書（14/68文書・16配置先）
| Theme # | `theme_id` | EN / JA `doc_id` | Target Scope | Destination Paths | Resolved Placeholders |
|---:|---|---|---|---|---|
| 1 | `repository-readme` | `repository-readme-en` / `repository-readme-ja` | `build-clean-candidate` | `README.md`, `README_ja.md` | `{{BUILD_RELEASES_URL}}`, `{{SITE_BASE_URL}}` |
| 3 | `contributing` | `contributing-en` / `contributing-ja` | `build-clean-candidate` | `CONTRIBUTING.md`, `CONTRIBUTING_ja.md` | `{{BUILD_ISSUES_URL}}`, `{{SITE_BASE_URL}}` |
| 8 | `faq` | `faq-en` / `faq-ja` | `catalog-clean-candidate` | `site/en/docs/faq.md`, `site/ja/docs/faq.md` | `{{SITE_BASE_URL}}` |
| 12 | `pr-template` | `pr-template-en` / `pr-template-ja` | `shared-2repo` | `.github/PULL_REQUEST_TEMPLATE.md`, `.github/PULL_REQUEST_TEMPLATE_ja.md` | `{{SITE_BASE_URL}}` |
| 20 | `verify` | `verify-en` / `verify-ja` | `catalog-clean-candidate` | `site/en/docs/verify.md`, `site/ja/docs/verify.md` | `{{SITE_BASE_URL}}` |
| 21 | `upgrade-uninstall` | `upgrade-uninstall-en` / `upgrade-uninstall-ja` | `catalog-clean-candidate` | `site/en/docs/upgrade-uninstall.md`, `site/ja/docs/upgrade-uninstall.md` | `{{SITE_BASE_URL}}` |
| 25 | `concepts` | `concepts-en` / `concepts-ja` | `catalog-clean-candidate` | `site/en/docs/concepts.md`, `site/ja/docs/concepts.md` | `{{SITE_BASE_URL}}` |

## Blocked Documents (54 / 68 — 27 Themes × EN/JA) / 未確定プレースホルダにより待機中の文書（54/68文書・68配置先）
| Theme # | `theme_id` | Target Scope | Remaining Undetermined Blockers |
|---:|---|---|---|
| 2 | `release-notes` | `build-clean-candidate` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{SIGNED_CATALOG_SHA256}}` |
| 4 | `website-copy` | `catalog-clean-candidate` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}` |
| 5 | `security` | `build-clean-candidate` | `{{SECURITY_ADVISORY_URL}}`, `{{SECURITY_CONTACT_EMAIL}}`, `{{SECURITY_RESPONSE_SLA}}` |
| 6 | `support` | `build-clean-candidate` | `{{CLI_RELEASE_TAG}}`, `{{DISCUSSIONS_URL}}` |
| 7 | `install` | `catalog-clean-candidate` | `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}` |
| 9 | `troubleshooting` | `catalog-clean-candidate` | `{{DISCUSSIONS_URL}}` |
| 10 | `code-of-conduct` | `shared-2repo` | `{{CONDUCT_CONTACT_EMAIL}}` |
| 11 | `issue-templates` | `shared-2repo` | `{{CLI_RELEASE_TAG}}` |
| 13 | `privacy` | `catalog-clean-candidate` | `{{EFFECTIVE_DATE}}`, `{{GA_ID}}`, `{{PRIVACY_CONTACT_EMAIL}}` |
| 14 | `terms` | `catalog-clean-candidate` | `{{EFFECTIVE_DATE}}` |
| 15 | `accessibility` | `catalog-clean-candidate` | `{{ACCESSIBILITY_CONTACT_EMAIL}}` |
| 16 | `changelog` | `shared-2repo` | `{{CLI_VERSION}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}` |
| 17 | `versioning` | `shared-2repo` | `{{CLI_VERSION}}` |
| 18 | `deprecation` | `shared-2repo` | `{{DEPRECATION_NOTICE_WINDOW}}` |
| 19 | `download` | `catalog-clean-candidate` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` |
| 22 | `getting-started` | `catalog-clean-candidate` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` |
| 23 | `quickstart` | `catalog-clean-candidate` | `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_VERSION}}` |
| 24 | `cli-quick-reference` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}` |
| 26 | `architecture-overview` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}` |
| 27 | `glossary` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}` |
| 28 | `use-cases` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}` |
| 29 | `examples` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}` |
| 30 | `recipes` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}` |
| 31 | `reference-catalog-feed` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}`, `{{SIGNED_FEED_ENDPOINT_URL}}` |
| 32 | `api-json-automation` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{JSON_SCHEMA_URL}}` |
| 33 | `cli-reference` | `catalog-clean-candidate` | `{{CLI_RELEASE_VERSION}}` |
| 34 | `docs-hub` | `catalog-clean-candidate` | `{{CLI_RELEASE_TAG}}`, `{{REVIEW_DATE}}` |

## Remaining Owner-Confirmation Items / 残るオーナー確認待ち事項
1. **Formal CLI 1.0 & Feed v1 Release Artifacts (9 tokens)**: Confirm exact SemVer (`{{CLI_RELEASE_VERSION}}` = `{{CLI_VERSION}}`), Git tag (`{{CLI_RELEASE_TAG}}` = `{{RELEASE_TAG}}`), signed `pgextwin.exe` URL (`{{CLI_EXE_URL}}` = `{{CLI_RELEASE_DOWNLOAD_URL}}`), `{{CLI_SHA256}}`, `{{SIGNED_CATALOG_SHA256}}`, and `{{PUBLISHED_COMBINATION_COUNT}}`.
2. **Public Pages Endpoints Post-Phase B (3 tokens)**: Publish and confirm `{{SIGNED_FEED_ENDPOINT_URL}}`, `{{JSON_SCHEMA_URL}}`, and `{{EXIT_CODE_SPEC_URL}}`.
3. **GitHub Community & Security Features (2 tokens)**: Enable GitHub Discussions (`{{DISCUSSIONS_URL}}`, currently `has_discussions=false` on both `build` and `catalog`) and Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, currently `enabled=false` on both repos).
4. **Dates & Policy Windows (5 tokens)**: Approve `{{RELEASE_DATE}}`, `{{EFFECTIVE_DATE}}`, `{{REVIEW_DATE}}`, `{{DEPRECATION_NOTICE_WINDOW}}`, and `{{SECURITY_RESPONSE_SLA}}`.
5. **Public Contact Emails & Analytics (5 tokens)**: Provision `{{SECURITY_CONTACT_EMAIL}}`, `{{CONDUCT_CONTACT_EMAIL}}`, `{{PRIVACY_CONTACT_EMAIL}}`, `{{ACCESSIBILITY_CONTACT_EMAIL}}`, and decide `{{GA_ID}}` (enable Measurement ID vs. disable analytics).

## Files Included (5 New Files Only)
1. `README.md`: EN/JA human-readable fact-check determination summary and 68-doc status breakdown
2. `resolved-placeholder-values-partial.json`: `#1413` `apply_reconciled_68_docs.py --values` compatible JSON (6 determined URLs + 24 `null`s)
3. `placeholder-factcheck-and-68-doc-status.json`: Full machine-readable 30-placeholder evidence/condition ledger and 68-doc status map
4. `finalized-14-docs-rendered-input.json`: 14 fully finalized EN/JA documents (16 write-slots, 0 remaining placeholders, SHA-256 verified)
5. `test_clean_docs_68_placeholder_factcheck.py`: Offline verification test suite (8 tests)

## Offline Verification
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-68-placeholder-factcheck-direct-input-v1/test_clean_docs_68_placeholder_factcheck.py
```
