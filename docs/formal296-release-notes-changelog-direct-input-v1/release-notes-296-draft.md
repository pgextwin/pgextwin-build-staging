# pgextwin Windows x64 Release Notes Draft (`{{RELEASE_TAG}}` — Frozen `095ebfc6` 296 Slots)

**DRAFT ONLY — NOT PUBLISHED. Replace `{{RELEASE_TAG}}` and `{{CATALOG_URL}}` only after formal publication.**

- **Total slots**: `296` across `63` PostgreSQL extensions (Windows x64, PostgreSQL 15–19)
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`
- **NOTICE + SPDX 2.3 SBOM slots**: `83`
- **HOLD-OWN-01 Policy A gated slots**: `4` (`timeseries|15..18` — omit from live release unless Policy A owner clearance is recorded)

## Included Extensions (63 Extensions / 296 Slots)

| Extension | Upstream | Pinned Version / Ref | PG Majors | Notes |
|---|---|---|---|---|
| `anon` | [gitlab.com/dalibo/postgresql_anonymizer](https://gitlab.com/dalibo/postgresql_anonymizer) | `3.4.0` (`3.4.0`) | 15, 16, 17, 18, 19 | Standard |
| `credcheck` | [github.com/HexaCluster/credcheck](https://github.com/HexaCluster/credcheck) | `6.0` (`v6.0`) | 15, 16, 17, 18, 19 | Standard |
| `duckdb_fdw` | [github.com/alitrack/duckdb_fdw](https://github.com/alitrack/duckdb_fdw) | `2.0.2` (`v2.0.2`) | 15, 16, 17, 18, 19 | Standard |
| `h3` | [github.com/zachasme/h3-pg](https://github.com/zachasme/h3-pg) | `4.2.3` (`04227cb62a7338eb2a655fff875b125de2f043f4`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `http` | [github.com/pramsey/pgsql-http](https://github.com/pramsey/pgsql-http) | `1.7.2` (`v1.7.2`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `hypopg` | [github.com/HypoPG/hypopg](https://github.com/HypoPG/hypopg) | `1.4.6` (`1.4.6`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `index_advisor` | [github.com/supabase/index_advisor](https://github.com/supabase/index_advisor) | `0.2.1` (`v0.2.1`) | 15, 16, 17, 18, 19 | Standard |
| `ip4r` | [github.com/RhodiumToad/ip4r](https://github.com/RhodiumToad/ip4r) | `2.4.3` (`2.4.3`) | 15, 16, 17, 18, 19 | Standard |
| `odbc_fdw` | [github.com/CartoDB/odbc_fdw](https://github.com/CartoDB/odbc_fdw) | `0.5.2.3` (`dfb157dbf75c41381687608caf8fd35e2f973493`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `orafce` | [github.com/orafce/orafce](https://github.com/orafce/orafce) | `4.17.3` (`VERSION_4_17_3`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pg_background` | [github.com/vibhorkum/pg_background](https://github.com/vibhorkum/pg_background) | `2.0.5` (`v2.0.5`) | 15, 16, 17, 18, 19 | Standard |
| `pg_bigm` | [github.com/pgbigm/pg_bigm](https://github.com/pgbigm/pg_bigm) | `1.2` (`v1.2-20261118`) | 15, 16, 17, 18, 19 | Standard |
| `pg_bulkload` | [github.com/ossc-db/pg_bulkload](https://github.com/ossc-db/pg_bulkload) | `3.1.23` (`VERSION3_1_23`) | 18 | Standard |
| `pg_cron` | [github.com/citusdata/pg_cron](https://github.com/citusdata/pg_cron) | `1.6.8` (`v1.6.8`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pg_dbms_metadata` | [github.com/HexaCluster/pg_dbms_metadata](https://github.com/HexaCluster/pg_dbms_metadata) | `1.1.0` (`v1.1.0`) | 15, 16, 17, 18, 19 | Standard |
| `pg_failover_slots` | [github.com/EnterpriseDB/pg_failover_slots](https://github.com/EnterpriseDB/pg_failover_slots) | `1.2.1` (`v1.2.1`) | 15, 16, 17, 18 | Standard |
| `pg_hint_plan` | [github.com/ossc-db/pg_hint_plan](https://github.com/ossc-db/pg_hint_plan) | `1.5.4` (`REL15_1_5_4`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pg_incremental` | [github.com/CrunchyData/pg_incremental](https://github.com/CrunchyData/pg_incremental) | `1.6.1` (`v1.6.1`) | 15, 16, 17, 18, 19 | Standard |
| `pg_ivm` | [github.com/sraoss/pg_ivm](https://github.com/sraoss/pg_ivm) | `1.17` (`v1.17`) | 15, 16, 17, 18, 19 | Standard |
| `pg_jobmon` | [github.com/omniti-labs/pg_jobmon](https://github.com/omniti-labs/pg_jobmon) | `1.4.1` (`v1.4.1`) | 15, 16, 17, 18, 19 | Standard |
| `pg_partman` | [github.com/pgpartman/pg_partman](https://github.com/pgpartman/pg_partman) | `5.5.1` (`v5.5.1`) | 15, 16, 17, 18, 19 | Standard |
| `pg_permissions` | [github.com/cybertec-postgresql/pg_permissions](https://github.com/cybertec-postgresql/pg_permissions) | `1.6` (`REL_1_6`) | 15, 16, 17, 18, 19 | Standard |
| `pg_profile` | [github.com/zubkov-andrei/pg_profile](https://github.com/zubkov-andrei/pg_profile) | `4.16` (`4.16`) | 15, 16, 17, 18, 19 | Standard |
| `pg_qualstats` | [github.com/powa-team/pg_qualstats](https://github.com/powa-team/pg_qualstats) | `2.1.4` (`2.1.4`) | 15, 16, 17, 18, 19 | Standard |
| `pg_repack` | [github.com/reorg/pg_repack](https://github.com/reorg/pg_repack) | `1.5.3` (`ceda969343edc6884cb7e12af157b1e72eace3d5`) | 15, 16, 17, 18, 19 | Standard |
| `pg_show_plans` | [github.com/cybertec-postgresql/pg_show_plans](https://github.com/cybertec-postgresql/pg_show_plans) | `2.1.8` (`v2.1.8`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pg_squeeze` | [github.com/Cybertec-PostgreSQL/pg_squeeze](https://github.com/Cybertec-PostgreSQL/pg_squeeze) | `1.9.6` (`REL1_9_6`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pg_stat_monitor` | [github.com/percona/pg_stat_monitor](https://github.com/percona/pg_stat_monitor) | `2.4.1` (`2.4.1`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pg_statviz` | [github.com/vyruss/pg_statviz](https://github.com/vyruss/pg_statviz) | `1.3` (`v1.3`) | 15, 16, 17, 18, 19 | Standard |
| `pg_store_plans` | [github.com/ossc-db/pg_store_plans](https://github.com/ossc-db/pg_store_plans) | `1.10` (`1.10`) | 15, 16, 17, 18 | Standard |
| `pg_textsearch` | [github.com/timescale/pg_textsearch](https://github.com/timescale/pg_textsearch) | `1.6.1` (`v1.6.1`) | 17, 18, 19 | Standard |
| `pg_tle` | [github.com/aws/pg_tle](https://github.com/aws/pg_tle) | `1.5.3` (`v1.5.3`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pg_track_settings` | [github.com/rjuju/pg_track_settings](https://github.com/rjuju/pg_track_settings) | `2.1.2` (`2.1.2`) | 15, 16, 17, 18, 19 | Standard |
| `pg_variables` | [github.com/postgrespro/pg_variables](https://github.com/postgrespro/pg_variables) | `1.2.1` (`v1.2.1`) | 15, 16, 17, 18 | Standard |
| `pg_wait_sampling` | [github.com/postgrespro/pg_wait_sampling](https://github.com/postgrespro/pg_wait_sampling) | `1.1.11` (`v1.1.11`) | 15, 16, 17, 18, 19 | Standard |
| `pgaudit` | [github.com/pgaudit/pgaudit](https://github.com/pgaudit/pgaudit) | `1.7.2` (`1.7.2`) | 15, 16, 17, 18, 19 | Standard |
| `pgbouncer_fdw` | [github.com/CrunchyData/pgbouncer_fdw](https://github.com/CrunchyData/pgbouncer_fdw) | `1.4.0` (`v1.4.0`) | 15, 16, 17, 18, 19 | Standard |
| `pgfaceting` | [github.com/cybertec-postgresql/pgfaceting](https://github.com/cybertec-postgresql/pgfaceting) | `0.2.0` (`v0.2.0`) | 15, 16, 17, 18, 19 | Standard |
| `pgfr_analyze` | [github.com/neptunestation-com/pg_flight_recorder](https://github.com/neptunestation-com/pg_flight_recorder) | `2.32.1` (`v2.32.1`) | 15, 16, 17, 18 | Bridge deps |
| `pgfr_record` | [github.com/neptunestation-com/pg_flight_recorder](https://github.com/neptunestation-com/pg_flight_recorder) | `2.32.1` (`v2.32.1`) | 15, 16, 17, 18 | Bridge deps |
| `pglogical` | [github.com/2ndQuadrant/pglogical](https://github.com/2ndQuadrant/pglogical) | `2.4.8` (`REL2_4_8`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pgmq` | [github.com/pgmq/pgmq](https://github.com/pgmq/pgmq) | `1.13.2` (`v1.13.2`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pgq` | [github.com/pgq/pgq](https://github.com/pgq/pgq) | `3.5.3` (`v3.5.3`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pgsentinel` | [github.com/pgsentinel/pgsentinel](https://github.com/pgsentinel/pgsentinel) | `1.5.2` (`v1.5.2`) | 15, 16, 17, 18, 19 | Standard |
| `pgtap` | [github.com/theory/pgtap](https://github.com/theory/pgtap) | `1.3.4` (`v1.3.4`) | 15, 16, 17, 18, 19 | Standard |
| `pgtt` | [github.com/darold/pgtt](https://github.com/darold/pgtt) | `4.6` (`v4.6`) | 15, 16, 17, 18, 19 | Standard |
| `pguint` | [github.com/petere/pguint](https://github.com/petere/pguint) | `1.20260630` (`1.20260630`) | 15, 16, 17, 18, 19 | Standard |
| `plan_filter` | [github.com/pgexperts/pg_plan_filter](https://github.com/pgexperts/pg_plan_filter) | `1.0.0` (`v1.0.0`) | 15, 16, 17, 18 | Standard |
| `pldebugger` | [github.com/EnterpriseDB/pldebugger](https://github.com/EnterpriseDB/pldebugger) | `1.11` (`v1.11`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `pllua` | [github.com/pllua/pllua](https://github.com/pllua/pllua) | `2.0.12` (`REL_2_0_12`) | 16 | Standard |
| `plpgsql_check` | [github.com/okbob/plpgsql_check](https://github.com/okbob/plpgsql_check) | `2.12.1` (`v2.12.1`) | 15, 16, 17, 18, 19 | Standard |
| `powa` | [github.com/powa-team/powa-archivist](https://github.com/powa-team/powa-archivist) | `5.3.0` (`REL_5_3_0`) | 15, 16, 17, 18, 19 | Standard |
| `q3c` | [github.com/segasai/q3c](https://github.com/segasai/q3c) | `2.0.6` (`v2.0.6`) | 15, 16, 17, 18, 19 | Standard |
| `roaringbitmap` | [github.com/ChenHuajun/pg_roaringbitmap](https://github.com/ChenHuajun/pg_roaringbitmap) | `1.3.0` (`v1.3.0`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `rum` | [github.com/postgrespro/rum](https://github.com/postgrespro/rum) | `1.3.15` (`1.3.15`) | 15, 16, 17, 18, 19 | Standard |
| `safeupdate` | [github.com/eradman/pg-safeupdate](https://github.com/eradman/pg-safeupdate) | `1.7` (`1.7`) | 15, 16, 17, 18, 19 | Standard |
| `set_user` | [github.com/pgaudit/set_user](https://github.com/pgaudit/set_user) | `4.3.0` (`REL4_3_0`) | 15, 16, 17, 18, 19 | NOTICE+SPDX |
| `system_stats` | [github.com/EnterpriseDB/system_stats](https://github.com/EnterpriseDB/system_stats) | `4.1` (`v4.1`) | 15, 16, 17, 18, 19 | Standard |
| `tdigest` | [github.com/tvondra/tdigest](https://github.com/tvondra/tdigest) | `1.4.7` (`v1.4.7`) | 15, 16, 17, 18, 19 | Standard |
| `timescaledb` | [github.com/timescale/timescaledb](https://github.com/timescale/timescaledb) | `2.32.2` (`2.32.2`) | 16, 17, 18 | Standard |
| `timeseries` | [github.com/ChuckHend/pg_timeseries](https://github.com/ChuckHend/pg_timeseries) | `0.2.1` (`v0.2.1`) | 15, 16, 17, 18 | HOLD-OWN-01 Policy A; Bridge deps |
| `vector` | [github.com/pgvector/pgvector](https://github.com/pgvector/pgvector) | `1.0.0` (`v1.0.0`) | 15, 16, 17, 18, 19 | Standard |
| `wal2json` | [github.com/eulerto/wal2json](https://github.com/eulerto/wal2json) | `2.7` (`wal2json_2_7`) | 15, 16, 17, 18, 19 | Standard |

## Verification & Attribution
- Verify package SHA-256 digests against `SHA256SUMS` (`PR #1114`) and GitHub Artifact Attestations (`gh attestation verify`).
- Unofficial Windows x64 builds compiled from official upstream sources; all upstream licenses and NOTICE/SPDX files are preserved verbatim.
- Public catalog: `{{CATALOG_URL}}`
