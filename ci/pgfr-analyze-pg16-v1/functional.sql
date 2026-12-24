\set ON_ERROR_STOP on

CREATE EXTENSION pg_cron;
CREATE EXTENSION pg_stat_statements;
CREATE EXTENSION pgfr_record;
CREATE EXTENSION pgfr_analyze;

DO $$
DECLARE
    v_record_ver text;
    v_analyze_ver text;
    v_preflight_rows integer;
    v_summary_rows integer;
    v_perf_rows integer;
    v_anomaly_rows integer;
BEGIN
    SELECT extversion INTO v_record_ver
    FROM pg_extension
    WHERE extname = 'pgfr_record';

    IF v_record_ver IS DISTINCT FROM '2.32.1' THEN
        RAISE EXCEPTION 'Expected pgfr_record extversion 2.32.1, got %', v_record_ver;
    END IF;

    SELECT extversion INTO v_analyze_ver
    FROM pg_extension
    WHERE extname = 'pgfr_analyze';

    IF v_analyze_ver IS DISTINCT FROM '2.32.1' THEN
        RAISE EXCEPTION 'Expected pgfr_analyze extversion 2.32.1, got %', v_analyze_ver;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'pgfr_analyze') THEN
        RAISE EXCEPTION 'Expected schema pgfr_analyze to exist';
    END IF;

    PERFORM pgfr_record.snapshot();

    SELECT count(*) INTO v_preflight_rows FROM pgfr_analyze.preflight_check();
    IF v_preflight_rows < 1 THEN
        RAISE EXCEPTION 'Expected pgfr_analyze.preflight_check() to return rows, got %', v_preflight_rows;
    END IF;

    SELECT count(*) INTO v_summary_rows
    FROM pgfr_analyze.summary_report(now() - interval '1 hour', now());
    IF v_summary_rows < 1 THEN
        RAISE EXCEPTION 'Expected pgfr_analyze.summary_report() to return rows, got %', v_summary_rows;
    END IF;

    SELECT count(*) INTO v_perf_rows
    FROM pgfr_analyze.performance_report(interval '1 hour');
    IF v_perf_rows < 1 THEN
        RAISE EXCEPTION 'Expected pgfr_analyze.performance_report() to return rows, got %', v_perf_rows;
    END IF;

    SELECT count(*) INTO v_anomaly_rows
    FROM pgfr_analyze.anomaly_report(now() - interval '1 hour', now());

    PERFORM pgfr_record.disable();
END;
$$;

DROP EXTENSION pgfr_analyze;
DROP EXTENSION pgfr_record;
DROP EXTENSION pg_stat_statements;
DROP EXTENSION pg_cron;
