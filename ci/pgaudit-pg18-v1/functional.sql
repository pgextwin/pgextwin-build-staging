CREATE EXTENSION pgaudit;
SET pgaudit.log = 'read,write,ddl';
SET pgaudit.log_relation = on;

DROP TABLE IF EXISTS public.pgextwin_pgaudit_probe;
CREATE TABLE public.pgextwin_pgaudit_probe (
    id integer PRIMARY KEY,
    payload text NOT NULL
);
INSERT INTO public.pgextwin_pgaudit_probe
VALUES (1, 'pgextwin');
SELECT payload
FROM public.pgextwin_pgaudit_probe
WHERE id = 1;
