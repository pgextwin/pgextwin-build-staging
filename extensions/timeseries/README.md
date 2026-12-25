# timeseries for PostgreSQL on Windows

Windows x64 package for PostgreSQL 15, 16, 17, 18. Upstream version: 0.2.1.

[Upstream project](https://github.com/ChuckHend/pg_timeseries). This is a pgextwin build of the upstream project. Select the ZIP for the PostgreSQL major you use. See the included package metadata for this build and retain the license and third-party notices distributed with it.

## Runtime Dependencies & Unsupported Optional Features (Policy A)

- **Required runtime dependencies**: `pg_cron` (with `shared_preload_libraries = 'pg_cron'`) and `pg_partman`.
- **Unsupported optional feature — `make_view_incremental()` on partitioned tables**: Upstream `pg_timeseries` expects the `ChuckHend/pg_ivm` fork for partitioned-table IMMV support, whereas pgextwin packages upstream `sraoss/pg_ivm` (which rejects partitioned tables on incrementally maintainable materialized views). Accordingly, `make_view_incremental()` on partitioned time-series tables is not supported in this Windows package.
- **Unsupported optional feature — compression (`set_ts_compression_policy()` / `apply_compression_policy()`)**: Requires `citus` and `citus_columnar`, which are not packaged in pgextwin. Compression features are not supported in this Windows package.
