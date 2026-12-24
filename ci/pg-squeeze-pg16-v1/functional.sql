CREATE EXTENSION pg_squeeze;
DO $$
BEGIN
    IF (SELECT extversion FROM pg_extension WHERE extname = 'pg_squeeze')
        IS DISTINCT FROM '1.9' THEN
        RAISE EXCEPTION 'Expected pg_squeeze SQL version 1.9';
    END IF;
END
$$;

CREATE TABLE a(i int PRIMARY KEY, j int);
INSERT INTO a(i, j) SELECT x, x FROM generate_series(1, 10) AS g(x);
SELECT squeeze.squeeze_table('public', 'a', NULL);

CREATE INDEX a_i_idx_desc ON a(i DESC);
SELECT squeeze.squeeze_table('public', 'a', 'a_i_idx_desc');
DO $$
BEGIN
    IF (SELECT count(*) = 10 AND bool_and(i BETWEEN 1 AND 10 AND j IS NOT DISTINCT FROM i) FROM a)
        IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'Squeezing table a changed its data';
    END IF;
END
$$;

CREATE TABLE b(i int PRIMARY KEY, t text);
-- Store the data out of line even though the repeated strings compress well.
ALTER TABLE b ALTER COLUMN t SET STORAGE EXTERNAL;
INSERT INTO b(i, t) SELECT x, repeat(x::text, 4096) FROM generate_series(1, 10) AS g(x);
CREATE TABLE b_copy (LIKE b INCLUDING ALL);
INSERT INTO b_copy(i, t) SELECT i, t FROM b;
SELECT squeeze.squeeze_table('public', 'b', NULL);
DO $$
BEGIN
    IF EXISTS (
        SELECT FROM b FULL JOIN b_copy USING (i)
        WHERE b.i IS NULL OR b_copy.i IS NULL OR b.t IS DISTINCT FROM b_copy.t
    ) THEN
        RAISE EXCEPTION 'Squeezing table b changed its TOAST data';
    END IF;
END
$$;
