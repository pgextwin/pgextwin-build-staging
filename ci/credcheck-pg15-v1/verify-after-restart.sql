\set ON_ERROR_STOP on
SET statement_timeout = 30000;

DO $cc_restart$
DECLARE
    hist_cnt integer;
    shutdown_cnt integer;
    boot_cnt integer;
BEGIN
    SELECT count(*) INTO hist_cnt FROM pg_password_history WHERE rolename = 'cc_smoke_user';
    IF hist_cnt <> 2 THEN
        RAISE EXCEPTION 'Expected 2 persisted password history rows after restart, got %', hist_cnt;
    END IF;

    SELECT count(*) INTO shutdown_cnt FROM pg_lastlog WHERE type = 'shutdown';
    IF shutdown_cnt < 1 THEN
        RAISE EXCEPTION 'Expected at least 1 shutdown marker from lastlog bgworker, got %', shutdown_cnt;
    END IF;

    SELECT count(*) INTO boot_cnt FROM pg_lastlog WHERE type = 'boot';
    IF boot_cnt < 2 THEN
        RAISE EXCEPTION 'Expected at least 2 boot markers after restart, got %', boot_cnt;
    END IF;

    DROP USER cc_smoke_user;
    PERFORM pg_password_history_reset();
END $cc_restart$;

DROP EXTENSION credcheck;
