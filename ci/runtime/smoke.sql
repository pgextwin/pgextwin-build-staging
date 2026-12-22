-- psql -X -v ON_ERROR_STOP=1 -v jvm_path=<absolute> -v module_path=<impl;api>
-- Only a freshly initialized disposable cluster under the standard Windows account.
\set ON_ERROR_STOP on
SET search_path = pg_catalog;
SET statement_timeout = '60s';
SET pljava.libjvm_location TO :'jvm_path';
SET pljava.module_path TO :'module_path';
SET pljava.vmoptions TO '-Djava.security.manager=allow';
CREATE EXTENSION pljava VERSION '1.6.10';
CREATE SCHEMA pj_diag;
CREATE FUNCTION pj_diag.jvm_property(varchar) RETURNS varchar
 AS 'java.lang.System.getProperty' LANGUAGE java RETURNS NULL ON NULL INPUT;
REVOKE ALL ON FUNCTION pj_diag.jvm_property(varchar) FROM PUBLIC;
CREATE ROLE pj_diag_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS;
GRANT USAGE ON SCHEMA pj_diag TO pj_diag_reader;
GRANT EXECUTE ON FUNCTION pj_diag.jvm_property(varchar) TO pj_diag_reader;
-- This PL/Java GUC is GUC_SUPERUSER_ONLY. Verify it *after* LOAD, in the
-- existing privileged setup phase, never by giving the SQL caller extra rights.
SELECT pg_backend_pid() AS pj_setup_pid,
       (current_user = 'pj_qa_admin' AND current_user = session_user
        AND current_setting('pljava.vmoptions')='-Djava.security.manager=allow') IS TRUE AS pj_setup_vmoptions_ok \gset
SET ROLE pj_diag_reader;
SELECT (current_setting('server_version_num') = '190000'
   AND (SELECT extversion = '1.6.10' FROM pg_catalog.pg_extension WHERE extname='pljava')
   AND (SELECT lanpltrusted FROM pg_catalog.pg_language WHERE lanname='java')
   AND NOT (SELECT lanpltrusted FROM pg_catalog.pg_language WHERE lanname='javau')
   AND current_user = 'pj_diag_reader'
   AND NOT (SELECT rolsuper FROM pg_catalog.pg_roles WHERE rolname=current_user)
   AND pj_diag.jvm_property('java.specification.version') = '21'
   AND pj_diag.jvm_property(NULL::varchar) IS NULL
   AND :'pj_setup_vmoptions_ok'::boolean
   AND pg_backend_pid() = :'pj_setup_pid'::integer
   AND NOT pg_has_role(current_user, 'pg_read_all_settings', 'MEMBER')
  ) IS TRUE AS runtime_ok \gset
\if :runtime_ok
SELECT pg_backend_pid() AS backend_pid,
       current_user AS routine_caller,
       pj_diag.jvm_property('java.specification.version') AS java_spec,
       (SELECT extversion FROM pg_catalog.pg_extension WHERE extname='pljava') AS extver;
\else
-- Raising a real SQL error makes ON_ERROR_STOP fail instead of accepting a false row.
SELECT 1/(current_setting('server_version_num')::int-current_setting('server_version_num')::int);
\endif
-- Controller must keep THIS psql connection alive after inclusion with \i,
-- capture the process/module identity outside SQL, then send RESET ROLE and \q.
