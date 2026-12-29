# [PRE-PUBLICATION DRAFT] Final Public-Apply Package v4 (EN/JA)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Integrates `#1961` final apply package v3 (**304 units**) and `#1962` verifiable subset part 2 (**234 units**) with zero duplicates and zero conflicts.
> Existing PRs untouched. Zero guessing. Deferred 7 untouched. `wrappers` maintained `in-progress`. No formal inclusion, publication, signing, merging, upstream submission, public posting, workflow dispatch, or `catalog`/`build` writes.

## Applied Direct-Input Numerator (v3 → v4)

- **Total replaced direct-input units**: **304 → 538** (**EN: 255** / **JA: 255** / **shared: 28**)
  - `#1954` (`{{CONFIRMED_PG_MAJORS}}`, 6 ext): **96** (`EN: 36` / `JA: 36` / `shared: 24`)
  - `#1955` (A confirmed URLs): **114** (`EN: 57` / `JA: 57` / `shared: 0`)
  - `#1957` (`{{UPSTREAM_REPO_URL}}` 7 + `{{CONFIRMED_IN_PROGRESS_COUNT}}` 2): **18** (`EN: 9` / `JA: 9` / `shared: 0`)
  - `#1958` (`pg_uuidv7` `{{CONFIRMED_PG_MAJORS}}` = PG15–19): **16** (`EN: 6` / `JA: 6` / `shared: 4`)
  - `#1960` (`{{UPSTREAM_VERSION}}`, 15/16 ext): **60** (`EN: 30` / `JA: 30` / `shared: 0`)
  - `#1962` (verifiable subset part 2: catalog detail/page URLs, migration notes URL, `cli-v1.0.0`, PG18 single-slot `{{PG_MAJOR}}`): **234** (`EN: 117` / `JA: 117` / `shared: 0`)
- **Entries with applied replacements**: **114 / 137** (v3: 86 → v4: 114)
- **Entries with (B) remaining**: **137 / 137**
- **Remaining (B) placeholder types**: **18 → 12** (6 types eliminated in `#1962`: `{{CATALOG_DETAIL_URL_EN}}`, `{{CATALOG_DETAIL_URL_JA}}`, `{{CATALOG_PAGE_URL_EN}}`, `{{CATALOG_PAGE_URL_JA}}`, `{{MIGRATION_NOTES_URL}}`, `{{CLI_VERSION}}`)

## Remaining (B) Placeholder Types (12)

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

> Full 137-entry v4 apply package: `public-apply-final-package-en-ja-v4.json` (validated by `test_public_apply_final_package_en_ja_v4.py`).
