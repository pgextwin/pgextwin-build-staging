# Public Documentation 68 Documents (84 Write Slots) EN/JA Link & Display Human Verification Checklist (EN)

- **Scope**: Human-facing bilingual (EN/JA) link and rendering verification checklist for all **68 public documents** (**34 EN/JA themes**, **84 write slots**) after `#1493` patch application and `#1504` 18-token replacement.
- **Reference PRs**: `#1455` (`0999480a`), `#1456` (`890f881e`), `#1460` (`2cd4c797`), `#1466` (`ad0d6966`), `#1493` (`5b112a0f`), `#1504` (`54f7f9f0`).
- **Status**: Direct input checklist ready (`0/1 -> 1/1`); actual clean apply remains `0/68` and live verification remains `0/1`.
- **Execution Anchors (Unconfirmed Values Kept `null`)**:
  - Public Build Repo: `{{PUBLIC_BUILD_REPO_URL}}` (`null`)
  - Public Catalog Repo: `{{PUBLIC_CATALOG_REPO_URL}}` (`null`)
  - Public Catalog Site EN Docs: `{{PUBLIC_CATALOG_SITE_EN_DOCS_URL}}` (`null`)
  - Public Catalog Site JA Docs: `{{PUBLIC_CATALOG_SITE_JA_DOCS_URL}}` (`null`)
  - Cutover Release Date: `{{CUTOVER_RELEASE_DATE}}` (`null`)
  - Post-Apply Build Commit SHA: `{{POST_APPLY_BUILD_COMMIT_SHA}}` (`null`)
  - Post-Apply Catalog Commit SHA: `{{POST_APPLY_CATALOG_COMMIT_SHA}}` (`null`)
  - Operator Sign-Off: `{{DOCS_68_VERIFY_OPERATOR_SIGN_OFF}}` (`null`)

## 1. Display Surface Inventory (84 Slots = 68 Docs / 34 Themes)

| Surface | Target Repository | Write Slots | EN / JA Split |
| --- | --- | ---: | --- |
| `build_github_markdown` | `pgextwin/build-clean-candidate` -> `{{PUBLIC_BUILD_REPO_URL}}` | 24 | 12 EN / 12 JA |
| `catalog_github_markdown` | `pgextwin/catalog-clean-candidate` -> `{{PUBLIC_CATALOG_REPO_URL}}` | 16 | 8 EN / 8 JA |
| `catalog_website_docs_page` | `pgextwin/catalog-clean-candidate` -> `{{PUBLIC_CATALOG_SITE_EN_DOCS_URL}}` / `{{PUBLIC_CATALOG_SITE_JA_DOCS_URL}}` | 44 | 22 EN / 22 JA |
| **Total** | **2 Repositories** | **84** | **42 EN / 42 JA (68 Docs / 34 Themes)** |

> **Cross-Repo Link Reconciliation Note**: An earlier planning note estimated 30 cross-repo relative links. `#1460` (`2cd4c797`) and `#1466` (`ad0d6966`) mechanically verified **28/28 exact live occurrences** across the 8 `shared-2repo` catalog files (0 unadjusted cross-repo relative links remaining).

## 2. Human Verification Checklist (`DL-1` .. `DL-7`)

### DL-1: 84 Write Slots & 68 Documents Completeness (0 Duplicates / 0 Missing)
- **Target**: All 84 write slots (24 build + 60 catalog) and all 68 canonical document IDs across 34 EN/JA themes.
- **Procedure**: Compare applied files against `#1493` (`integrated-68-docs-84-slots-final-direct-input-manifest.json`) and Section 4 ledger below; confirm 0 duplicate paths and 0 missing files.
- **Pass Criteria**: Exactly 84/84 slots exist, 68/68 document IDs accounted for, 34/34 EN/JA themes paired, duplicate = 0, missing = 0.
- **Evidence**: Save `#1466` verifier stdout + `git status` / `git rev-parse HEAD` for both `{{POST_APPLY_BUILD_COMMIT_SHA}}` and `{{POST_APPLY_CATALOG_COMMIT_SHA}}`.
- **Stop / Failure Condition**: Any missing slot, duplicate file, or count mismatch halts cutover immediately; do not publish or merge until reconciled.

### DL-2: 18 Unconfirmed Token Injection & Zero Personal Email Check
- **Target**: All 84 slots after `#1504` runtime replacement of the 18 document tokens (`{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`, `{{DISCUSSIONS_URL}}`, `{{EFFECTIVE_DATE}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{GA_ID}}`, `{{JSON_SCHEMA_URL}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{REVIEW_DATE}}`, `{{SECURITY_ADVISORY_URL}}`, `{{SIGNED_CATALOG_SHA256}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`).
- **Procedure**: Run `#1504` post-replacement check and grep all 84 files for `{{`, `}}`, and `mailto:`. Spot-check rendered text on both GitHub and Pages for raw placeholders.
- **Pass Criteria**: 0 unresolved `{{...}}` tokens across all 84 slots; 0 `mailto:` links or personal email addresses exposed.
- **Evidence**: Save `#1504` replacement report and zero-match grep output.
- **Stop / Failure Condition**: Even 1 leftover `{{...}}` token or 1 exposed personal email immediately blocks publication.

### DL-3: EN/JA Bidirectional Counterpart Links Across All 34 Themes (84 Slots)
- **Target**: Language-switch links between every EN file and its JA counterpart across all 34 themes (42 EN slots <-> 42 JA slots).
- **Procedure**: Run `#1466` link verifier, then manually click EN <-> JA language-switch links across representative pages in all 3 surfaces (build README/SECURITY, catalog CHANGELOG/DEPRECATION, website `index.md`/`install.md`/`troubleshooting.md`).
- **Pass Criteria**: 84/84 slots resolve bidirectionally to their exact counterpart in the same repo/site with HTTP 200 and zero 404/broken anchors.
- **Evidence**: Record verifier PASS log and manual click-through spot-check notes with `{{DOCS_68_VERIFY_OPERATOR_SIGN_OFF}}`.
- **Stop / Failure Condition**: Any broken or circular EN/JA counterpart link halts release until fixed and re-verified.

### DL-4: Cross-Repo Link Verification (Measured 28/28 Across 8 Catalog Shared-2Repo Slots)
- **Target**: All **28/28 measured** cross-repo absolute URLs (`https://github.com/pgextwin/build/blob/main/...`) across the 8 `shared-2repo` catalog files (reconciled against the earlier 30-item planning estimate via `#1460`).
- **Procedure**: Verify all 8 files in the table below have 0 remaining broken relative links pointing into `build`, and confirm all 28 absolute URLs resolve to live `build` targets after cutover.
- **Pass Criteria**: 28/28 cross-repo links resolve cleanly (HTTP 200 in anonymous session); 0 unadjusted cross-repo relative links remain.
- **Evidence**: Record `#1466` cross-repo URL audit output and anonymous browser check log.
- **Stop / Failure Condition**: Any 404 or wrong-branch target in the 28 links stops announcement and triggers immediate fix.

| Catalog Path (`shared-2repo`) | Document ID | Lang | Measured Cross-Repo URLs |
| --- | --- | --- | ---: |
| `CODE_OF_CONDUCT.md` | `code-of-conduct-en` | EN | 1 |
| `CODE_OF_CONDUCT_ja.md` | `code-of-conduct-ja` | JA | 1 |
| `docs/DEPRECATION.md` | `deprecation-en` | EN | 5 |
| `docs/DEPRECATION_ja.md` | `deprecation-ja` | JA | 5 |
| `docs/VERSIONING.md` | `versioning-en` | EN | 4 |
| `docs/VERSIONING_ja.md` | `versioning-ja` | JA | 4 |
| `CHANGELOG.md` | `changelog-en` | EN | 4 |
| `CHANGELOG_ja.md` | `changelog-ja` | JA | 4 |

### DL-5: GitHub Markdown Rendering Surface Check (Build 24 + Catalog 16 = 40 Slots)
- **Target**: All 40 GitHub Markdown files (`build`: 24 slots, `catalog`: 16 slots), including root docs and `.github/` templates.
- **Procedure**: Inspect rendered GitHub pages in an incognito/anonymous browser: verify H1 title, Markdown tables, code fences, relative links, and notice/policy badges render without raw syntax leaks.
- **Pass Criteria**: 40/40 files have valid H1 headings, balanced code fences, intact tables, and clean anonymous rendering.
- **Evidence**: Save anonymous browser check notes (and screenshots if any layout anomaly is reviewed).
- **Stop / Failure Condition**: Broken code fences, corrupted tables, or unreadable Markdown on any primary document halts cutover.

### DL-6: Catalog Website Docs Pages Rendering Check (`site/{en,ja}/docs/*.md` = 44 Slots)
- **Target**: All 44 catalog website documentation pages (22 EN + 22 JA) published at `{{PUBLIC_CATALOG_SITE_EN_DOCS_URL}}` and `{{PUBLIC_CATALOG_SITE_JA_DOCS_URL}}`.
- **Procedure**: Open EN and JA docs index and key guides in an anonymous browser; verify navigation sidebar, EN/JA switcher, headings, tables, and internal links render cleanly on desktop and mobile widths.
- **Pass Criteria**: 44/44 pages render with HTTP 200, intact navigation, balanced EN/JA headings, and 0 broken internal links or raw frontmatter leaks.
- **Evidence**: Record HTTP 200 check log and manual EN/JA rendering confirmation under `{{CUTOVER_RELEASE_DATE}}`.
- **Stop / Failure Condition**: Any 404 page, broken site build, or garbled Japanese/English layout halts public announcement.

### DL-7: Machine-Human Reconciliation & Abort/Rollback Readiness
- **Target**: Combined outcome of `#1466` machine verification + `#1504` token verification + human checks `DL-1`..`DL-6`.
- **Procedure**: Confirm zero discrepancies between machine reports and human spot-checks; verify rollback commands (`git apply -R` via `#1493`, `git checkout --` for 2 overwritten slots, `git rm -f` for 82 created slots) are ready before sign-off.
- **Pass Criteria**: 100% PASS across `DL-1`..`DL-6` with zero unresolved FAIL items and completed `{{DOCS_68_VERIFY_OPERATOR_SIGN_OFF}}`.
- **Evidence**: Archive signed checklist + machine verifier JSON/stdout alongside release cutover records.
- **Stop / Failure Condition**: Any FAIL in `DL-1`..`DL-6` aborts publication immediately and triggers atomic rollback of all 84 slots.

## 3. Unconfirmed `null` Tokens Maintained in This Checklist (8 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{PUBLIC_BUILD_REPO_URL}}` | `null` | Confirmed live public URL of pgextwin/build after Phase B cutover (HTTP 200 anonymous). |
| `{{PUBLIC_CATALOG_REPO_URL}}` | `null` | Confirmed live public URL of pgextwin/catalog after Phase B cutover (HTTP 200 anonymous). |
| `{{PUBLIC_CATALOG_SITE_EN_DOCS_URL}}` | `null` | Confirmed live public EN docs root URL on GitHub Pages after Phase B cutover. |
| `{{PUBLIC_CATALOG_SITE_JA_DOCS_URL}}` | `null` | Confirmed live public JA docs root URL on GitHub Pages after Phase B cutover. |
| `{{CUTOVER_RELEASE_DATE}}` | `null` | Official clean cutover date (YYYY-MM-DD) finalized at Phase B execution. |
| `{{POST_APPLY_BUILD_COMMIT_SHA}}` | `null` | Full 40-char commit SHA on build repo after #1493 patch apply + #1504 token injection. |
| `{{POST_APPLY_CATALOG_COMMIT_SHA}}` | `null` | Full 40-char commit SHA on catalog repo after #1493 patch apply + #1504 token injection. |
| `{{DOCS_68_VERIFY_OPERATOR_SIGN_OFF}}` | `null` | Human reviewer handle and UTC timestamp recorded upon completing DL-1..DL-7. |

## 4. Canonical 34-Theme / 68-Document EN/JA Ledger (84 Slots, 0 Duplicates / 0 Missing)

| # | Theme ID | EN Document ID | JA Document ID | Slots | Surfaces |
| --- | --- | --- | --- | ---: | --- |
| 01 | `accessibility` | `accessibility-en` | `accessibility-ja` | 2 | catalog_website_docs_page |
| 02 | `api-json-automation` | `api-json-automation-en` | `api-json-automation-ja` | 2 | catalog_website_docs_page |
| 03 | `architecture-overview` | `architecture-overview-en` | `architecture-overview-ja` | 2 | catalog_website_docs_page |
| 04 | `changelog` | `changelog-en` | `changelog-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 05 | `cli-quick-reference` | `cli-quick-reference-en` | `cli-quick-reference-ja` | 2 | catalog_website_docs_page |
| 06 | `cli-reference` | `cli-reference-en` | `cli-reference-ja` | 2 | catalog_website_docs_page |
| 07 | `code-of-conduct` | `code-of-conduct-en` | `code-of-conduct-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 08 | `concepts` | `concepts-en` | `concepts-ja` | 2 | catalog_website_docs_page |
| 09 | `contributing` | `contributing-en` | `contributing-ja` | 2 | build_github_markdown |
| 10 | `deprecation` | `deprecation-en` | `deprecation-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 11 | `docs-hub` | `docs-hub-en` | `docs-hub-ja` | 2 | catalog_website_docs_page |
| 12 | `download` | `download-en` | `download-ja` | 2 | catalog_website_docs_page |
| 13 | `examples` | `examples-en` | `examples-ja` | 2 | catalog_website_docs_page |
| 14 | `faq` | `faq-en` | `faq-ja` | 2 | catalog_website_docs_page |
| 15 | `getting-started` | `getting-started-en` | `getting-started-ja` | 2 | catalog_website_docs_page |
| 16 | `glossary` | `glossary-en` | `glossary-ja` | 2 | catalog_website_docs_page |
| 17 | `install` | `install-en` | `install-ja` | 2 | catalog_website_docs_page |
| 18 | `issue-templates` | `issue-templates-en` | `issue-templates-ja` | 8 | build_github_markdown, catalog_github_markdown |
| 19 | `pr-template` | `pr-template-en` | `pr-template-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 20 | `privacy` | `privacy-en` | `privacy-ja` | 2 | catalog_website_docs_page |
| 21 | `quickstart` | `quickstart-en` | `quickstart-ja` | 2 | catalog_website_docs_page |
| 22 | `recipes` | `recipes-en` | `recipes-ja` | 2 | catalog_website_docs_page |
| 23 | `reference-catalog-feed` | `reference-catalog-feed-en` | `reference-catalog-feed-ja` | 2 | catalog_website_docs_page |
| 24 | `release-notes` | `release-notes-en` | `release-notes-ja` | 2 | build_github_markdown |
| 25 | `repository-readme` | `repository-readme-en` | `repository-readme-ja` | 2 | build_github_markdown |
| 26 | `security` | `security-en` | `security-ja` | 2 | build_github_markdown |
| 27 | `support` | `support-en` | `support-ja` | 2 | build_github_markdown |
| 28 | `terms` | `terms-en` | `terms-ja` | 2 | catalog_website_docs_page |
| 29 | `troubleshooting` | `troubleshooting-en` | `troubleshooting-ja` | 2 | catalog_website_docs_page |
| 30 | `upgrade-uninstall` | `upgrade-uninstall-en` | `upgrade-uninstall-ja` | 2 | catalog_website_docs_page |
| 31 | `use-cases` | `use-cases-en` | `use-cases-ja` | 2 | catalog_website_docs_page |
| 32 | `verify` | `verify-en` | `verify-ja` | 2 | catalog_website_docs_page |
| 33 | `versioning` | `versioning-en` | `versioning-ja` | 4 | build_github_markdown, catalog_github_markdown |
| 34 | `website-copy` | `website-copy-en` | `website-copy-ja` | 2 | catalog_github_markdown |
