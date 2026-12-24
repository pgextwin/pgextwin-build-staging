CREATE EXTENSION pg_hint_plan;
DROP TABLE IF EXISTS public.pgextwin_hint_probe;
CREATE TABLE public.pgextwin_hint_probe (
    id integer PRIMARY KEY,
    payload text NOT NULL
);
INSERT INTO public.pgextwin_hint_probe
SELECT g, repeat('x', 100)
FROM generate_series(1, 50000) AS g;
ANALYZE public.pgextwin_hint_probe;
