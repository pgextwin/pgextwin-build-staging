\set ON_ERROR_STOP on
LOAD 'pg_clickhouse';
CREATE EXTENSION pg_clickhouse;
DO $$ BEGIN
 IF (SELECT extversion FROM pg_extension WHERE extname='pg_clickhouse') IS DISTINCT FROM '0.11'
 OR pgch_version() IS DISTINCT FROM '0.11.1' THEN RAISE EXCEPTION 'version assertion'; END IF;
END $$;
SELECT 'CLICK_ASSERT:load-version';
DO $$ BEGIN
 IF (SELECT count(*) FROM pg_proc WHERE proname IN ('clickhouse_query','clickhouse_perform') AND pronargs=2) <> 2
 OR EXISTS(SELECT 1 FROM pg_proc p CROSS JOIN LATERAL aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a
 WHERE p.proname IN ('clickhouse_query','clickhouse_perform') AND p.pronargs=2 AND a.grantee=0 AND a.privilege_type='EXECUTE')
 THEN RAISE EXCEPTION 'PUBLIC execute policy differs'; END IF;
END $$;
SELECT 'CLICK_ASSERT:remote-execute-public-revoked';
BEGIN;
CREATE SERVER click_fixture FOREIGN DATA WRAPPER clickhouse_fdw OPTIONS(driver 'http',host '127.0.0.1',dbname 'fixture_db',secure 'on',port '8443');
CREATE USER MAPPING FOR CURRENT_USER SERVER click_fixture OPTIONS("user" 'fixture');
CREATE FOREIGN TABLE click_fixture_table(id bigint,val text) SERVER click_fixture OPTIONS(table_name 'fixture_table',database 'fixture_db');
DO $$ BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_foreign_server WHERE srvname='click_fixture' AND srvoptions @> ARRAY['driver=http','secure=on','port=8443'])
 OR NOT EXISTS(SELECT 1 FROM pg_user_mappings WHERE srvname='click_fixture' AND umoptions @> ARRAY['user=fixture'])
 OR NOT EXISTS(SELECT 1 FROM pg_foreign_table WHERE ftrelid='click_fixture_table'::regclass AND ftoptions @> ARRAY['table_name=fixture_table','database=fixture_db'])
 THEN RAISE EXCEPTION 'catalog assertion'; END IF;
END $$;
SELECT 'CLICK_ASSERT:http-server-table-mapping';
DO $$ BEGIN
 BEGIN
  ALTER SERVER click_fixture OPTIONS(ADD table_name 'wrong_context');
  RAISE EXCEPTION 'wrong-context option accepted';
 EXCEPTION WHEN SQLSTATE 'HV00D' THEN NULL;
 END;
END $$;
SELECT 'CLICK_ASSERT:invalid-option';
DO $$ BEGIN
 BEGIN
  ALTER SERVER click_fixture OPTIONS(SET secure 'invalid');
  RAISE EXCEPTION 'invalid secure accepted';
 EXCEPTION WHEN SQLSTATE 'HV00A' THEN NULL;
 END;
END $$;
SELECT 'CLICK_ASSERT:invalid-secure';
DO $$ BEGIN
 BEGIN
  ALTER SERVER click_fixture OPTIONS(ADD encoding_check 'invalid');
  RAISE EXCEPTION 'invalid encoding_check accepted';
 EXCEPTION WHEN SQLSTATE 'HV00A' THEN NULL;
 END;
END $$;
SELECT 'CLICK_ASSERT:invalid-encoding';
DO $$ BEGIN
 BEGIN
  PERFORM toUInt8(1);
  RAISE EXCEPTION 'local pushdown-only stub accepted';
 EXCEPTION WHEN SQLSTATE 'HV000' THEN NULL;
 END;
END $$;
SELECT 'CLICK_ASSERT:local-pushdown-error';
ROLLBACK;
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM pg_foreign_server WHERE srvname='click_fixture') OR to_regclass('click_fixture_table') IS NOT NULL THEN RAISE EXCEPTION 'DDL rollback incomplete'; END IF;
END $$;
SELECT 'CLICK_ASSERT:ddl-rollback';
