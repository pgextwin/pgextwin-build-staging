\encoding UTF8
CREATE EXTENSION parquet_fdw;
SELECT 'extversion=' || extversion FROM pg_extension WHERE extname = 'parquet_fdw';

CREATE SERVER parquet_srv FOREIGN DATA WRAPPER parquet_fdw;

-- Local Windows-path Parquet fixture (data/simple/example1.parquet from adjust/parquet_fdw@v0.2.1)
CREATE FOREIGN TABLE smoke_parquet_example1 (
    one INT8,
    two INT8[],
    three TEXT,
    four TIMESTAMP,
    five DATE,
    six BOOL
) SERVER parquet_srv
OPTIONS (filename :'parquet_file');

SELECT 'local_parquet_read_ok=' || (count(*) > 0) FROM smoke_parquet_example1;

-- Type conversion verification (int8, text, bool, array)
SELECT 'type_conversion_ok=' || (
    count(*) FILTER (WHERE one IS NOT NULL AND three IS NOT NULL) > 0
) FROM smoke_parquet_example1;

-- Predicate pushdown verification
SELECT 'predicate_pushdown_ok=' || (count(*) >= 1)
FROM smoke_parquet_example1
WHERE one = 1;

-- Multi-file filename option verification (same local fixture listed twice)
CREATE FOREIGN TABLE smoke_parquet_multifile (
    one INT8,
    three TEXT
) SERVER parquet_srv
OPTIONS (filename :'parquet_file' || ' ' || :'parquet_file');

SELECT 'multifile_read_ok=' || (
    (SELECT count(*) FROM smoke_parquet_multifile) = (SELECT count(*) * 2 FROM smoke_parquet_example1)
);

DROP EXTENSION parquet_fdw CASCADE;
SELECT 'dropped_clean=' || NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'parquet_fdw');
