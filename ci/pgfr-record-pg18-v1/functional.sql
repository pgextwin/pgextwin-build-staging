\set ON_ERROR_STOP on

CREATE EXTENSION pg_cron;
CREATE EXTENSION pg_stat_statements;
CREATE EXTENSION pgfr_record;

DO $$
DECLARE
    v_extversion text;
    v_job_count integer;
    v_snap_before bigint;
    v_snap_after bigint;
    v_health_rows integer;
    v_jobs_after_disable integer;
BEGIN
    SELECT extversion INTO v_extversion
    FROM pg_extension
    WHERE extname = 'pgfr_record';

    IF v_extversion IS DISTINCT FROM '2.32.1' THEN
        RAISE EXCEPTION 'Expected pgfr_record extversion 2.32.1, got %', v_extversion;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'pgfr_record') THEN
        RAISE EXCEPTION 'Expected schema pgfr_record to exist';
    END IF;

    SELECT count(*) INTO v_job_count
    FROM cron.job
    WHERE jobname LIKE 'pgfr_%';

    IF v_job_count < 4 THEN
        RAISE EXCEPTION 'Expected at least 4 pgfr_* cron jobs after install, got %', v_job_count;
    END IF;

    SELECT count(*) INTO v_snap_before FROM pgfr_record.snapshots;
    IF v_snap_before < 1 THEN
        RAISE EXCEPTION 'Expected at least 1 initial snapshot row, got %', v_snap_before;
    END IF;

    PERFORM pgfr_record.snapshot();

    SELECT count(*) INTO v_snap_after FROM pgfr_record.snapshots;
    IF v_snap_after <= v_snap_before THEN
        RAISE EXCEPTION 'Expected pgfr_record.snapshot() to add a row (before=%, after=%)', v_snap_before, v_snap_after;
    END IF;

    SELECT count(*) INTO v_health_rows FROM pgfr_record.health_check();
    IF v_health_rows < 1 THEN
        RAISE EXCEPTION 'Expected pgfr_record.health_check() to return rows, got %', v_health_rows;
    END IF;

    PERFORM pgfr_record.disable();
    SELECT count(*) INTO v_jobs_after_disable
    FROM cron.job
    WHERE jobname LIKE 'pgfr_%';

    IF v_jobs_after_disable <> 0 THEN
        RAISE EXCEPTION 'Expected 0 pgfr_* cron jobs after disable(), got %', v_jobs_after_disable;
    END IF;

    PERFORM pgfr_record.enable();
    SELECT count(*) INTO v_job_count
    FROM cron.job
    WHERE jobname LIKE 'pgfr_%';

    IF v_job_count < 4 THEN
        RAISE EXCEPTION 'Expected at least 4 pgfr_* cron jobs after re-enable(), got %', v_job_count;
    END IF;

    PERFORM pgfr_record.disable();
END;
$$;

DROP EXTENSION pgfr_record;
DROP EXTENSION pg_stat_statements;
DROP EXTENSION pg_cron;
