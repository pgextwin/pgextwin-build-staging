-- pgextwlist has no CREATE EXTENSION of its own: it is a preload plugin.
-- The cluster is started with session_preload_libraries=pgextwlist and
-- extwlist.extensions=dblink (see build-candidate.ps1). dblink is not a
-- trusted extension, so a non-superuser can only install it through
-- pgextwlist's superuser-override path.
SELECT 'guc_extensions=' || current_setting('extwlist.extensions');
ALTER USER postgres PASSWORD 'smoke-pw';
CREATE ROLE pgextwlist_smoke_user;
SET ROLE pgextwlist_smoke_user;
SELECT 'smoke_user_is_super=' || rolsuper FROM pg_roles WHERE rolname = current_user;
-- whitelisted untrusted extension installs as if superuser
CREATE EXTENSION dblink;
SELECT 'whitelisted_dblink_installed=' || EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'dblink');
SELECT 'dblink_works=' || (dblink_connect('host=127.0.0.1 port=55434 dbname=postgres user=postgres password=smoke-pw') = 'OK');
SELECT 'dblink_query=' || t FROM dblink('SELECT 42', false) AS t(t int);
SELECT 'dblink_disconnect=' || (dblink_disconnect() = 'OK');
-- non-whitelisted untrusted extension falls through to PostgreSQL's
-- own checks and is refused for a non-superuser (v1.20 behaviour)
DO $$
BEGIN
    BEGIN
        CREATE EXTENSION postgres_fdw;
        RAISE NOTICE 'nonwhitelisted_postgres_fdw_blocked=false';
    EXCEPTION WHEN OTHERS THEN
        RAISE NOTICE 'nonwhitelisted_postgres_fdw_blocked=%',
            (SQLERRM LIKE '%permission denied to create extension%');
    END;
END $$;
SELECT 'nonwhitelisted_not_installed=' || NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'postgres_fdw');
-- drop of whitelisted extension also goes through the whitelist path
DROP EXTENSION dblink;
SELECT 'whitelisted_dblink_dropped=' || NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'dblink');
RESET ROLE;
