# Apply Path Mapping, Undetermined Placeholders, Fact-Verification & 68/68 Rollup (Clean Apply Prep Batch 12 Final: Docs Hub EN/JA)

## 1. Target Clean Repository & Path Mapping（適用先パス対応表）

Both final documents (`theme_index` 34, `docs-hub` EN/JA) target `pgextwin/catalog-clean-candidate` as the root index pages of `site/{en,ja}/docs/`.

| Theme Index | Theme ID | Doc ID | Language | Staged Clean File (This Pack) | Target Clean Repository | Target Apply Path | Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 34 | `docs-hub` | `docs-hub-en` | `en` | `files/catalog-clean-candidate/site/en/docs/index.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/index.md` | Create |
| 34 | `docs-hub` | `docs-hub-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/index.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/index.md` | Create |

## 2. Undetermined Placeholders Inventory（未確定プレースホルダ一覧）

Zero values are fabricated. All 3 placeholders remain strictly undetermined (`null` in `clean-apply-prep-batch12-manifest.json`) until Phase B publication, and clean-repo application MUST NOT occur until resolved.

| Placeholder Token | JSON Value | Status | Used In | Resolution Gate |
| --- | --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | `null` | `undetermined` | `docs-hub-en`, `docs-hub-ja` | Phase B public website URL confirmation |
| `{{CLI_RELEASE_TAG}}` | `null` | `undetermined` | `docs-hub-en`, `docs-hub-ja` | Phase B first public CLI release tag |
| `{{REVIEW_DATE}}` | `null` | `undetermined` | `docs-hub-en`, `docs-hub-ja` | Final pre-publication review date |

## 3. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Contract Verified | Source Evidence | Status | Clean-Prep Sanitization Applied |
| --- | --- | --- | --- | --- |
| `docs-hub-en`, `docs-hub-ja` | CLI 1.0 contract (`list`, `download`, `verify`, `--version`, `COMMAND --help`), `pgextwin.catalog.feed/v1`, origins (`central`/`external`/`standalone`/`all`), categories (`extensions`/`spatial`/`tools`/`drivers`), PG majors `15`–`19`, arch `x64`/`x86`, non-invasive boundary (no DB/service/Registry mutation, no external config files or `PGEXTWIN_*` env vars) | Pre-Apply Batch 12 (`#1395`, `3ae2451128ad770f72b90ff2b28e90897d6137b7`), original draft `#1374`, CLI 1.0 contract (`pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13`) | **Verified** | Stripped all staging PR numbers (`#1312`–`#1395`), `Draft PR`/`Pre-Apply PR` columns, and draft filenames; replaced with clean-repo relative links across all 34 themes. |
| `docs-hub-en`, `docs-hub-ja` | Complete 34-theme (68-document) coverage across Batches 01–12 | Cross-checked against Apply-Manifest v11 (`#1395`) and Clean Apply Prep Batches 01–11 (`#1396`–`#1410`) | **Verified** | Every theme 1–34 maps to its clean-repo destination established in Batches 01–12. |

## 4. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Secondary / Absorbed Scope | Clean-Repo Boundary |
| --- | --- | --- | --- |
| Project overview vs. 34-theme master index | `README{,_ja}.md` (repo entry) & `website-copy` (landing page) vs. `site/{en,ja}/docs/index.md` (**Docs Hub**) | Cross-linked trio | Docs Hub keeps a 2-paragraph orientation and serves strictly as the 34-theme navigation hub. |
| CLI command synopsis | `cli-reference.md` (Batch 11 `#1410`) & `cli-quick-reference.md` (Batch 08 `#1406`) | `index.md` (Section 2) | Docs Hub keeps a 5-line orientation block and delegates full syntax/options to `cli-reference.md` and `cli-quick-reference.md`. |
| Extended operational guides | Separate companion packs outside the 68-document required denominator | `index.md` (Section 6) | Mentioned in a single scope-separated bullet without inflating the 34-theme / 68-document denominator. |

## 5. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Staged File | EN↔JA Bilingual Pair Link | Clean-Repo Navigation Links (All 34 Themes) |
| --- | --- | --- |
| `site/en/docs/index.md` | `../../ja/docs/index.md` | Self (`index.md`), `../index.html`, all 18 sibling docs in `site/en/docs/`, `../../../README.md`, `../../../CHANGELOG.md`, `../../../CODE_OF_CONDUCT.md`, `../../../docs/VERSIONING.md`, `../../../docs/DEPRECATION.md`, plus build-repo & `.github/` references |
| `site/ja/docs/index.md` | `../../en/docs/index.md` | Self (`index.md`), `../index.html`, all 18 sibling docs in `site/ja/docs/`, `../../../README_ja.md`, `../../../CHANGELOG_ja.md`, `../../../CODE_OF_CONDUCT_ja.md`, `../../../docs/VERSIONING_ja.md`, `../../../docs/DEPRECATION_ja.md`, plus build-repo & `.github/` references |

## 6. Clean Apply Preparation 68/68 Rollup（全12回完了サマリ）

| Batch | Theme Index | Themes (EN/JA) | Docs | Cumulative Prep | Staging Draft PR |
| --- | --- | --- | --- | --- | --- |
| 01 | 1–3 | `readme`, `release-notes`, `contributing` | 6 | 6/68 | `#1396` |
| 02 | 4–6 | `website-copy`, `security`, `support` | 6 | 12/68 | `#1398` |
| 03 | 7–9 | `install`, `faq`, `troubleshooting` | 6 | 18/68 | `#1399` |
| 04 | 10–12 | `code-of-conduct`, `issue-templates`, `pr-template` | 6 | 24/68 | `#1400` |
| 05 | 13–15 | `privacy`, `terms`, `accessibility` | 6 | 30/68 | `#1402` |
| 06 | 16–18 | `changelog`, `versioning`, `deprecation` | 6 | 36/68 | `#1403` |
| 07 | 19–21 | `download`, `verify`, `upgrade-uninstall` | 6 | 42/68 | `#1405` |
| 08 | 22–24 | `getting-started`, `quickstart`, `cli-quick-reference` | 6 | 48/68 | `#1406` |
| 09 | 25–27 | `concepts`, `architecture-overview`, `glossary` | 6 | 54/68 | `#1408` |
| 10 | 28–30 | `use-cases`, `examples`, `recipes` | 6 | 60/68 | `#1409` |
| 11 | 31–33 | `reference-catalog-feed`, `api-json-automation`, `cli-reference` | 6 | 66/68 | `#1410` |
| 12 (Final) | 34 | `docs-hub` | 2 | **68/68** | This PR |
