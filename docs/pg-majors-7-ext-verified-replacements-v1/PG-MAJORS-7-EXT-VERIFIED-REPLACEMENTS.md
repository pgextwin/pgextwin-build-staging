# [PRE-PUBLICATION DRAFT] `{{CONFIRMED_PG_MAJORS}}` Verified Replacements (7-Ext Non-Overlap Scope)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Dual-verification audit (staging primary record + live upstream repository) for 7 non-dot-overlapping extensions from `#1956` (**49 entries**).
> Excludes `pg_jsonschema`, `pg_graphql`, `pg_parquet`, `pg_statsinfo`, and `pg_tokenizer` (no overlap with dot). Existing PRs untouched.

## Summary & Numerator

- **Confirmed & replaced**: **`pg_uuidv7` only** (**7 `#1956` entries** → **0 → 16 direct-input units**: `EN: 6` / `JA: 6` / `shared: 4`)
  - Staging `#1931`: `PostgreSQL 15-19` / `PostgreSQL 15〜19`
  - Upstream `fboulnois/pg_uuidv7` README: verbatim `"Postgres 13 through 19"`
- **Kept as (B) remaining**: **6 extensions / 42 entries** (no guessing)
- **Updated (B) remaining types**: **18 types** (unchanged count because 9 extensions remain in `{{CONFIRMED_PG_MAJORS}}`)
- **`{{CONFIRMED_PG_MAJORS}}` remaining entries in `#1956`**: **70 → 63** (6 unreplaced in this scope + 3 excluded dot-overlap extensions × 7 layers)

## Unreplaced Extensions (6 — Kept as (B) Remaining)

| Extension | Entries | Reason |
| --- | ---: | --- |
| `pg_stat_kcache` | 7 | PG19 not explicitly confirmed on upstream README; kept as (B) placeholder |
| `pg_similarity` | 7 | PG15-19 range not explicitly confirmed on upstream README; kept as (B) placeholder |
| `odbc_fdw` | 7 | PG15/16/19 not explicitly confirmed in upstream README; kept as (B) placeholder |
| `vectorscale` | 7 | Staging-vs-upstream range mismatch (PG15-18 vs pg15..pg19); kept as (B) placeholder |
| `pg_jieba` | 7 | Neither side explicitly confirms target PG15-19 range; kept as (B) placeholder |
| `zhparser` | 7 | Neither side explicitly confirms target PG15-19 range; kept as (B) placeholder |

> Full `before` -> `after` replacement entries: `pg-majors-7-ext-verified-replacements.json` (validated by `test_pg_majors_7_ext_verified_replacements.py`).
