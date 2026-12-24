\set ON_ERROR_STOP on
CREATE EXTENSION hypopg;
DO $$ BEGIN
    IF (SELECT extversion FROM pg_extension WHERE extname='hypopg') IS DISTINCT FROM '1.4.6' THEN
        RAISE EXCEPTION 'Wrong HypoPG extension version';
    END IF;
END $$;
CREATE TABLE public.pgextwin_hypopg_probe (key_value integer NOT NULL, filler text NOT NULL);
INSERT INTO public.pgextwin_hypopg_probe
SELECT i, repeat('pgextwin', 20) FROM generate_series(1, 100000) AS i;
ANALYZE public.pgextwin_hypopg_probe;
SET enable_bitmapscan = off;
DO $$
DECLARE plan_line text; plan_text text := '';
BEGIN
    FOR plan_line IN EXECUTE
      'EXPLAIN (COSTS OFF) SELECT * FROM public.pgextwin_hypopg_probe WHERE key_value=4242'
    LOOP
        plan_text := plan_text || ' ' || plan_line;
    END LOOP;
    IF plan_text NOT LIKE '%Seq Scan%' THEN
        RAISE EXCEPTION 'Unexpected baseline plan: %', plan_text;
    END IF;
END $$;
SELECT * FROM hypopg_create_index(
  'CREATE INDEX ON public.pgextwin_hypopg_probe (key_value)'
);
DO $$
DECLARE plan_line text; plan_text text := '';
BEGIN
    IF (SELECT count(*) FROM hypopg_list_indexes
        WHERE table_name='pgextwin_hypopg_probe') <> 1 THEN
        RAISE EXCEPTION 'HypoPG did not register exactly one hypothetical index';
    END IF;
    IF EXISTS (SELECT 1 FROM pg_index
               WHERE indrelid='public.pgextwin_hypopg_probe'::regclass) THEN
        RAISE EXCEPTION 'A real index unexpectedly appeared';
    END IF;
    FOR plan_line IN EXECUTE
      'EXPLAIN (COSTS OFF) SELECT * FROM public.pgextwin_hypopg_probe WHERE key_value=4242'
    LOOP
        plan_text := plan_text || ' ' || plan_line;
    END LOOP;
    IF plan_text NOT LIKE '%Index Scan%' THEN
        RAISE EXCEPTION 'Hypothetical index did not change plan: %', plan_text;
    END IF;
END $$;
SELECT hypopg_reset();
DO $$
DECLARE plan_line text; plan_text text := '';
BEGIN
    IF EXISTS (SELECT 1 FROM hypopg_list_indexes) THEN
        RAISE EXCEPTION 'HypoPG reset did not clear backend-local indexes';
    END IF;
    FOR plan_line IN EXECUTE
      'EXPLAIN (COSTS OFF) SELECT * FROM public.pgextwin_hypopg_probe WHERE key_value=4242'
    LOOP
        plan_text := plan_text || ' ' || plan_line;
    END LOOP;
    IF plan_text NOT LIKE '%Seq Scan%' THEN
        RAISE EXCEPTION 'Reset did not restore baseline plan: %', plan_text;
    END IF;
END $$;
DROP TABLE public.pgextwin_hypopg_probe;
DROP EXTENSION hypopg;
