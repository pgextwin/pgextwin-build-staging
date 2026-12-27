# Apply Path Mapping, Undetermined Placeholders, Fact-Verification & Cross-Link Matrix (Clean Apply Prep Batch 11: Reference Catalog & Signed Feed / API JSON Automation / CLI 1.0 Full Reference)

## 1. Target Clean Repository & Path Mapping（適用先パス対応表）

All 6 documents (`theme_index` 31–33, EN/JA) target `pgextwin/catalog-clean-candidate` under `site/{en,ja}/docs/`, consistent with Clean Apply Prep Batches 03 (`#1399`), 05 (`#1402`), 07 (`#1405`), 08 (`#1406`), 09 (`#1408`), and 10 (`#1409`).

| Theme Index | Theme ID | Doc ID | Language | Staged Clean File (This Pack) | Target Clean Repository | Target Apply Path | Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 31 | `reference-catalog-feed` | `reference-catalog-feed-en` | `en` | `files/catalog-clean-candidate/site/en/docs/reference-catalog-feed.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/reference-catalog-feed.md` | Create |
| 31 | `reference-catalog-feed` | `reference-catalog-feed-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/reference-catalog-feed.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/reference-catalog-feed.md` | Create |
| 32 | `api-json-automation` | `api-json-automation-en` | `en` | `files/catalog-clean-candidate/site/en/docs/api-json-automation.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/api-json-automation.md` | Create |
| 32 | `api-json-automation` | `api-json-automation-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/api-json-automation.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/api-json-automation.md` | Create |
| 33 | `cli-reference` | `cli-reference-en` | `en` | `files/catalog-clean-candidate/site/en/docs/cli-reference.md` | `pgextwin/catalog-clean-candidate` | `site/en/docs/cli-reference.md` | Create |
| 33 | `cli-reference` | `cli-reference-ja` | `ja` | `files/catalog-clean-candidate/site/ja/docs/cli-reference.md` | `pgextwin/catalog-clean-candidate` | `site/ja/docs/cli-reference.md` | Create |

## 2. Undetermined Placeholders Inventory（未確定プレースホルダ一覧）

Zero values are fabricated. All 5 placeholders remain strictly undetermined (`null` in `clean-apply-prep-batch11-manifest.json`) until Phase B publication, and clean-repo application MUST NOT occur until resolved.

| Placeholder Token | JSON Value | Status | Used In | Resolution Gate |
| --- | --- | --- | --- | --- |
| `{{SITE_BASE_URL}}` | `null` | `undetermined` | All 6 docs (`reference-catalog-feed-en/ja`, `api-json-automation-en/ja`, `cli-reference-en/ja`) | Phase B public website URL confirmation |
| `{{CLI_RELEASE_VERSION}}` | `null` | `undetermined` | All 6 docs (`reference-catalog-feed-en/ja`, `api-json-automation-en/ja`, `cli-reference-en/ja`) | Phase B first public CLI release tag |
| `{{SIGNED_FEED_ENDPOINT_URL}}` | `null` | `undetermined` | `reference-catalog-feed-en`, `reference-catalog-feed-ja` | Phase B public signed feed endpoint URL |
| `{{JSON_SCHEMA_URL}}` | `null` | `undetermined` | `api-json-automation-en`, `api-json-automation-ja` | Phase B canonical JSON schema URI |
| `{{EXIT_CODE_SPEC_URL}}` | `null` | `undetermined` | `api-json-automation-en`, `api-json-automation-ja` | Phase B published exit-code specification URL |

## 3. Fact-Verification Table（事実照合表）

| Doc ID(s) | Claim / Contract Verified | Source Evidence | Status | Clean-Prep Sanitization Applied |
| --- | --- | --- | --- | --- |
| `reference-catalog-feed-en`, `reference-catalog-feed-ja` | Catalog axes (`--origin`, `--category`, `--pg 15`–`19`/`all`, `--arch x64`/`x86`/`all`), `--output DIR` ASCII & Windows reserved device rules (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`), receipt + signed `pgextwin.catalog.feed/v1` proof written only on full success, `pgextwin verify DIR` with no architecture filter | Pre-Apply Batch 11 (`#1393`, `54ba3f662e9b3315effb72cc207d1a89207ef967`), Apply-Manifest v11 (`#1395`), CLI 1.0 contract (`pgextwin/catalog-clean-candidate/tools/registry-v1/README.md@74edabec2c13`) | **Verified** | Stripped staging PR refs (`#1331`, `#1393`), draft banners, and Phase B notes; kept `{{SIGNED_FEED_ENDPOINT_URL}}` undetermined (`null`). |
| `api-json-automation-en`, `api-json-automation-ja` | Local `--json` CLI automation interface (`list`/`download`/`verify`), zero daemon, zero `PGEXTWIN_*` env vars or external config files, exit code `0` vs. non-zero gate; UTF-8 mojibake from `#1331` already fixed in `#1393` (`自動化では`) | Pre-Apply Batch 11 (`#1393`), CLI 1.0 contract (`74edabec2c13`) | **Verified** | Stripped staging PR refs, draft banners, and Phase B notes; kept `{{JSON_SCHEMA_URL}}` and `{{EXIT_CODE_SPEC_URL}}` strictly undetermined (`null`). |
| `cli-reference-en`, `cli-reference-ja` | Complete CLI 1.0 specification (`list`, `download NAME`, `download --all`, `verify DIR`, `COMMAND --help`, `--version`), non-invasive guarantee | Pre-Apply Batch 11 (`#1393`), CLI 1.0 contract (`74edabec2c13`) | **Verified** | Stripped staging PR refs and draft banners; aligned sibling links to `site/{en,ja}/docs/` and `../../../docs/VERSIONING{,_ja}.md`. |

## 4. Duplicate Absorption Map（重複吸収表）

| Overlapping Topic | Canonical Owner (正本側) | Secondary / Absorbed Scope | Clean-Repo Boundary |
| --- | --- | --- | --- |
| Exhaustive CLI 1.0 spec vs. compact quick-reference card | `site/{en,ja}/docs/cli-reference.md` (Batch 11 full spec) vs. `cli-quick-reference.md` (Batch 08 `#1406`) | Cross-linked pair | Exhaustive command contract lives in `cli-reference.md`; newcomer 1-page checklist stays in `cli-quick-reference.md`. |
| Catalog & signed feed technical spec vs. conceptual primer | `site/{en,ja}/docs/reference-catalog-feed.md` (Batch 11) vs. `concepts.md` & `architecture-overview.md` (Batch 09 `#1408`) | Cross-linked set | Technical axis tables and proof contracts stay in `reference-catalog-feed.md`; mental models stay in Batch 09. |
| Programmatic `--json` & exit-status contract vs. starter snippets | `site/{en,ja}/docs/api-json-automation.md` (Batch 11) vs. `examples.md` & `recipes.md` (Batch 10 `#1409`) | Cross-linked set | Formal automation boundary stays in `api-json-automation.md`; copyable examples/recipes stay in Batch 10. |

## 5. Cross-Link & EN↔JA Bilingual Link Matrix（相互リンク・対訳リンク表）

| Staged File | EN↔JA Bilingual Pair Link | Batch 11 Sibling Links | Prior Batch Clean Relative Links |
| --- | --- | --- | --- |
| `site/en/docs/reference-catalog-feed.md` | `../../ja/docs/reference-catalog-feed.md` | `api-json-automation.md`, `cli-reference.md` | `concepts.md`, `architecture-overview.md`, `download.md`, `verify.md`, `../../../docs/VERSIONING.md` |
| `site/ja/docs/reference-catalog-feed.md` | `../../en/docs/reference-catalog-feed.md` | `api-json-automation.md`, `cli-reference.md` | `concepts.md`, `architecture-overview.md`, `download.md`, `verify.md`, `../../../docs/VERSIONING_ja.md` |
| `site/en/docs/api-json-automation.md` | `../../ja/docs/api-json-automation.md` | `reference-catalog-feed.md`, `cli-reference.md` | `examples.md`, `recipes.md`, `download.md`, `verify.md`, `../../../docs/VERSIONING.md` |
| `site/ja/docs/api-json-automation.md` | `../../en/docs/api-json-automation.md` | `reference-catalog-feed.md`, `cli-reference.md` | `examples.md`, `recipes.md`, `download.md`, `verify.md`, `../../../docs/VERSIONING_ja.md` |
| `site/en/docs/cli-reference.md` | `../../ja/docs/cli-reference.md` | `reference-catalog-feed.md`, `api-json-automation.md` | `getting-started.md`, `cli-quick-reference.md`, `download.md`, `verify.md`, `../../../docs/VERSIONING.md` |
| `site/ja/docs/cli-reference.md` | `../../en/docs/cli-reference.md` | `reference-catalog-feed.md`, `api-json-automation.md` | `getting-started.md`, `cli-quick-reference.md`, `download.md`, `verify.md`, `../../../docs/VERSIONING_ja.md` |
