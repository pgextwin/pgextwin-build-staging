LOAD 'redis_fdw';
CREATE EXTENSION redis_fdw;
SET statement_timeout='30s';
CREATE FUNCTION pg_temp.redis_assert(ok boolean, label text) RETURNS text LANGUAGE plpgsql AS $$
BEGIN
  IF ok IS DISTINCT FROM TRUE THEN RAISE EXCEPTION 'Redis FDW fixture assertion: %', label; END IF;
  RETURN 'REDIS_ASSERT:' || label;
END $$;
SELECT pg_temp.redis_assert((SELECT extversion='2.1' FROM pg_extension WHERE extname='redis_fdw') AND redis_fdw_release()='3.0.0' AND redis_fdw_sql_version()='2.1' AND redis_fdw_version()=201 AND redis_fdw_hiredis_version()=10501,'load-version');
CREATE SERVER fixture_redis FOREIGN DATA WRAPPER redis_fdw OPTIONS (address '127.0.0.1', port '__REDIS_PORT__');
CREATE USER MAPPING FOR CURRENT_USER SERVER fixture_redis;
CREATE FOREIGN TABLE fixture_single(value text) SERVER fixture_redis OPTIONS (database '0', singleton_key 'single');
CREATE FOREIGN TABLE fixture_text(key text, value text) SERVER fixture_redis OPTIONS (database '0', tablekeyprefix 'fixture:');
CREATE FOREIGN TABLE fixture_binary(key text, value bytea) SERVER fixture_redis OPTIONS (database '0', tablekeyprefix 'binary:');
SELECT pg_temp.redis_assert((SELECT count(*)=1 AND min(value)='hello' FROM fixture_single),'singleton-scalar');
SELECT pg_temp.redis_assert((SELECT count(*)=2 AND array_agg(key||'='||value ORDER BY key)=ARRAY['fixture:alpha=A','fixture:beta=B'] FROM fixture_text),'prefix-scan');
SELECT pg_temp.redis_assert((SELECT count(*)=1 AND min(value)='B' FROM fixture_text WHERE key='fixture:beta'),'key-equality');
SELECT pg_temp.redis_assert((SELECT count(*)=0 FROM fixture_text WHERE key='fixture:absent'),'missing-key');
SELECT pg_temp.redis_assert((SELECT count(*)=1 AND bool_and(value=decode('00ff4100','hex')) FROM fixture_binary WHERE key='binary:one'),'binary-nul');
INSERT INTO fixture_text VALUES ('fixture:write','inserted');
SELECT pg_temp.redis_assert((SELECT count(*)=1 AND min(value)='inserted' FROM fixture_text WHERE key='fixture:write'),'insert-nx');
DO $$
DECLARE saw_duplicate boolean := false;
BEGIN
  BEGIN
    INSERT INTO fixture_text VALUES ('fixture:write','not-written');
  EXCEPTION WHEN unique_violation THEN
    saw_duplicate := true;
  END;
  IF NOT saw_duplicate THEN RAISE EXCEPTION 'Expected duplicate-key rejection'; END IF;
END $$;
SELECT pg_temp.redis_assert((SELECT count(*)=1 AND min(value)='inserted' FROM fixture_text WHERE key='fixture:write'),'duplicate-preserves');
DELETE FROM fixture_text WHERE key='fixture:write';
SELECT pg_temp.redis_assert((SELECT count(*)=0 FROM fixture_text WHERE key='fixture:write'),'delete-key');
