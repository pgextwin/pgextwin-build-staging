\set ON_ERROR_STOP on
SET statement_timeout = 30000;
CREATE EXTENSION http;

DO $smoke$
DECLARE
    ext_ver text;
    resp http_response;
    hdr_val text;
    enc_str text;
    enc_jb text;
    roundtrip text;
    opt_count int;
BEGIN
    SELECT extversion INTO ext_ver FROM pg_extension WHERE extname = 'http';
    IF ext_ver IS DISTINCT FROM '@@EXPECTED_SQL_VERSION@@' THEN
        RAISE EXCEPTION 'Wrong http extension version: %', ext_ver;
    END IF;

    -- Status code
    SELECT * INTO resp FROM http_get('@@BASE_URL@@/status/202');
    IF resp.status <> 202 THEN
        RAISE EXCEPTION 'Expected status 202, got %', resp.status;
    END IF;

    -- Response header parsing (exercises MSVC header_string_to_array)
    SELECT value INTO hdr_val
    FROM (
        SELECT (unnest(headers)).*
        FROM http_get('@@BASE_URL@@/headers')
    ) h
    WHERE lower(field) = 'x-custom-header';
    IF hdr_val IS DISTINCT FROM 'pgextwin-ok' THEN
        RAISE EXCEPTION 'Expected header X-Custom-Header=pgextwin-ok, got %', hdr_val;
    END IF;

    -- GET with query args
    SELECT * INTO resp FROM http_get('@@BASE_URL@@/echo?foo=bar');
    IF resp.status <> 200 OR (resp.content::jsonb->'args'->>'foo') IS DISTINCT FROM 'bar' THEN
        RAISE EXCEPTION 'Unexpected GET response: status=%, content=%', resp.status, resp.content;
    END IF;

    -- POST with payload
    SELECT * INTO resp FROM http_post('@@BASE_URL@@/echo', 'hello-post', 'text/plain');
    IF resp.status <> 200 OR (resp.content::jsonb->>'method') IS DISTINCT FROM 'POST' OR (resp.content::jsonb->>'data') IS DISTINCT FROM 'hello-post' THEN
        RAISE EXCEPTION 'Unexpected POST response: status=%, content=%', resp.status, resp.content;
    END IF;

    -- PUT with payload
    SELECT * INTO resp FROM http_put('@@BASE_URL@@/echo', 'hello-put', 'text/plain');
    IF resp.status <> 200 OR (resp.content::jsonb->>'method') IS DISTINCT FROM 'PUT' OR (resp.content::jsonb->>'data') IS DISTINCT FROM 'hello-put' THEN
        RAISE EXCEPTION 'Unexpected PUT response: status=%, content=%', resp.status, resp.content;
    END IF;

    -- PATCH with JSON payload
    SELECT * INTO resp FROM http_patch('@@BASE_URL@@/echo', '{"k":"v"}', 'application/json');
    IF resp.status <> 200 OR (resp.content::jsonb->>'method') IS DISTINCT FROM 'PATCH' OR (resp.content::jsonb->>'data') IS DISTINCT FROM '{"k":"v"}' THEN
        RAISE EXCEPTION 'Unexpected PATCH response: status=%, content=%', resp.status, resp.content;
    END IF;

    -- DELETE
    SELECT * INTO resp FROM http_delete('@@BASE_URL@@/echo?del=1');
    IF resp.status <> 200 OR (resp.content::jsonb->>'method') IS DISTINCT FROM 'DELETE' THEN
        RAISE EXCEPTION 'Unexpected DELETE response: status=%, content=%', resp.status, resp.content;
    END IF;

    -- HEAD
    SELECT value INTO hdr_val
    FROM (
        SELECT (unnest(headers)).*
        FROM http_head('@@BASE_URL@@/headers')
    ) h
    WHERE lower(field) = 'abcde';
    IF hdr_val IS DISTINCT FROM 'abcde' THEN
        RAISE EXCEPTION 'Expected HEAD header Abcde=abcde, got %', hdr_val;
    END IF;

    -- Custom request header via http()
    SELECT * INTO resp FROM http(('GET', '@@BASE_URL@@/echo', ARRAY[http_header('X-Req-Header', 'sent-ok')], NULL, NULL)::http_request);
    IF resp.status <> 200 OR (resp.content::jsonb->>'x_req') IS DISTINCT FROM 'sent-ok' THEN
        RAISE EXCEPTION 'Unexpected custom header echo: status=%, content=%', resp.status, resp.content;
    END IF;

    -- Utility functions
    enc_str := urlencode('a b&c=1');
    IF enc_str IS DISTINCT FROM 'a+b%26c%3D1' THEN
        RAISE EXCEPTION 'Unexpected urlencode(varchar): %', enc_str;
    END IF;

    enc_jb := urlencode(jsonb_build_object('this', 'that'));
    IF enc_jb IS DISTINCT FROM 'this=that' THEN
        RAISE EXCEPTION 'Unexpected urlencode(jsonb): %', enc_jb;
    END IF;

    roundtrip := bytea_to_text(text_to_bytea('pgextwin-binary-check'));
    IF roundtrip IS DISTINCT FROM 'pgextwin-binary-check' THEN
        RAISE EXCEPTION 'Unexpected text_to_bytea/bytea_to_text roundtrip: %', roundtrip;
    END IF;

    -- curlopt set / list / reset and GUC
    IF NOT http_set_curlopt('CURLOPT_TIMEOUT_MS', '15000') THEN
        RAISE EXCEPTION 'http_set_curlopt failed';
    END IF;
    SELECT count(*) INTO opt_count FROM http_list_curlopt() WHERE curlopt = 'CURLOPT_TIMEOUT_MS' AND value = '15000';
    IF opt_count <> 1 THEN
        RAISE EXCEPTION 'Expected CURLOPT_TIMEOUT_MS=15000 in http_list_curlopt(), got count %', opt_count;
    END IF;
    IF NOT http_reset_curlopt() THEN
        RAISE EXCEPTION 'http_reset_curlopt failed';
    END IF;
END;
$smoke$;

SET http.CURLOPT_TIMEOUT_MS = '10000';
SHOW http.CURLOPT_TIMEOUT_MS;
RESET http.CURLOPT_TIMEOUT_MS;
DROP EXTENSION http;
