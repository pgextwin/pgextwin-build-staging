-- Candidate check: Windows I/O counters for pg_stat_kcache (PG18).
-- Expects shared_preload_libraries='pg_stat_statements,pg_stat_kcache'
-- and pg_stat_kcache.track_planning=on.
\set ON_ERROR_STOP on
CREATE EXTENSION pg_stat_statements;
CREATE EXTENSION pg_stat_kcache;
CREATE TABLE kcache_io_probe AS
  SELECT i, repeat('x', 200) AS payload FROM generate_series(1, 200000) AS i;
CHECKPOINT;
SELECT pg_stat_statements_reset();
SELECT pg_stat_kcache_reset();
-- write probe: WAL is flushed by this backend on commit
INSERT INTO kcache_io_probe
  SELECT 1000000 + i, repeat('y', 200) FROM generate_series(1, 50000) AS i; /*kcache_write_probe*/
-- read probe: full scan (OS-cache reads still go through ReadFile on Windows)
SELECT count(*) AS rows_seen, sum(length(payload)) AS payload_bytes
  FROM kcache_io_probe; /*kcache_read_probe*/
SELECT CASE WHEN s.query LIKE '%kcache_write_probe%' THEN 'write'
            WHEN s.query LIKE '%kcache_read_probe%'  THEN 'read' END AS probe,
       k.plan_reads, k.plan_writes, k.exec_reads, k.exec_writes,
       k.exec_user_time, k.exec_system_time,
       k.exec_minflts, k.exec_majflts, k.exec_nvcsws
  FROM pg_stat_kcache() AS k
  JOIN pg_stat_statements AS s USING (queryid, dbid, userid)
 WHERE s.query LIKE '%kcache_write_probe%' OR s.query LIKE '%kcache_read_probe%'
 ORDER BY probe;
DO $check$
DECLARE w record; r record;
BEGIN
    SELECT k.* INTO w FROM pg_stat_kcache() AS k
      JOIN pg_stat_statements AS s USING (queryid, dbid, userid)
     WHERE s.query LIKE '%kcache_write_probe%';
    SELECT k.* INTO r FROM pg_stat_kcache() AS k
      JOIN pg_stat_statements AS s USING (queryid, dbid, userid)
     WHERE s.query LIKE '%kcache_read_probe%';
    IF w IS NULL OR r IS NULL THEN
        RAISE EXCEPTION 'probe rows missing: write=% read=%', w, r;
    END IF;
    IF w.exec_reads IS NULL OR w.exec_writes IS NULL
       OR r.exec_reads IS NULL OR r.exec_writes IS NULL
       OR w.plan_reads IS NULL OR w.plan_writes IS NULL
       OR r.plan_reads IS NULL OR r.plan_writes IS NULL THEN
        RAISE EXCEPTION 'I/O counters still NULL: write=% read=%', w, r;
    END IF;
    IF w.exec_writes <= 0 THEN
        RAISE EXCEPTION 'write probe exec_writes not positive: %', w.exec_writes;
    END IF;
    IF r.exec_reads <= 0 THEN
        RAISE EXCEPTION 'read probe exec_reads not positive: %', r.exec_reads;
    END IF;
    IF w.exec_minflts IS NOT NULL OR r.exec_minflts IS NOT NULL THEN
        RAISE EXCEPTION 'getrusage-only counters unexpectedly non-NULL on Windows';
    END IF;
    RAISE NOTICE 'KCACHE_WIN32_IO_PASS write_exec_writes=% read_exec_reads=% write_plan_reads=% read_plan_reads=%',
        w.exec_writes, r.exec_reads, w.plan_reads, r.plan_reads;
END
$check$;
