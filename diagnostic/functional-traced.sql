-- Exact stock Windows CPU-only check for a disposable loopback database.
\set ON_ERROR_STOP on
\echo KCACHE_SQL_STAGE IDENTITY
SELECT set_config('pgextwin.expected_pg', :'pg_major', false);
DO $identity$
BEGIN
    IF current_setting('server_version_num')::int <>
          (CASE current_setting('pgextwin.expected_pg') WHEN '15' THEN 150020 WHEN '19' THEN 190000 ELSE -1 END)
       OR inet_server_addr() IS DISTINCT FROM '127.0.0.1'::inet
       OR current_setting('shared_preload_libraries') <> 'pg_stat_statements,pg_stat_kcache'
       OR current_setting('compute_query_id') <> 'on' THEN
        RAISE EXCEPTION 'Wrong loopback PostgreSQL or stock preload configuration';
    END IF;
END
$identity$;
\echo KCACHE_SQL_STAGE CREATE_PGSS
CREATE EXTENSION pg_stat_statements;
\echo KCACHE_SQL_STAGE CREATE_KCACHE
CREATE EXTENSION pg_stat_kcache;
\echo KCACHE_SQL_STAGE VERSIONS
DO $extension$
BEGIN
    IF (SELECT extversion FROM pg_extension WHERE extname='pg_stat_kcache') IS DISTINCT FROM '2.3.2'
       OR NOT EXISTS (SELECT FROM pg_extension WHERE extname='pg_stat_statements') THEN
        RAISE EXCEPTION 'Original extension/dependency is not loaded';
    END IF;
END
$extension$;
\echo KCACHE_SQL_STAGE RESET
SET max_parallel_workers_per_gather = 0;
SELECT pg_stat_statements_reset();
SELECT pg_stat_kcache_reset();
\echo KCACHE_SQL_STAGE CPU_PROBE
SELECT sum(sqrt(i::double precision)) AS pgextwin_native_cpu_kcache_probe
FROM generate_series(1,3000000) AS i;
\echo KCACHE_SQL_STAGE METRICS
DO $check$
DECLARE observed record;
BEGIN
    SELECT count(*) AS rows_observed, bool_or(k.exec_user_time + k.exec_system_time > 0) AS cpu_positive,
           bool_and(k.exec_user_time IS NOT NULL AND k.exec_system_time IS NOT NULL
                    AND k.exec_user_time >= 0 AND k.exec_system_time >= 0) AS cpu_counters_present,
           bool_and(k.plan_reads IS NULL AND k.plan_writes IS NULL
                    AND k.exec_reads IS NULL AND k.exec_writes IS NULL) AS io_not_measured
      INTO observed
      FROM pg_stat_kcache() AS k JOIN pg_stat_statements AS s USING (queryid,dbid,userid)
      WHERE s.query LIKE '%AS pgextwin_native_cpu_kcache_probe%';
    IF observed.rows_observed < 1 OR observed.cpu_positive IS DISTINCT FROM true
       OR observed.cpu_counters_present IS DISTINCT FROM true OR observed.io_not_measured IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'Expected CPU-only behavior was not observed: %', observed;
    END IF;
    RAISE NOTICE 'PGEXTWIN_KCACHE_NATIVE_CPU_ONLY_PASS cpu_positive=true io_not_measured=true pg=%',
        current_setting('pgextwin.expected_pg');
END
$check$;
