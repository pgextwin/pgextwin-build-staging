\set ON_ERROR_STOP on
SET statement_timeout = 60000;

CREATE EXTENSION vector;

DO $chk_ver$
DECLARE
    ext_ver text;
    ext_reloc bool;
    ef_search text;
    probes text;
BEGIN
    SELECT extversion, extrelocatable
      INTO ext_ver, ext_reloc
      FROM pg_extension
     WHERE extname = 'vector';

    IF ext_ver IS DISTINCT FROM '1.0.0' THEN
        RAISE EXCEPTION 'Wrong vector extension version: %', ext_ver;
    END IF;
    IF ext_reloc IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'Expected vector extension to be relocatable';
    END IF;

    -- Trigger shared library load and check GUCs registered in _PG_init
    PERFORM '[1,2,3]'::vector <-> '[4,5,6]'::vector;

    ef_search := current_setting('hnsw.ef_search');
    probes := current_setting('ivfflat.probes');
    IF ef_search IS DISTINCT FROM '40' THEN
        RAISE EXCEPTION 'Unexpected default hnsw.ef_search: %', ef_search;
    END IF;
    IF probes IS DISTINCT FROM '-1' THEN
        RAISE EXCEPTION 'Unexpected default ivfflat.probes: %', probes;
    END IF;
END $chk_ver$;

-- 1. Core vector / halfvec / sparsevec / bit operators, functions, and aggregates
DO $chk_ops$
DECLARE
    l2 float8;
    cos float8;
    ip float8;
    l1 float8;
    hd float8;
    jd float8;
    dims int;
    norm_v vector;
    sub_v vector;
    bq bit(3);
    hv_l2 float8;
    sv_l2 float8;
    avg_v vector;
    sum_v vector;
BEGIN
    l2 := '[0,0,0]'::vector <-> '[3,4,0]'::vector;
    IF abs(l2 - 5.0) > 1e-6 THEN
        RAISE EXCEPTION 'Unexpected L2 distance: %', l2;
    END IF;

    cos := '[1,0,0]'::vector <=> '[0,1,0]'::vector;
    IF abs(cos - 1.0) > 1e-6 THEN
        RAISE EXCEPTION 'Unexpected cosine distance: %', cos;
    END IF;

    ip := '[1,2,3]'::vector <#> '[4,5,6]'::vector;
    IF abs(ip - (-32.0)) > 1e-6 THEN
        RAISE EXCEPTION 'Unexpected negative inner product: %', ip;
    END IF;

    l1 := '[1,2,3]'::vector <+> '[4,6,3]'::vector;
    IF abs(l1 - 7.0) > 1e-6 THEN
        RAISE EXCEPTION 'Unexpected L1 distance: %', l1;
    END IF;

    hd := B'101010' <~> B'110010';
    IF abs(hd - 2.0) > 1e-6 THEN
        RAISE EXCEPTION 'Unexpected Hamming distance: %', hd;
    END IF;

    jd := B'1010' <%> B'1100';
    IF abs(jd - (2.0 / 3.0)) > 1e-6 THEN
        RAISE EXCEPTION 'Unexpected Jaccard distance: %', jd;
    END IF;

    dims := vector_dims('[1,2,3,4]'::vector);
    IF dims <> 4 THEN
        RAISE EXCEPTION 'Unexpected vector_dims: %', dims;
    END IF;

    norm_v := l2_normalize('[3,4,0]'::vector);
    IF abs((norm_v <-> '[0.6,0.8,0]'::vector)) > 1e-5 THEN
        RAISE EXCEPTION 'Unexpected l2_normalize result: %', norm_v;
    END IF;

    sub_v := subvector('[1,2,3,4,5]'::vector, 2, 3);
    IF sub_v <> '[2,3,4]'::vector THEN
        RAISE EXCEPTION 'Unexpected subvector result: %', sub_v;
    END IF;

    bq := binary_quantize('[1,-2,3]'::vector);
    IF bq <> B'101' THEN
        RAISE EXCEPTION 'Unexpected binary_quantize result: %', bq;
    END IF;

    hv_l2 := '[0,0,0]'::halfvec(3) <-> '[3,4,0]'::halfvec(3);
    IF abs(hv_l2 - 5.0) > 1e-3 THEN
        RAISE EXCEPTION 'Unexpected halfvec L2 distance: %', hv_l2;
    END IF;

    sv_l2 := '{1:3,2:4}/3'::sparsevec(3) <-> '{}/3'::sparsevec(3);
    IF abs(sv_l2 - 5.0) > 1e-6 THEN
        RAISE EXCEPTION 'Unexpected sparsevec L2 distance: %', sv_l2;
    END IF;

    SELECT avg(v), sum(v)
      INTO avg_v, sum_v
      FROM (VALUES ('[1,2,3]'::vector), ('[3,4,5]'::vector)) AS t(v);
    IF avg_v <> '[2,3,4]'::vector OR sum_v <> '[4,6,8]'::vector THEN
        RAISE EXCEPTION 'Unexpected vector aggregate results: avg=%, sum=%', avg_v, sum_v;
    END IF;
END $chk_ops$;

