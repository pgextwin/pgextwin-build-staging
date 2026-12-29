# [PRE-PUBLICATION DRAFT] Verifiable Subset Replacement Pack Part 2 (EN/JA)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Extends `#1961` (`3d356daa28f933e85cf1144545d1aea19af810e2`, **304 units**) with deterministic replacements verified against published `pgextwin/catalog` (`main`, GitHub Pages `https://pgextwin.github.io/catalog/`, Release `cli-v1.0.0`).
> Zero guessing. Deferred 7 untouched. `wrappers` maintained `in-progress`. No formal inclusion, publication, signing, merging, upstream submission, workflow dispatch, or `catalog`/`build` writes.

## Replacement Numerator (v3 → +Part 2)

- **Part 2 delta units**: **+234** (**EN: +117** / **JA: +117** / **shared: +0**)
- **Cumulative replaced direct-input units**: **304 → 538** (**EN: 255** / **JA: 255** / **shared: 28**)
- **Updated entries**: **112** (out of 137)
- **Remaining (B) placeholder types**: **18 → 12** (eliminated 6 types)

## Per-Placeholder Verification & Disposition (7 Targets)

| Placeholder | v3 Entries | Replaced Entries | EN | JA | Remaining | Verified Value / Reason |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `{{CATALOG_DETAIL_URL_EN}}` | 64 | 64 | 64 | 0 | 0 | `https://pgextwin.github.io/catalog/en/#pkg-<ext>` (70 existing packages on `site/en/index.html`; no standalone `extensions/<ext>.html`) |
| `{{CATALOG_DETAIL_URL_JA}}` | 64 | 64 | 0 | 64 | 0 | `https://pgextwin.github.io/catalog/ja/#pkg-<ext>` (70 existing packages on `site/ja/index.html`; no standalone `extensions/<ext>.html`) |
| `{{CATALOG_PAGE_URL_EN}}` | 16 | 16 | 16 | 0 | 0 | `https://pgextwin.github.io/catalog/en/` (`site/sitemap.xml`) |
| `{{CATALOG_PAGE_URL_JA}}` | 16 | 16 | 0 | 16 | 0 | `https://pgextwin.github.io/catalog/ja/` (`site/sitemap.xml`) |
| `{{MIGRATION_NOTES_URL}}` | 16 | 16 | 16 | 16 | 0 | `https://pgextwin.github.io/catalog/{en,ja}/docs/upgrade-uninstall.html` (`site/sitemap.xml`) |
| `{{CLI_VERSION}}` | 16 | 16 | 16 | 16 | 0 | `cli-v1.0.0` (published 2026-12-28T04:38:37Z; `#1948` describes current install-enabled CLI `--apply`/dry-run workflow) |
| `{{PG_MAJOR}}` | 16 | 5 | 5 | 5 | 11 | `18` for PG18 single-slot only (`icu_ext`, `hll`, `pg_hashids`, `sqlite_fdw`, `pg_statsinfo`); 11 multi-major/unconfirmed kept pending |

> **Note on `#pkg-<ext>` hash links**: Both `site/en/index.html` and `site/ja/index.html` use `<details class="pkg" id="pkg-<ext>">` consistently across all 70 published package cards. Note that `site/assets/filter.js` does not auto-open `<details>` by URL fragment.

## Updated Remaining (B) Placeholder Types (12)

| Placeholder | Remaining Entries | Confirmation Condition |
| --- | ---: | --- |
| `{{ASSET_SHA256_TABLE}}` | 96 | After formal signing and Release asset upload |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | After formal release tag creation (new=windows.1, odbc_fdw=windows.2) |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | After formal build & signing |
| `{{CONFIRMED_PG_MAJORS}}` | 63 | Confirm final PG major matrix for remaining 9 extensions post-build/verification |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | At formal inclusion cutover |
| `{{PG_MAJOR}}` | 11 | Multi-major or unconfirmed PG extensions (11 of 16); single major not deterministically fixed |
| `{{PREVIOUS_PACKAGE_TAG}}` | 32 | Confirm prior live tag at release cut |
| `{{RELEASE_DATE_UTC}}` | 96 | At public Release publication |
| `{{RELEASE_TAG_URL}}` | 96 | After GitHub Release publication |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | After catalog search index build |
| `{{STAGING_DIR}}` | 16 | Kept as placeholder by design |
| `{{UPSTREAM_VERSION}}` | 2 | At formal inclusion cutover |

> Fixed stale wording from v3 Markdown: `{{CONFIRMED_PG_MAJORS}}` reason now accurately states **remaining 9 extensions** (matching `remainingPgMajorsExtensions9`, JSON count **63**).
