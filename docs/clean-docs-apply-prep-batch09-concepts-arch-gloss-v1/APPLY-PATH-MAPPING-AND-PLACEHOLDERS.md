# Apply Path Mapping, Undetermined Placeholders, Fact-Verification & Cross-Link Matrix (Clean Apply Prep Batch 09: Core Concepts / Architecture Overview / Glossary)

## 1. Target Clean Repository & Path Mapping

All 6 documents (`theme_index` 25–27, EN/JA) target `pgextwin/catalog-clean-candidate` under `site/{en,ja}/docs/`, consistent with Clean Apply Prep Batches 03 (`#1399`), 05 (`#1402`), 07 (`#1405`), and 08 (`#1406`).

| Theme Index | Theme ID | Doc ID | Language | Staged Clean File (This Pack) | Target Clean Repository | Target Apply Path | Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 25 | `concepts` | `concepts-en` | `en` | `files/catalog-clean-candidate/site/en/docs/concepts.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/concepts.md` | Create |
| 25 | `concepts` | `concepts-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/concepts.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/concepts.md` | Create |
| 26 | `architecture-overview` | `architecture-overview-en` | `en` | `files/catalog-clean-candidate/site/en/docs/architecture-overview.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/architecture-overview.md` | Create |
| 26 | `architecture-overview` | `architecture-overview-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/architecture-overview.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/architecture-overview.md` | Create |
| 27 | `glossary` | `glossary-en` | `en` | `files/catalog-clean-candidate/site/en/docs/glossary.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/glossary.md` | Create |
| 27 | `glossary` | `glossary-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/glossary.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/glossary.md` | Create |

## 2. Undetermined Placeholders Inventory

Zero values are fabricated. All 4 placeholders remain strictly undetermined (`null` in `clean-apply-prep-batch09-manifest.json`) until Phase B publication, and clean-repo application MUST NOT occur until resolved.

| Placeholder Token | JSON Value | Status | Used In | Resolution Gate |
| --- | --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | `null` | `undetermined` | All 6 docs (`concepts-en/ja`, `architecture-overview-en/ja`, `glossary-en/ja`) | Phase B public website URL confirmation |
| `{{BUILD_REPO_URL}}` | `null` | `undetermined` | `architecture-overview-en`, `architecture-overview-ja` | Phase B public build repository URL confirmation |
| `{{CATALOG_REPO_URL}}` | `null` | `undetermined` | `architecture-overview-en`, `architecture-overview-ja` | Phase B public catalog repository URL confirmation |
| `{{CLI_RELEASE_VERSION}}` | `null` | `undetermined` | `architecture-overview-en`, `architecture-overview-ja`, `glossary-en`, `glossary-ja` | Phase B first public CLI release tag |

## 3. Fact-Verification Table

| Doc ID(s) | Claim / Contract Verified | Source Evidence | Status | Clean-Prep Sanitization Applied |
| --- | --- | --- | --- | --- |
| `concepts-en`, `concepts-ja` | Slot definition (name + PG `15`–`19` + `x64`/`x86`), origins (`central`/`external`/`standalone`/`all`), categories (`extensions`/`spatial`/`tools`/`drivers`), `standalone` filter rule, `--output DIR` ASCII & Windows reserved device rules (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`), receipt + signed `pgextwin.catalog.feed/v1` proof written only on full success, `pgextwin verify DIR` with no architecture filter | Pre-Apply Batch 09 (`#1391`, `07b9e0e51b3177f160fd9921e70f5f8207d79122`), Apply-Manifest v11 (`#1395`), CLI 1.0 contract (`pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13`) | **Verified** | Stripped staging PR refs (`#1328`, `#1391`), draft banners, and Phase B status line; converted links to clean `site/{en,ja}/docs/` relative paths. |
| `architecture-overview-en`, `architecture-overview-ja` | 3-layer separation (Build / Catalog & Signed Feed / Local CLI), verified CLI 1.0 command surface (`list`/`download`/`verify`/`COMMAND --help`/`--version`), non-invasive operational boundary; UTF-8 mojibake from `#1328` already fixed in `#1391` | Pre-Apply Batch 09 (`#1391`), CLI 1.0 contract (`74edabec2c13`) | **Verified** | Stripped staging PR refs, draft banners, and staging candidate repo names (`build-clean-candidate`, `catalog-clean-candidate`), retaining `{{BUILD_REPO_URL}}`, `{{CATALOG_REPO_URL}}`, `{{SITE_BASE_URL}}`, `{{CLI_RELEASE_VERSION}}`. |
| `glossary-en`, `glossary-ja` | 12 canonical EN/JA terms aligned with CLI 1.0 contract and `pgextwin.catalog.feed/v1`, symmetric 2-H2 structure | Pre-Apply Batch 09 (`#1391`), CLI 1.0 contract (`74edabec2c13`) | **Verified** | Stripped staging PR refs and draft banners; aligned relative links to `site/{en,ja}/docs/` and `../../../docs/VERSIONING{,_ja}.md`. |

## 4. Duplicate Absorption Map

| Overlapping Topic | Canonical Owner | Secondary / Absorbed Scope | Clean-Repo Boundary |
| --- | --- | --- | --- |
| Origins / Categories / Signed Feed concepts vs. deep schema | `site/{en,ja}/docs/concepts.md` (Batch 09 conceptual primer) | Upcoming Batch 11 (`reference-catalog-feed`) | `concepts.md` stays concise on conceptual mental models; exhaustive feed schema stays in Batch 11. |
| 3-layer architecture & non-invasive boundary | `site/{en,ja}/docs/architecture-overview.md` (Batch 09 canonical overview) | Batch 01 `README.md` & Batch 08 `getting-started.md` | `architecture-overview.md` holds the full 3-layer & end-to-end verification breakdown; onboarding pages link here instead of duplicating. |
| Canonical user terminology | `site/{en,ja}/docs/glossary.md` (Batch 09 canonical glossary) | Batch 03 `faq.md` & Batch 08 `cli-quick-reference.md` | `glossary.md` is the authoritative 12-term dictionary; FAQ/CLI quick reference cross-link to it. |
| Step-by-step operational runbooks | Batches 03, 07, 08 (`install`, `download`, `verify`, `upgrade-uninstall`, `quickstart`) | Batch 09 conceptual triad | Batch 09 references operational guides via relative links without repeating command walkthroughs. |

## 5. Cross-Link & EN↔JA Bilingual Link Matrix

| Staged File | EN↔JA Bilingual Pair Link | Batch 09 Sibling Links | Prior Batch Clean Relative Links |
| --- | --- | --- | --- |
| `site/en/docs/concepts.md` | `../../ja/docs/concepts.md` | `architecture-overview.md`, `glossary.md` | `getting-started.md`, `download.md`, `verify.md`, `install.md`, `../../../docs/VERSIONING.md` |
| `site/ja/docs/concepts.md` | `../../en/docs/concepts.md` | `architecture-overview.md`, `glossary.md` | `getting-started.md`, `download.md`, `verify.md`, `install.md`, `../../../docs/VERSIONING_ja.md` |
| `site/en/docs/architecture-overview.md` | `../../ja/docs/architecture-overview.md` | `concepts.md`, `glossary.md` | `../../../README.md`, `getting-started.md`, `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md` (+ `SECURITY.md` note) |
| `site/ja/docs/architecture-overview.md` | `../../en/docs/architecture-overview.md` | `concepts.md`, `glossary.md` | `../../../README_ja.md`, `getting-started.md`, `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md` (+ `SECURITY_ja.md` note) |
| `site/en/docs/glossary.md` | `../../ja/docs/glossary.md` | `concepts.md`, `architecture-overview.md` | `getting-started.md`, `cli-quick-reference.md`, `faq.md`, `../../../docs/VERSIONING.md` |
| `site/ja/docs/glossary.md` | `../../en/docs/glossary.md` | `concepts.md`, `architecture-overview.md` | `getting-started.md`, `cli-quick-reference.md`, `faq.md`, `../../../docs/VERSIONING_ja.md` |
