\set ON_ERROR_STOP on
LOAD 'mysql_fdw';
CREATE EXTENSION mysql_fdw;
DO $$ BEGIN
 IF (SELECT extversion FROM pg_extension WHERE extname='mysql_fdw') IS DISTINCT FROM '1.2'
 OR mysql_fdw_version() IS DISTINCT FROM 21000 THEN RAISE EXCEPTION 'version assertion'; END IF;
END $$;
SELECT 'MYSQL_ASSERT:load-version';
BEGIN;
CREATE SERVER mysql_fixture FOREIGN DATA WRAPPER mysql_fdw OPTIONS(host '127.0.0.1',port '3306',fetch_size '2');
CREATE USER MAPPING FOR CURRENT_USER SERVER mysql_fixture OPTIONS(username 'fixture');
CREATE FOREIGN TABLE mysql_fixture_table(id integer, val text) SERVER mysql_fixture OPTIONS(dbname 'fixture_db',table_name 'fixture_table',fetch_size '3');
DO $$ BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_foreign_server WHERE srvname='mysql_fixture' AND srvoptions @> ARRAY['host=127.0.0.1','fetch_size=2'])
 OR NOT EXISTS(SELECT 1 FROM pg_user_mappings WHERE srvname='mysql_fixture' AND umoptions @> ARRAY['username=fixture'])
 OR NOT EXISTS(SELECT 1 FROM pg_foreign_table WHERE ftrelid='mysql_fixture_table'::regclass AND ftoptions @> ARRAY['dbname=fixture_db','table_name=fixture_table','fetch_size=3'])
 THEN RAISE EXCEPTION 'catalog assertion'; END IF;
END $$;
SELECT 'MYSQL_ASSERT:server-table-mapping';
DO $$ BEGIN
 BEGIN
  ALTER SERVER mysql_fixture OPTIONS(ADD table_name 'wrong_context');
  RAISE EXCEPTION 'wrong-context option accepted';
 EXCEPTION WHEN SQLSTATE 'HV00D' THEN NULL;
 END;
END $$;
SELECT 'MYSQL_ASSERT:invalid-option';
DO $$ BEGIN
 BEGIN
  ALTER SERVER mysql_fixture OPTIONS(SET fetch_size '0');
  RAISE EXCEPTION 'zero fetch_size accepted';
 EXCEPTION WHEN syntax_error THEN NULL;
 END;
END $$;
SELECT 'MYSQL_ASSERT:invalid-fetch-size';
CREATE TEMP TABLE pushdown_before AS SELECT * FROM mysql_fdw_display_pushdown_list(false);
DO $$ BEGIN
 IF NOT EXISTS(SELECT 1 FROM pushdown_before WHERE object_type='ROUTINE') OR NOT EXISTS(SELECT 1 FROM pushdown_before WHERE object_type='OPERATOR')
 THEN RAISE EXCEPTION 'pushdown list empty or incomplete'; END IF;
END $$;
SELECT 'MYSQL_ASSERT:pushdown-list';
CREATE TEMP TABLE pushdown_after AS SELECT * FROM mysql_fdw_display_pushdown_list(true);
DO $$ BEGIN
 IF EXISTS(SELECT * FROM pushdown_before EXCEPT SELECT * FROM pushdown_after)
 OR EXISTS(SELECT * FROM pushdown_after EXCEPT SELECT * FROM pushdown_before)
 THEN RAISE EXCEPTION 'pushdown reload changed object set'; END IF;
END $$;
SELECT 'MYSQL_ASSERT:pushdown-reload';
ROLLBACK;
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM pg_foreign_server WHERE srvname='mysql_fixture') OR to_regclass('mysql_fixture_table') IS NOT NULL THEN RAISE EXCEPTION 'DDL rollback incomplete'; END IF;
END $$;
SELECT 'MYSQL_ASSERT:ddl-rollback';
DROP EXTENSION mysql_fdw;
CREATE EXTENSION mysql_fdw VERSION '1.0';
ALTER EXTENSION mysql_fdw UPDATE TO '1.2';
DO $$ BEGIN
 IF (SELECT extversion FROM pg_extension WHERE extname='mysql_fdw') IS DISTINCT FROM '1.2'
 OR mysql_fdw_version() IS DISTINCT FROM 21000
 OR NOT EXISTS(SELECT 1 FROM mysql_fdw_display_pushdown_list(true))
 THEN RAISE EXCEPTION 'upgrade assertion'; END IF;
END $$;
SELECT 'MYSQL_ASSERT:upgrade-1-0-to-1-2';
