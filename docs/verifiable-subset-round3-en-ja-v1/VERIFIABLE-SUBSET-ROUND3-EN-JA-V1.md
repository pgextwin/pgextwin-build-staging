# [PRE-PUBLICATION DRAFT] Verifiable Subset Round 3 (EN/JA)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Audits all 12 remaining (B) placeholder types from `#1963` (`9a71ec3bd4fbb849957a567a2b6e587fe445a581`, **538 units**) against published `pgextwin/build`, `pgextwin/catalog`, `ShutenOishi/odbc_fdw`, and `CartoDB/odbc_fdw`.
> Zero guessing. Deferred 7 untouched. `wrappers` maintained `in-progress`. No formal inclusion, publication, signing, merging, upstream submission, external registration, billing, workflow dispatch, or `catalog`/`build` writes.

## Replacement Numerator (v4 → +Round 3)

- **Round 3 delta units**: **+8** (**EN: +4** / **JA: +4** / **shared: +0**)
- **Cumulative replaced direct-input units**: **538 → 546** (**EN: 259** / **JA: 259** / **shared: 28**)
- **Round 3 updated entries**: **2** value-replaced (`version_notation_migration:odbc_fdw`, `release_notes:odbc_fdw`) + **30** N/A-resolved (new 15 extensions for `{PREVIOUS_PACKAGE_TAG}`, 0 units counted)
- **Cumulative entries with applied replacements**: **114 / 137** (both `odbc_fdw` entries were already counted in v4)
- **Remaining (B) placeholder types**: **12 → 10** (eliminated 2 types: `{PREVIOUS_PACKAGE_TAG}`, `{UPSTREAM_VERSION}`)

## Round 3 Audit of All 12 (B) Types

| Placeholder | v4 Entries | Replaced | N/A Resolved | Remaining | Units (EN/JA) | Disposition & Evidence |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `{{UPSTREAM_VERSION}}` | 2 | 2 | 0 | 0 | 2/2 | RESOLVED_VERIFIED: odbc_fdw (2 entries: #1949, #1951) verified as 0.5.2.3 via ShutenOishi/odbc_fdw git tag 0.5.2.3 (7e2dc8e9e43f687aa10fc8e4b1caf56b7b5b58d1), CartoDB/odbc_fdw git tag 0.5.2.3, published pgextwin/build odbc_fdw/v0.5.2.3-windows.1, and catalog registry/current.json. |
| `{{PREVIOUS_PACKAGE_TAG}}` | 32 | 2 | 30 | 0 | 2/2 | RESOLVED_VERIFIED_AND_NA: odbc_fdw (2 entries: #1949, #1951) verified as odbc_fdw/v0.5.2.3-windows.1 via published pgextwin/build release and catalog registry/current.json (+4 units). Remaining 15 new extensions (30 entries) have no prior published release and 0 occurrences in their #1949/#1951 EN/JA bodies -> resolved as N/A (0 units counted). |
| `{{ASSET_SHA256_TABLE}}` | 96 | 0 | 0 | 96 | 0/0 | PENDING_GENUINE_VALUE: Requires formal signed Release assets (15 new extensions unpublished; odbc_fdw/v0.5.2.3-windows.2 is draft=true). |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | 0 | 0 | 32 | 0/0 | PENDING_GENUINE_VALUE: Requires published formal release tag (15 new extensions unpublished; odbc_fdw/v0.5.2.3-windows.2 is draft=true). |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | 0 | 0 | 80 | 0/0 | PENDING_GENUINE_VALUE: Requires formal signed build and published release. |
| `{{CONFIRMED_PG_MAJORS}}` | 63 | 0 | 0 | 63 | 0/0 | PENDING_GENUINE_VALUE: Remaining 9 extensions still require final post-build/verification PG major matrix confirmation. |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | 0 | 0 | 25 | 0/0 | PENDING_GENUINE_VALUE: Set at formal inclusion cutover. |
| `{{PG_MAJOR}}` | 11 | 0 | 0 | 11 | 0/0 | PENDING_MULTI_OR_UNCONFIRMED: 11 multi-major or unconfirmed extensions cannot be reduced to a single PG major. |
| `{{RELEASE_DATE_UTC}}` | 96 | 0 | 0 | 96 | 0/0 | PENDING_GENUINE_VALUE: Set upon public GitHub Release publication. |
| `{{RELEASE_TAG_URL}}` | 96 | 0 | 0 | 96 | 0/0 | PENDING_GENUINE_VALUE: Set upon public GitHub Release publication. |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | 0 | 0 | 16 | 0/0 | PENDING_GENUINE_VALUE: Set after catalog search index build at cutover. |
| `{{STAGING_DIR}}` | 16 | 0 | 0 | 16 | 0/0 | KEPT_BY_DESIGN: User-local staging directory placeholder kept by design. |

## Remaining (B) Placeholder Types (10)

| Placeholder | Remaining Entries | Confirmation Condition |
| --- | ---: | --- |
| `{{ASSET_SHA256_TABLE}}` | 96 | After formal signing and Release asset upload |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | After formal release tag creation (new=windows.1, odbc_fdw=windows.2) |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | After formal build & signing |
| `{{CONFIRMED_PG_MAJORS}}` | 63 | Confirm final PG major matrix for remaining 9 extensions post-build/verification |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | At formal inclusion cutover |
| `{{PG_MAJOR}}` | 11 | Multi-major or unconfirmed PG extensions (11 of 16); single major not deterministically fixed |
| `{{RELEASE_DATE_UTC}}` | 96 | At public Release publication |
| `{{RELEASE_TAG_URL}}` | 96 | After GitHub Release publication |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | After catalog search index build |
| `{{STAGING_DIR}}` | 16 | Kept as placeholder by design |
