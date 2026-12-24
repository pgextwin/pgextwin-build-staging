\set ON_ERROR_STOP on
SET statement_timeout = 30000;
CREATE EXTENSION duckdb_fdw;
DO $$
DECLARE
    ext_ver text;
    duck_ver text;
    runtime_status text;
BEGIN
    SELECT extversion INTO ext_ver FROM pg_extension WHERE extname = 'duckdb_fdw';
    IF ext_ver IS DISTINCT FROM '2.0.2' THEN
        RAISE EXCEPTION 'Wrong duckdb_fdw extension version: %', ext_ver;
    END IF;

    duck_ver := duckdb_fdw_version();
    IF duck_ver IS NULL OR duck_ver NOT LIKE 'v2.0.1%' THEN
        RAISE EXCEPTION 'Unexpected DuckDB runtime version: %', duck_ver;
    END IF;

    runtime_status := duckdb_fdw_runtime_compatibility_status();
    IF runtime_status IS DISTINCT FROM 'no_peer_loaded' THEN
        RAISE EXCEPTION 'Unexpected runtime compatibility status: %', runtime_status;
    END IF;
END $$;

CREATE SERVER duckdb_smoke_svr
    FOREIGN DATA WRAPPER duckdb_fdw
    OPTIONS (database '@@DUCKDB_FILE@@');

SELECT duckdb_execute(
    'duckdb_smoke_svr',
    'CREATE TABLE items (id INTEGER, label VARCHAR); INSERT INTO items VALUES (1, ''alpha''), (2, ''beta'');'
);

CREATE FOREIGN TABLE duckdb_smoke_items (
    id integer,
    label text
) SERVER duckdb_smoke_svr OPTIONS (table 'items');

DO $$
DECLARE
    row_count bigint;
    labels text;
BEGIN
    SELECT count(*), string_agg(label, ',' ORDER BY id)
    INTO row_count, labels
    FROM duckdb_smoke_items;

    IF row_count <> 2 OR labels IS DISTINCT FROM 'alpha,beta' THEN
        RAISE EXCEPTION 'Unexpected DuckDB foreign table result: count=%, labels=%', row_count, labels;
    END IF;
END $$;

SELECT
    duckdb_fdw_version() AS duckdb_version,
    duckdb_fdw_runtime_compatibility_status() AS runtime_status,
    (SELECT count(*) FROM duckdb_smoke_items) AS row_count;

DROP FOREIGN TABLE duckdb_smoke_items;
DROP SERVER duckdb_smoke_svr;
DROP EXTENSION duckdb_fdw;
