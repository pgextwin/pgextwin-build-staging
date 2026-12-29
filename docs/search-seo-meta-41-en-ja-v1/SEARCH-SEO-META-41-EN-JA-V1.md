# [PRE-PUBLICATION DRAFT] Search & SEO/OGP Metadata Copy (41 Items / 82 EN/JA Units)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Provides ready-to-apply EN/JA `title`, `metaDescription`, `ogTitle`, `ogDescription`, and `searchKeywords` for 41 items (Approved 16 + Non-included 23 + In-progress 2 = **82 localized units**).
> Grounded in `#1966` (v5, 546 units), `#1952` (non-included 23 + in-progress 2), and `#1946` (approved 16 search keywords). Human-facing copy is owned by **Gemini app Task**.
> Zero fabricated release dates, tags, SHA-256 values, or unconfirmed PG majors. No formal inclusion, publication, signing, merging, upstream submission, external registration, or `catalog`/`build` writes.

## Summary Counts

- **Total entities**: **41** (`approved_16`: 16 / `not_included_23`: 23 / `in_progress_2`: 2)
- **Ready localized units**: **82** (**EN: 41** / **JA: 41**)
- **Remaining placeholders**: **1 type** — `{{CONFIRMED_PG_MAJORS}}` in **9 entities / 18 localized units** (the 9 approved extensions awaiting final PG major matrix confirmation; 32 entities / 64 units have 0 placeholders)
- **Dedup check**: No existing open staging PR covers SEO/OGP metadata (`title`, `metaDescription`, `ogTitle`, `ogDescription`). `#1946` keywords for the approved 16 are inherited without contradiction.
- **Deferred 7 & In-progress 2**: `citus` (`ineligible-by-terms`), `documentdb` / `pg_mooncake` / `pg_net` / `zombodb` (`out-of-scope`) retain their exact `#1952` non-included categories; `parquet_fdw` and `parquet_s3_fdw` remain untouched; `wrappers` and `pgsodium` remain `in-progress`.

## Entity Coverage Table (41 Entities)

| Group | Entity ID | Status | Placeholders | EN Title |
| --- | --- | --- | --- | --- |
| `approved_16` | `pg_stat_kcache` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | pg_stat_kcache for Windows x64 — pgextwin |
| `approved_16` | `pg_uuidv7` | Approved (Pre-Publication) | `none` | pg_uuidv7 for Windows x64 — pgextwin |
| `approved_16` | `pg_similarity` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | pg_similarity for Windows x64 — pgextwin |
| `approved_16` | `pg_jieba` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | pg_jieba for Windows x64 — pgextwin |
| `approved_16` | `zhparser` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | zhparser for Windows x64 — pgextwin |
| `approved_16` | `vectorscale` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | vectorscale for Windows x64 — pgextwin |
| `approved_16` | `icu_ext` | Approved (Pre-Publication) | `none` | icu_ext for Windows x64 — pgextwin |
| `approved_16` | `hll` | Approved (Pre-Publication) | `none` | hll for Windows x64 — pgextwin |
| `approved_16` | `pg_hashids` | Approved (Pre-Publication) | `none` | pg_hashids for Windows x64 — pgextwin |
| `approved_16` | `sqlite_fdw` | Approved (Pre-Publication) | `none` | sqlite_fdw for Windows x64 — pgextwin |
| `approved_16` | `pg_graphql` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | pg_graphql for Windows x64 — pgextwin |
| `approved_16` | `pg_jsonschema` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | pg_jsonschema for Windows x64 — pgextwin |
| `approved_16` | `pg_statsinfo` | Approved (Pre-Publication) | `none` | pg_statsinfo for Windows x64 — pgextwin |
| `approved_16` | `pg_tokenizer` | Approved (Pre-Publication) | `none` | pg_tokenizer for Windows x64 — pgextwin |
| `approved_16` | `pg_parquet` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | pg_parquet for Windows x64 — pgextwin |
| `approved_16` | `odbc_fdw` | Approved (Pre-Publication) | `{{CONFIRMED_PG_MAJORS}}` | odbc_fdw for Windows x64 — pgextwin |
| `not_included_23` | `pgsodium` | In Progress | `none` | pgsodium (In Progress) — Non-included items | pgextwin |
| `not_included_23` | `wrappers` | In Progress | `none` | Supabase Wrappers (wrappers) (In Progress) — Non-included items | pgextwin |
| `not_included_23` | `file_textarray_fdw` | Planned | `none` | file_textarray_fdw (Planned) — Non-included items | pgextwin |
| `not_included_23` | `pg_lockout` | Planned | `none` | pg_lockout (Planned) — Non-included items | pgextwin |
| `not_included_23` | `pg_prohibit_commands` | Planned | `none` | pg_prohibit_commands (Planned) — Non-included items | pgextwin |
| `not_included_23` | `pgroonga` | Planned | `none` | PGroonga (Planned) — Non-included items | pgextwin |
| `not_included_23` | `pldotnet` | Planned | `none` | PL/.NET (Planned) — Non-included items | pgextwin |
| `not_included_23` | `semver` | Planned | `none` | semver (Planned) — Non-included items | pgextwin |
| `not_included_23` | `sslutils` | Planned | `none` | sslutils (Planned) — Non-included items | pgextwin |
| `not_included_23` | `asp_bluefin` | Ineligible by Terms | `none` | ASP Bluefin (Ineligible by Terms) — Non-included items | pgextwin |
| `not_included_23` | `citus` | Ineligible by Terms | `none` | Citus (Ineligible by Terms) — Non-included items | pgextwin |
| `not_included_23` | `edb_language_pack` | Ineligible by Terms | `none` | EDB Language Pack (Ineligible by Terms) — Non-included items | pgextwin |
| `not_included_23` | `plpgsql_sec` | Ineligible by Terms | `none` | plpgsql_sec (Ineligible by Terms) — Non-included items | pgextwin |
| `not_included_23` | `timescaledb_toolkit` | Ineligible by Terms | `none` | TimescaleDB Toolkit (Ineligible by Terms) — Non-included items | pgextwin |
| `not_included_23` | `documentdb` | Out of Scope | `none` | DocumentDB (Out of Scope) — Non-included items | pgextwin |
| `not_included_23` | `edb_commercial_tools` | Out of Scope | `none` | EDB commercial tools (Out of Scope) — Non-included items | pgextwin |
| `not_included_23` | `periods` | Out of Scope | `none` | periods (Out of Scope) — Non-included items | pgextwin |
| `not_included_23` | `pg_mooncake` | Out of Scope | `none` | pg_mooncake (Out of Scope) — Non-included items | pgextwin |
| `not_included_23` | `pg_net` | Out of Scope | `none` | pg_net (Out of Scope) — Non-included items | pgextwin |
| `not_included_23` | `pgagent` | Out of Scope | `none` | pgAgent (Out of Scope) — Non-included items | pgextwin |
| `not_included_23` | `postgresql_minor_updates` | Out of Scope | `none` | PostgreSQL server installers and minor updates (Out of Scope) — Non-included items | pgextwin |
| `not_included_23` | `vectors` | Out of Scope | `none` | pgvecto.rs (vectors) (Out of Scope) — Non-included items | pgextwin |
| `not_included_23` | `zombodb` | Out of Scope | `none` | ZomboDB (Out of Scope) — Non-included items | pgextwin |
| `in_progress_2` | `wrappers` | In Progress | `none` | Supabase Wrappers (wrappers) (In Progress) — Packaging Status | pgextwin |
| `in_progress_2` | `pgsodium` | In Progress | `none` | pgsodium (In Progress) — Packaging Status | pgextwin |

> Full 82-unit EN/JA dataset: `search-seo-meta-41-en-ja-v1.json` (validated by `test_search_seo_meta_41_en_ja_v1.py`).
