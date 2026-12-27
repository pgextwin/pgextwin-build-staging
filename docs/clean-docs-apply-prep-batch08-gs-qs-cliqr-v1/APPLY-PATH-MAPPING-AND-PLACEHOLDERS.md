# Apply Path Mapping, Undetermined Placeholders, Fact-Verification & Cross-Link Matrix (Clean Apply Prep Batch 08: Getting Started / Quickstart / CLI Quick Reference)

## 1. Target Clean Repository & Path Mapping（適用先パス対応表）

All 6 documents (`theme_index` 22–24, EN/JA) target `pgextwin/catalog-clean-candidate` under `site/{en,ja}/docs/`, consistent with Clean Apply Prep Batches 03 (`#1399`), 05 (`#1402`), and 07 (`#1405`).

| Theme Index | Theme ID | Doc ID | Language | Staged Clean File (This Pack) | Target Clean Repository | Target Apply Path | Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 22 | `getting-started` | `getting-started-en` | `en` | `files/catalog-clean-candidate/site/en/docs/getting-started.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/getting-started.md` | Create |
| 22 | `getting-started` | `getting-started-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/getting-started.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/getting-started.md` | Create |
| 23 | `quickstart` | `quickstart-en` | `en` | `files/catalog-clean-candidate/site/en/docs/quickstart.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/quickstart.md` | Create |
| 23 | `quickstart` | `quickstart-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/quickstart.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/quickstart.md` | Create |
| 24 | `cli-quick-reference` | `cli-quick-reference-en` | `en` | `files/catalog-clean-candidate/site/en/docs/cli-quick-reference.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/cli-quick-reference.md` | Create |
| 24 | `cli-quick-reference` | `cli-quick-reference-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/cli-quick-reference.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/cli-quick-reference.md` | Create |

## 2. Undetermined Placeholders Inventory（未確定プレースホルダ一覧）

Zero values are fabricated. All 3 placeholders remain strictly undetermined (`null` in `clean-apply-prep-batch08-manifest.json`) until Phase B publication, and clean-repo application MUST NOT occur until resolved.

| Placeholder Token | JSON Value | Status | Used In | Resolution Gate |
| --- | --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | `null` | `undetermined` | All 6 docs (`getting-started-en/ja`, `quickstart-en/ja`, `cli-quick-reference-en/ja`) | Phase B public website URL confirmation |
| `{{CLI_RELEASE_VERSION}}` | `null` | `undetermined` | All 6 docs (`getting-started-en/ja`, `quickstart-en/ja`, `cli-quick-reference-en/ja`) | Phase B first public CLI release tag |
| `{{CLI_RELEASE_DOWNLOAD_URL}}` | `null` | `undetermined` | `getting-started-en`, `getting-started-ja`, `quickstart-en`, `quickstart-ja` | Phase B official CLI binary download URL |

## 3. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Contract Verified | Source Evidence | Status | Clean-Prep Sanitization Applied |
| --- | --- | --- | --- | --- |
| `getting-started-en`, `getting-started-ja` | Non-invasive download/verify boundary, CLI 1.0 commands (`list`, `download`, `verify`, `--version`, `COMMAND --help`), PG majors `15`–`19`, architectures `x64`/`x86`, origins (`central`/`external`/`standalone`/`all`), categories (`extensions`/`spatial`/`tools`/`drivers`), `standalone` included only without numeric `--pg`, `pgextwin.catalog.feed/v1` | Pre-Apply Batch 08 (`#1389`, `e08383a316dba0d6c65f3470f3af44b802927425`), Apply-Manifest v11 (`#1395`), CLI 1.0 contract (`pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13`) | **Verified** | Stripped staging PR refs (`#1327`, `#1389`), draft banners, and Phase B status line; linked clean relative paths under `site/{en,ja}/docs/`. |
| `quickstart-en`, `quickstart-ja` | 4-step workflow (`--version`, `list --pg 17 --arch x64`, `download NAME --pg 17 --arch x64 --output my_ext_pg17`, `verify my_ext_pg17`), ASCII `--output DIR` & Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`), receipt + signed feed proof written only on full success, `--json` flag | Pre-Apply Batch 08 (`#1389`), CLI 1.0 contract (`74edabec2c13`), Batch 07 (`#1405`) | **Verified** | Stripped staging PR refs and draft banners; aligned sibling links to `site/{en,ja}/docs/`. |
| `cli-quick-reference-en`, `cli-quick-reference-ja` | Exact CLI 1.0 command synopsis, option table (`--origin`, `--category`, `--pg`, `--arch`, `--output DIR`, `--json`), first-run checklist; UTF-8 mojibake from `#1327` already fixed in `#1389` | Pre-Apply Batch 08 (`#1389`), CLI 1.0 contract (`74edabec2c13`), Batch 06 (`#1403`) | **Verified** | Stripped staging PR refs and draft banners; verified clean UTF-8; linked `install.md` and `../../../docs/VERSIONING{,_ja}.md`. |

## 4. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Secondary / Absorbed Scope | Clean-Repo Boundary |
| --- | --- | --- | --- |
| Onboarding triad roles | `getting-started.md` (overview), `quickstart.md` (4-step tutorial), `cli-quick-reference.md` (1-page synopsis + checklist) | Mutually cross-linked Batch 08 triad | Each document keeps its distinct onboarding role without duplicating full prose across all three. |
| Detailed single/bulk download & verification recovery | `site/{en,ja}/docs/download.md` & `verify.md` (Batch 07 `#1405`) | Batch 08 onboarding docs | Batch 08 stays concise on first-run steps and links directly to `download.md` and `verify.md`. |
| Manual installation, FAQ & troubleshooting | `site/{en,ja}/docs/install.md`, `faq.md`, `troubleshooting.md` (Batch 03 `#1399`) | Batch 08 onboarding docs | Direct relative links to Batch 03 clean docs replace inline duplication. |
| Exhaustive CLI flag & JSON schema reference | Upcoming Batch 11 (`cli-reference`, `api-json-automation`, `reference-catalog-feed`) | `cli-quick-reference.md` | `cli-quick-reference.md` stays a compact synopsis + checklist; exhaustive specs stay in Batch 11. |

## 5. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Staged File | EN↔JA Bilingual Pair Link | Batch 08 Sibling Links | Prior Batch Clean Relative Links |
| --- | --- | --- | --- |
| `site/en/docs/getting-started.md` | `../../ja/docs/getting-started.md` | `quickstart.md`, `cli-quick-reference.md` | `../../../README.md`, `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md`, `faq.md`, `troubleshooting.md` |
| `site/ja/docs/getting-started.md` | `../../en/docs/getting-started.md` | `quickstart.md`, `cli-quick-reference.md` | `../../../README_ja.md`, `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md`, `faq.md`, `troubleshooting.md` |
| `site/en/docs/quickstart.md` | `../../ja/docs/quickstart.md` | `getting-started.md`, `cli-quick-reference.md` | `download.md`, `verify.md`, `install.md`, `faq.md`, `troubleshooting.md` |
| `site/ja/docs/quickstart.md` | `../../en/docs/quickstart.md` | `getting-started.md`, `cli-quick-reference.md` | `download.md`, `verify.md`, `install.md`, `faq.md`, `troubleshooting.md` |
| `site/en/docs/cli-quick-reference.md` | `../../ja/docs/cli-quick-reference.md` | `getting-started.md`, `quickstart.md` | `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md`, `../../../docs/VERSIONING.md` |
| `site/ja/docs/cli-quick-reference.md` | `../../en/docs/cli-quick-reference.md` | `getting-started.md`, `quickstart.md` | `download.md`, `verify.md`, `install.md`, `upgrade-uninstall.md`, `../../../docs/VERSIONING_ja.md` |
