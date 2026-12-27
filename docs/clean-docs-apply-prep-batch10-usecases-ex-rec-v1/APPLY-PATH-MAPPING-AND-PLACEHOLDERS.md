# Apply Path Mapping, Undetermined Placeholders, Fact-Verification & Cross-Link Matrix (Clean Apply Prep Batch 10: Use Cases / CLI Examples / Operational Recipes)

## 1. Target Clean Repository & Path Mapping

All 6 documents (`theme_index` 28–30, EN/JA) target `pgextwin/catalog-clean-candidate` under `site/{en,ja}/docs/`, consistent with Clean Apply Prep Batches 03 (`#1399`), 05 (`#1402`), 07 (`#1405`), 08 (`#1406`), and 09 (`#1408`).

| Theme Index | Theme ID | Doc ID | Language | Staged Clean File (This Pack) | Target Clean Repository | Target Apply Path | Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 28 | `use-cases` | `use-cases-en` | `en` | `files/catalog-clean-candidate/site/en/docs/use-cases.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/use-cases.md` | Create |
| 28 | `use-cases` | `use-cases-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/use-cases.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/use-cases.md` | Create |
| 29 | `examples` | `examples-en` | `en` | `files/catalog-clean-candidate/site/en/docs/examples.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/examples.md` | Create |
| 29 | `examples` | `examples-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/examples.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/examples.md` | Create |
| 30 | `recipes` | `recipes-en` | `en` | `files/catalog-clean-candidate/site/en/docs/recipes.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/recipes.md` | Create |
| 30 | `recipes` | `recipes-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/recipes.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/recipes.md` | Create |

## 2. Undetermined Placeholders Inventory

Zero values are fabricated. Both placeholders remain strictly undetermined (`null` in `clean-apply-prep-batch10-manifest.json`) until Phase B publication, and clean-repo application MUST NOT occur until resolved.

| Placeholder Token | JSON Value | Status | Used In | Resolution Gate |
| --- | --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | `null` | `undetermined` | All 6 docs (`use-cases-en/ja`, `examples-en/ja`, `recipes-en/ja`) | Phase B public website URL confirmation |
| `{{CLI_RELEASE_VERSION}}` | `null` | `undetermined` | All 6 docs (`use-cases-en/ja`, `examples-en/ja`, `recipes-en/ja`) | Phase B first public CLI release tag |

## 3. Fact-Verification Table

| Doc ID(s) | Claim / Contract Verified | Source Evidence | Status | Clean-Prep Sanitization Applied |
| --- | --- | --- | --- | --- |
| `use-cases-en`, `use-cases-ja` | 4 operational scenarios (offline/air-gapped staging, CI/CD `--json` pre-verification, multi-version PG `15`–`19` fleet preparation, `standalone` tool acquisition), non-invasive CLI 1.0 boundary (`list`, `download`, `verify`, `--version`, `COMMAND --help`), `pgextwin.catalog.feed/v1` | Pre-Apply Batch 10 (`#1392`, `6b05a8464a199f4222d28c19fe5dcaa78b079ce8`), Apply-Manifest v11 (`#1395`), CLI 1.0 contract (`pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13`) | **Verified** | Stripped staging PR refs (`#1329`, `#1392`), draft banners, and Phase B status line; converted links to clean `site/{en,ja}/docs/` relative paths. |
| `examples-en`, `examples-ja` | 6 concrete CLI 1.0 command examples (`list --category spatial --pg 17 --arch x64`, `list --origin central --pg 17 --arch x64 --json`, `download NAME --pg 17 --arch x64 --output ...`, `download --all --origin central --pg 17 --arch x64 --category extensions --output ...`, `standalone` list/download, `verify` human & `--json`) | Pre-Apply Batch 10 (`#1392`), CLI 1.0 contract (`74edabec2c13`) | **Verified** | Stripped staging PR refs and draft banners; verified clean UTF-8 and H2 parity (7 H2 headings each). |
| `recipes-en`, `recipes-ja` | 4 repeatable end-to-end recipes (air-gapped bundle, PG `15`–`19` major-upgrade pre-staging, PowerShell `$LASTEXITCODE` verification gate in CI, safe recovery from interrupted download with ASCII & Windows reserved device name rules `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) | Pre-Apply Batch 10 (`#1392`), Batch 03 (`#1399`), Batch 07 (`#1405`) | **Verified** | Stripped staging PR refs and draft banners; aligned sibling links to `install.md`, `upgrade-uninstall.md`, `troubleshooting.md`. |

## 4. Duplicate Absorption Map

| Overlapping Topic | Canonical Owner | Secondary / Absorbed Scope | Clean-Repo Boundary |
| --- | --- | --- | --- |
| Practical triad roles | `use-cases.md` (scenarios), `examples.md` (standalone CLI snippets), `recipes.md` (end-to-end operational workflows) | Mutually cross-linked Batch 10 triad | Each document stays focused on its distinct practical layer without duplicating prose across the triad. |
| Core download / verify / install / upgrade procedures | Batches 03 & 07 (`install.md`, `download.md`, `verify.md`, `upgrade-uninstall.md`, `troubleshooting.md`) | Batch 10 practical triad | Batch 10 links directly to Batches 03 and 07 clean docs rather than repeating full installation or recovery runbooks. |
| JSON schema & exhaustive CLI/feed reference | Upcoming Batch 11 (`reference-catalog-feed`, `api-json-automation`, `cli-reference`) | `examples.md` & `recipes.md` (`--json` usage) | Batch 10 provides compact copyable starter patterns; formal JSON schemas and full CLI reference remain in Batch 11. |

## 5. Cross-Link & EN↔JA Bilingual Link Matrix

| Staged File | EN↔JA Bilingual Pair Link | Batch 10 Sibling Links | Prior Batch Clean Relative Links |
| --- | --- | --- | --- |
| `site/en/docs/use-cases.md` | `../../ja/docs/use-cases.md` | `examples.md`, `recipes.md` | `getting-started.md`, `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md`, `architecture-overview.md` |
| `site/ja/docs/use-cases.md` | `../../en/docs/use-cases.md` | `examples.md`, `recipes.md` | `getting-started.md`, `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md`, `architecture-overview.md` |
| `site/en/docs/examples.md` | `../../ja/docs/examples.md` | `use-cases.md`, `recipes.md` | `download.md`, `verify.md`, `cli-quick-reference.md`, `quickstart.md` |
| `site/ja/docs/examples.md` | `../../en/docs/examples.md` | `use-cases.md`, `recipes.md` | `download.md`, `verify.md`, `cli-quick-reference.md`, `quickstart.md` |
| `site/en/docs/recipes.md` | `../../ja/docs/recipes.md` | `use-cases.md`, `examples.md` | `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md`, `troubleshooting.md` |
| `site/ja/docs/recipes.md` | `../../en/docs/recipes.md` | `use-cases.md`, `examples.md` | `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md`, `troubleshooting.md` |
