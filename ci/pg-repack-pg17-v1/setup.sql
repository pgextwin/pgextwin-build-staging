CREATE EXTENSION pg_repack;
DROP TABLE IF EXISTS public.pgextwin_repack_probe;
CREATE TABLE public.pgextwin_repack_probe (
    id integer PRIMARY KEY,
    payload text NOT NULL
);
INSERT INTO public.pgextwin_repack_probe
SELECT g, repeat(md5(g::text), 4)
FROM generate_series(1, 20000) AS g;
UPDATE public.pgextwin_repack_probe
SET payload = payload || '-updated'
WHERE id % 3 = 0;
DELETE FROM public.pgextwin_repack_probe
WHERE id % 7 = 0;
ANALYZE public.pgextwin_repack_probe;
