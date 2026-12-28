# Third-party notices
The root PostgreSQL License covers pgextwin’s own build infrastructure and documentation. It does not replace an extension’s license, the terms on a bundled library, or attribution on an upstream-derived source fragment. Keep the complete applicable notices with the source and binaries. A package label alone is not the license grant.

## Component notices
The files below carry the applicable texts, copyright holders and disclaimers. For a given PostgreSQL major, use the source pins and license entries in that extension’s declaration. Some extensions select different sources by major. Windows packages include the applicable notices.

| Component | Notices |
|---|---|
| anon | [LICENSE](extensions/anon/licenses/LICENSE) |
| credcheck | [LICENSE](extensions/credcheck/licenses/LICENSE) |
| duckdb_fdw | [LICENSE](extensions/duckdb_fdw/licenses/LICENSE), [LICENSE-duckdb](extensions/duckdb_fdw/licenses/LICENSE-duckdb) |
| h3 | [LICENSE](extensions/h3/licenses/LICENSE), [NOTICE-h3-core](extensions/h3/licenses/NOTICE-h3-core) |
| http | [LICENSE](extensions/http/licenses/LICENSE), [LICENSE-curl](extensions/http/licenses/LICENSE-curl) |
| hypopg | [LICENSE](extensions/hypopg/licenses/LICENSE) |
| index_advisor | [LICENSE](extensions/index_advisor/licenses/LICENSE) |
| odbc_fdw | [LICENSE](extensions/odbc_fdw/licenses/LICENSE) |
| orafce | [LICENSE](extensions/orafce/licenses/LICENSE) |
| pg_bigm | [LICENSE](extensions/pg_bigm/licenses/LICENSE) |
| pg_cron | [LICENSE](extensions/pg_cron/licenses/LICENSE) |
| pg_dbms_metadata | [LICENSE](extensions/pg_dbms_metadata/licenses/LICENSE) |
| pg_failover_slots | [LICENSE](extensions/pg_failover_slots/licenses/LICENSE) |
| pg_hint_plan | [COPYRIGHT](extensions/pg_hint_plan/licenses/COPYRIGHT), [COPYRIGHT.postgresql](extensions/pg_hint_plan/licenses/pg15_16/COPYRIGHT.postgresql), [COPYRIGHT.postgresql](extensions/pg_hint_plan/licenses/pg17_18/COPYRIGHT.postgresql), [COPYRIGHT.postgresql](extensions/pg_hint_plan/licenses/pg19/COPYRIGHT.postgresql) |
| pg_incremental | [LICENSE](extensions/pg_incremental/licenses/LICENSE) |
| pg_ivm | [LICENSE](extensions/pg_ivm/licenses/LICENSE) |
| pg_partman | [LICENSE](extensions/pg_partman/licenses/LICENSE) |
| pg_permissions | [LICENSE](extensions/pg_permissions/licenses/LICENSE) |
| pg_profile | [LICENSE](extensions/pg_profile/licenses/LICENSE) |
| pg_qualstats | [LICENSE](extensions/pg_qualstats/licenses/LICENSE) |
| pg_repack | [COPYRIGHT](extensions/pg_repack/licenses/COPYRIGHT) |
| pg_show_plans | [LICENSE](extensions/pg_show_plans/licenses/LICENSE) |
| pg_squeeze | [LICENSE](extensions/pg_squeeze/licenses/LICENSE) |
| pg_stat_kcache | [LICENSE](extensions/pg_stat_kcache/licenses/LICENSE), [NOTICE](extensions/pg_stat_kcache/NOTICE) |
| pg_stat_monitor | [LICENSE](extensions/pg_stat_monitor/licenses/LICENSE) |
| pg_statviz | [LICENSE](extensions/pg_statviz/licenses/LICENSE) |
| pg_store_plans | [LICENSE](extensions/pg_store_plans/licenses/LICENSE) |
| pg_textsearch | [LICENSE](extensions/pg_textsearch/licenses/LICENSE), [NOTICE](extensions/pg_textsearch/licenses/NOTICE) |
| pg_tle | [LICENSE](extensions/pg_tle/licenses/LICENSE), [NOTICE](extensions/pg_tle/licenses/NOTICE) |
| pg_track_settings | [LICENSE](extensions/pg_track_settings/licenses/LICENSE) |
| pg_variables | [LICENSE](extensions/pg_variables/licenses/LICENSE) |
| pg_wait_sampling | [LICENSE](extensions/pg_wait_sampling/licenses/LICENSE) |
| pgaudit | [LICENSE](extensions/pgaudit/licenses/LICENSE) |
| pgbouncer_fdw | [LICENSE](extensions/pgbouncer_fdw/licenses/LICENSE) |
| pgfaceting | [LICENSE](extensions/pgfaceting/licenses/LICENSE) |
| pgfr_analyze | [LICENSE](extensions/pgfr_analyze/licenses/LICENSE), [NOTICE](extensions/pgfr_analyze/licenses/NOTICE) |
| pgfr_record | [LICENSE](extensions/pgfr_record/licenses/LICENSE), [NOTICE](extensions/pgfr_record/licenses/NOTICE) |
| pglogical | [COPYRIGHT](extensions/pglogical/licenses/COPYRIGHT), [POSTGRESQL-COPYRIGHT](extensions/pglogical/licenses/POSTGRESQL-COPYRIGHT), [POSTGRESQL-GETOPT-LONG-NOTICE](extensions/pglogical/licenses/POSTGRESQL-GETOPT-LONG-NOTICE) |
| pgmq | [LICENSE](extensions/pgmq/licenses/LICENSE) |
| pgq | [LICENSE](extensions/pgq/licenses/LICENSE) |
| pgtap | [LICENSE](extensions/pgtap/licenses/LICENSE) |
| pldebugger | [LICENSE](extensions/pldebugger/licenses/LICENSE), [UPSTREAM-LICENSE-NOTICE](extensions/pldebugger/licenses/UPSTREAM-LICENSE-NOTICE) |
| plpgsql_check | [LICENSE](extensions/plpgsql_check/licenses/LICENSE) |
| powa | [LICENSE](extensions/powa/licenses/LICENSE) |
| roaringbitmap | [LICENSE](extensions/roaringbitmap/licenses/LICENSE) |
| rum | [LICENSE](extensions/rum/licenses/LICENSE) |
| set_user | [LICENSE](extensions/set_user/licenses/LICENSE) |
| sslutils | [LICENSE](extensions/sslutils/licenses/LICENSE) |
| system_stats | [LICENSE](extensions/system_stats/licenses/LICENSE) |
| tdigest | [LICENSE](extensions/tdigest/licenses/LICENSE) |
| timescaledb | [LICENSE](extensions/timescaledb/licenses/LICENSE), [NOTICE](extensions/timescaledb/licenses/NOTICE) |
| timeseries | [LICENSE](extensions/timeseries/licenses/LICENSE) |
| vector | [LICENSE](extensions/vector/licenses/LICENSE) |
| wal2json | [LICENSE](extensions/wal2json/licenses/LICENSE) |

Some shipped components have distinct provenance:

- DuckDB runtime, Uber H3 core NOTICE and libcurl COPYING: see the separate notices listed under duckdb_fdw, h3 and http.
- pldebugger: the upstream licensing statement and the full Artistic License 2.0 text are separate files.
- pglogical: PostgreSQL-derived code and the three-clause BSD getopt_long notice are distinct from the upstream extension’s COPYRIGHT; see the source notice in the Windows frontend shim and [the PostgreSQL reference](https://raw.githubusercontent.com/postgres/postgres/6a84c5137e820f46f0123276f546eec5b9a56e70/src/port/getopt_long.c).
- pg_repack: the binary includes PostgreSQL components; POSTGRESQL-COPYRIGHT from the pinned PostgreSQL source is also required.
- The TimescaleDB package is built in Apache-only mode. The declaration does not grant rights in Timescale License components.
