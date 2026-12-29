# [PRE-PUBLICATION DRAFT] Public-Apply EN/JA Manifest (Direct Input)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Machine-readable apply manifest indexing all approved 16-extension EN/JA drafts (`#1935`/`#1937`/`#1938`/`#1942`/`#1943`/`#1944`/`#1946`/`#1947`/`#1948`/`#1949`/`#1951`) plus non-included 23 + in-progress 2 display copy (`#1952`).
> Does **not** duplicate existing copy prose, does **not** touch deferred 7 classification, and keeps `wrappers` under `in-progress`.
> No formal inclusion, release publication, signing, merging, upstream submission, catalog/build write, or public posting has occurred.

## Manifest Counts

- **Total EN/JA pairs**: **137** (`EN: 137` / `JA: 137` / **total localized units: 274**)
- Approved 16 extensions × 7 layers: `112` EN/JA pairs (`224` localized units)
- Non-included 23 items (`#1952`): `23` EN/JA pairs (`46` localized units)
- In-progress 2 items (`#1952`, `wrappers` / `pgsodium`): `2` EN/JA pairs (`4` localized units)
- Entries with remaining placeholders: **137/137** (`22` distinct entry-level placeholders; `31` distinct across all 12 source PRs)

## Mandatory Constraints Preserved

- 15 newly included extensions: initial public revision `windows.1`
- `vectorscale`: `windows.2` / `windows.3` excluded as initial public release; permanent aggregate NOTICE (`THIRD_PARTY_NOTICES.txt`)
- `odbc_fdw`: existing-extension update at `windows.2` (fork switch `CartoDB/odbc_fdw` → `ShutenOishi/odbc_fdw`)
- `pg_statsinfo`: PG18 single-slot lead (PG19 excluded), **no `CREATE EXTENSION`** (`shared_preload_libraries` + restart + `share/contrib/` SQL)
- `pg_tokenizer`: PG15–18 only (PG19 unsupported upstream)
- `pg_parquet`: redistribution NOTICE (`THIRD-PARTY-NOTICES.md`)
- `pg_uuidv7`: mandatory MPL-2.0 corresponding source ZIP (`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`)
- `wrappers`: maintained in `in-progress`; deferred 7 untouched

## Placeholder Occurrence Breakdown (Entry-Level)

| Placeholder | Entry Count | Pending Reason |
| --- | ---: | --- |
| `{{ASSET_SHA256_TABLE}}` | 96 | Awaits final signed artifact SHA-256 checksum table |
| `{{CATALOG_DETAIL_URL_EN}}` | 64 | Awaits published EN extension detail page URL |
| `{{CATALOG_DETAIL_URL_JA}}` | 64 | Awaits published JA extension detail page URL |
| `{{CATALOG_PAGE_URL_EN}}` | 16 | Awaits published EN catalog page URL |
| `{{CATALOG_PAGE_URL_JA}}` | 16 | Awaits published JA catalog page URL |
| `{{CLI_GUIDE_URL}}` | 32 | Awaits published CLI guide URL at release cut |
| `{{CLI_VERSION}}` | 16 | Awaits target pgextwin CLI release version at release cut |
| `{{CONFIRMED_IN_PROGRESS_COUNT}}` | 2 | Awaits final post-inclusion in-progress count confirmation |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | Awaits final signed release tag name |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | Awaits final confirmed package version string post-build/signing |
| `{{CONFIRMED_PG_MAJORS}}` | 112 | Awaits final confirmed PostgreSQL major matrix per extension |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | Awaits final formal-inclusion confirmation date (UTC) |
| `{{MIGRATION_NOTES_URL}}` | 16 | Awaits published migration notes anchor/URL |
| `{{PG_MAJOR}}` | 16 | User-supplied runtime PostgreSQL major placeholder in CLI command examples |
| `{{PREVIOUS_PACKAGE_TAG}}` | 32 | Awaits verification of prior included package tag for update diff |
| `{{RELEASE_DATE_UTC}}` | 96 | Awaits actual public release timestamp (UTC) |
| `{{RELEASE_TAG_URL}}` | 96 | Awaits live GitHub release tag URL after publication |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | Awaits final catalog search index rebuild timestamp (UTC) |
| `{{STAGING_DIR}}` | 16 | User-supplied local staging directory path placeholder in CLI command examples |
| `{{SUPPORT_DISCUSSIONS_URL}}` | 16 | Awaits published GitHub Discussions support URL |
| `{{UPSTREAM_REPO_URL}}` | 16 | Awaits final verified upstream link slot binding |
| `{{UPSTREAM_VERSION}}` | 32 | Awaits final confirmed upstream version per extension at formal inclusion cut |

> Full machine-readable manifest: `public-apply-en-ja-manifest.json` (validated by `test_public_apply_en_ja_manifest.py`).
