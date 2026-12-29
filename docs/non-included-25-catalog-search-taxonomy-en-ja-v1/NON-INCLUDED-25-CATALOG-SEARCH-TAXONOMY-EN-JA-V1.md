# [PRE-PUBLICATION DRAFT] Non-Included 23 + In-Progress 2 Catalog Search Taxonomy (EN/JA, 25 Items / 50 Units)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Companion to `#1946` (which covers the **approved 16** extensions only — zero duplication). Human-facing copy owner: **Gemini app Task**.
> Provides structured `domainCategoryId`, `statusCategoryId`, `tags`, `keywords` (reused from `#1967`), `relatedExtensions`, and `filterFacet` for **25 items × EN/JA = 50 units**.
> No formal inclusion, publication, signing, merging, upstream submission, external registration, or `catalog`/`build` writes.

## Summary Counts

- **Total entities**: **25** (`not_included_23`: 23 / `in_progress_2`: 2)
- **Ready units**: **50** (**EN: 25** / **JA: 25**)
- **Remaining placeholders**: **1 type** — `{{SEARCH_INDEX_UPDATED_UTC}}` (**25 entities / 50 units**, set when catalog search index is built at cutover)
- **Dedup check**: `#1946` covers approved 16 only; no existing open PR covers tags/domain taxonomy/facets for non-included 23 + in-progress 2.

## Coverage Table (25 Entities)

| Group | Entity ID | Status Category | Domain Category | EN Tags |
| --- | --- | --- | --- | --- |
| `not_included_23` | `pgsodium` | `in-progress` | `security` | cryptography, libsodium, in-progress |
| `not_included_23` | `wrappers` | `in-progress` | `fdw` | supabase, fdw, in-progress |
| `not_included_23` | `file_textarray_fdw` | `planned` | `fdw` | fdw, text-array, planned |
| `not_included_23` | `pg_lockout` | `planned` | `security` | auth, lockout, planned |
| `not_included_23` | `pg_prohibit_commands` | `planned` | `security` | ddl, policy, planned |
| `not_included_23` | `pgroonga` | `planned` | `text-search` | full-text-search, japanese, planned |
| `not_included_23` | `pldotnet` | `planned` | `procedural-languages` | dotnet, csharp, planned |
| `not_included_23` | `semver` | `planned` | `data-types` | versioning, data-type, planned |
| `not_included_23` | `sslutils` | `planned` | `security` | ssl, tls, planned |
| `not_included_23` | `asp_bluefin` | `ineligible-by-terms` | `operations` | edb, license-restricted |
| `not_included_23` | `citus` | `ineligible-by-terms` | `distributed` | distributed, sharding, license-restricted |
| `not_included_23` | `edb_language_pack` | `ineligible-by-terms` | `procedural-languages` | edb, plpython, plperl, license-restricted |
| `not_included_23` | `plpgsql_sec` | `ineligible-by-terms` | `security` | plpgsql, license-restricted |
| `not_included_23` | `timescaledb_toolkit` | `ineligible-by-terms` | `analytics` | time-series, license-restricted |
| `not_included_23` | `documentdb` | `out-of-scope` | `distributed` | document-db, bson, out-of-scope |
| `not_included_23` | `edb_commercial_tools` | `out-of-scope` | `operations` | edb, commercial, out-of-scope |
| `not_included_23` | `periods` | `out-of-scope` | `data-types` | temporal, sql-2011, out-of-scope |
| `not_included_23` | `pg_mooncake` | `out-of-scope` | `analytics` | columnstore, iceberg, out-of-scope |
| `not_included_23` | `pg_net` | `out-of-scope` | `networking` | async-http, out-of-scope |
| `not_included_23` | `pgagent` | `out-of-scope` | `operations` | scheduler, discontinued, out-of-scope |
| `not_included_23` | `postgresql_minor_updates` | `out-of-scope` | `server-installer` | installer, core-server, out-of-scope |
| `not_included_23` | `vectors` | `out-of-scope` | `vector` | vector-search, out-of-scope |
| `not_included_23` | `zombodb` | `out-of-scope` | `text-search` | elasticsearch, archived, out-of-scope |
| `in_progress_2` | `wrappers` | `in-progress` | `fdw` | supabase, fdw, in-progress, in-progress-list |
| `in_progress_2` | `pgsodium` | `in-progress` | `security` | cryptography, libsodium, in-progress, in-progress-list |
