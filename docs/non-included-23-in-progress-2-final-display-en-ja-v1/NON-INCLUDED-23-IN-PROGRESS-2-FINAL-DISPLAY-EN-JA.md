# [PRE-PUBLICATION DRAFT] Non-Included 23 + In-Progress 2 Final Display Copy (EN/JA, 50 Units)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Final EN/JA public-apply display copy for **23 non-included items + 2 in-progress items (`wrappers`, `pgsodium`) = 25 display entries × EN/JA = 50 copy units**.
> Mechanically derived from `catalog#33` (`site/data/not-included.json`, 31 items) minus `#1922` Pattern 1 `removedFromInProgress` (8 items), integrating `#1939` and `#1912`.
> **Unconfirmed items: 0** (all 23 + 2 items verified directly from existing inputs).
> Note: `wrappers` and `pgsodium` appear both as the 2 `in-progress` rows inside the 23 non-included items and as the 2 rows of the dedicated in-progress list.
> No formal inclusion, release publication, signing, merging, upstream submission, catalog/build write, or public posting has occurred.

## Category Breakdown (Provisional Pending Formal Inclusion)

| Category | Count | IDs |
| --- | ---: | --- |
| `in-progress` (対応中) | 2 | `pgsodium`, `wrappers` |
| `planned` (対応予定) | 7 | `file_textarray_fdw`, `pg_lockout`, `pg_prohibit_commands`, `pgroonga`, `pldotnet`, `semver`, `sslutils` |
| `ineligible-by-terms` (条件により収録不可) | 5 | `asp_bluefin`, `citus`, `edb_language_pack`, `plpgsql_sec`, `timescaledb_toolkit` |
| `out-of-scope` (対象外) | 9 | `documentdb`, `edb_commercial_tools`, `periods`, `pg_mooncake`, `pg_net`, `pgagent`, `postgresql_minor_updates`, `vectors`, `zombodb` |

## Deferred 7 Handling (Unchanged from `#1939` / `#1922`)

- Inside 23 non-included items (5): `citus`, `documentdb`, `pg_mooncake`, `pg_net`, `zombodb` (reason-only wording, no promise of inclusion).
- Outside `catalog#33` 31 baseline (2): `parquet_fdw`, `parquet_s3_fdw` (unchanged).

## Placeholders (11 — Identical Set in EN/JA)

- `{{CONFIRMED_NOT_INCLUDED_TOTAL}}`
- `{{CONFIRMED_IN_PROGRESS_COUNT}}`
- `{{CONFIRMED_PLANNED_COUNT}}`
- `{{CONFIRMED_INELIGIBLE_COUNT}}`
- `{{CONFIRMED_OUT_OF_SCOPE_COUNT}}`
- `{{CONFIRMED_IN_PROGRESS_IDS}}`
- `{{LAST_CONFIRMED_DATE_UTC}}`
- `{{PUBLIC_NOT_INCLUDED_URL_EN}}`
- `{{PUBLIC_NOT_INCLUDED_URL_JA}}`
- `{{PUBLIC_IN_PROGRESS_URL_EN}}`
- `{{PUBLIC_IN_PROGRESS_URL_JA}}`

> Full 50 EN/JA display units are defined in `non-included-23-in-progress-2-final-display-en-ja.json` and validated by `test_non_included_23_in_progress_2_final_display.py`.
