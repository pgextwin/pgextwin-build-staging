\set ON_ERROR_STOP on
SET statement_timeout = 30000;

CREATE EXTENSION credcheck;

DO $cc$
DECLARE
    ext_ver text;
    hist_cnt integer;
    fail_cnt integer;
    banned_cnt integer;
    boot_cnt integer;
    rejected boolean;
BEGIN
    SELECT extversion INTO ext_ver FROM pg_extension WHERE extname = 'credcheck';
    IF ext_ver IS DISTINCT FROM '6.0.0' THEN
        RAISE EXCEPTION 'Wrong credcheck extension version: %', ext_ver;
    END IF;

    IF current_setting('credcheck.lastlog') IS DISTINCT FROM 'on' THEN
        RAISE EXCEPTION 'Unexpected credcheck.lastlog GUC: %', current_setting('credcheck.lastlog');
    END IF;

    -- 1. Password policy check via pg_check_password() and CREATE USER
    PERFORM set_config('credcheck.password_min_length', '8', true);
    PERFORM set_config('credcheck.password_min_upper', '1', true);
    PERFORM set_config('credcheck.password_min_digit', '1', true);
    PERFORM set_config('credcheck.password_min_special', '1', true);

    IF NOT pg_check_password('cc_smoke_user', 'Valid#Pass1') THEN
        RAISE EXCEPTION 'pg_check_password rejected a valid password';
    END IF;

    rejected := false;
    BEGIN
        PERFORM pg_check_password('cc_smoke_user', 'weak');
    EXCEPTION WHEN OTHERS THEN
        rejected := true;
    END;
    IF NOT rejected THEN
        RAISE EXCEPTION 'pg_check_password accepted a weak password';
    END IF;

    -- 2. Password history & reuse enforcement (Win32 file-mapped store)
    PERFORM pg_password_history_reset();
    PERFORM set_config('credcheck.password_reuse_history', '2', true);

    CREATE USER cc_smoke_user WITH PASSWORD 'First#Pass1';
    ALTER USER cc_smoke_user WITH PASSWORD 'Second#Pass2';

    SELECT count(*) INTO hist_cnt FROM pg_password_history WHERE rolename = 'cc_smoke_user';
    IF hist_cnt <> 2 THEN
        RAISE EXCEPTION 'Expected 2 password history rows for cc_smoke_user, got %', hist_cnt;
    END IF;

    rejected := false;
    BEGIN
        ALTER USER cc_smoke_user WITH PASSWORD 'First#Pass1';
    EXCEPTION WHEN OTHERS THEN
        rejected := true;
    END;
    IF NOT rejected THEN
        RAISE EXCEPTION 'Password reuse policy failed to reject reused password';
    END IF;

    -- 3. Auth failure tracking and ban state
    PERFORM pg_banned_role_reset();
    PERFORM set_config('credcheck.max_auth_failure', '2', true);

    IF credcheck_is_banned('cc_smoke_user') THEN
        RAISE EXCEPTION 'cc_smoke_user should not be banned initially';
    END IF;

    fail_cnt := credcheck_record_auth_failure('cc_smoke_user');
    IF fail_cnt <> 1 OR credcheck_is_banned('cc_smoke_user') THEN
        RAISE EXCEPTION 'Unexpected state after 1st auth failure: count=%', fail_cnt;
    END IF;

    fail_cnt := credcheck_record_auth_failure('cc_smoke_user');
    IF fail_cnt <> 2 OR NOT credcheck_is_banned('cc_smoke_user') THEN
        RAISE EXCEPTION 'Expected cc_smoke_user to be banned after 2nd auth failure: count=%', fail_cnt;
    END IF;

    SELECT count(*) INTO banned_cnt FROM pg_banned_role WHERE roleid = 'cc_smoke_user'::regrole;
    IF banned_cnt <> 1 THEN
        RAISE EXCEPTION 'Expected 1 row in pg_banned_role for cc_smoke_user, got %', banned_cnt;
    END IF;

    PERFORM pg_banned_role_reset('cc_smoke_user');
    IF credcheck_is_banned('cc_smoke_user') THEN
        RAISE EXCEPTION 'pg_banned_role_reset did not clear ban for cc_smoke_user';
    END IF;

    -- 4. lastlog boot marker backed by Win32 file-mapped store
    SELECT count(*) INTO boot_cnt FROM pg_lastlog WHERE type = 'boot';
    IF boot_cnt < 1 THEN
        RAISE EXCEPTION 'Expected at least 1 boot row in pg_lastlog, got %', boot_cnt;
    END IF;
END $cc$;
