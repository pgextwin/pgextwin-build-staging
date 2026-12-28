-- pgextwlist has no CREATE EXTENSION of its own: it is a preload plugin.
-- The cluster is started with session_preload_libraries=pgextwlist and
-- extwlist.extensions=hstore (see build-candidate.ps1).
SELECT 'guc_extensions=' || current_setting('extwlist.extensions');
CREATE ROLE pgextwlist_smoke_user;
SET ROLE pgextwlist_smoke_user;
SELECT 'smoke_user_is_super=' || rolsuper FROM pg_roles WHERE rolname = current_user;
-- whitelisted extension installs as if superuser
CREATE EXTENSION hstore;
SELECT 'whitelisted_hstore_installed=' || EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'hstore');
SELECT 'hstore_works=' || (('a=>1'::hstore -> 'a') = '1');
-- non-whitelisted extension is refused by pgextwlist
DO $$
BEGIN
    BEGIN
        CREATE EXTENSION dblink;
        RAISE NOTICE 'nonwhitelisted_dblink_blocked=false';
    EXCEPTION WHEN OTHERS THEN
        RAISE NOTICE 'nonwhitelisted_dblink_blocked=%', (SQLERRM LIKE '%is not whitelisted%');
    END;
END $$;
-- drop of whitelisted extension also goes through the whitelist path
DROP EXTENSION hstore;
SELECT 'whitelisted_hstore_dropped=' || NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'hstore');
RESET ROLE;
