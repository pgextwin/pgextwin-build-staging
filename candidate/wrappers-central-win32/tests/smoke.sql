-- Candidate-only wrappers (Auth0 feature) functional assurance SQL for central contract.
-- Grounded in staging PR #1876 (21 functional cases across 5 Test Contract v2 scenarios).
-- Loopback fixture only (http://127.0.0.1:3796); no live external service or trust-store mutation.
BEGIN;
SET LOCAL statement_timeout = '45s';
CREATE EXTENSION IF NOT EXISTS wrappers WITH SCHEMA public;
SET LOCAL search_path = public, pg_catalog, pg_temp;

CREATE TEMP TABLE wrapper_functional_results(id text PRIMARY KEY) ON COMMIT DROP;

CREATE FUNCTION pg_temp.w_assert(case_id text, ok boolean) RETURNS void LANGUAGE plpgsql AS $assert$
BEGIN
    IF ok IS DISTINCT FROM TRUE THEN
        RAISE EXCEPTION 'wrappers functional case failed: %', case_id;
    END IF;
    INSERT INTO pg_temp.wrapper_functional_results VALUES (case_id);
END;
$assert$;

CREATE FUNCTION pg_temp.w_reject(
    case_id text,
    statement_text text,
    expected_state text,
    expected_message_fragment text DEFAULT NULL
) RETURNS void LANGUAGE plpgsql AS $reject$
DECLARE
    got_state text;
    got_message text;
BEGIN
    BEGIN
        EXECUTE statement_text;
    EXCEPTION WHEN OTHERS THEN
        GET STACKED DIAGNOSTICS got_state = RETURNED_SQLSTATE, got_message = MESSAGE_TEXT;
    END;
    PERFORM pg_temp.w_assert(
        case_id,
        got_state = expected_state
        AND (expected_message_fragment IS NULL OR position(lower(expected_message_fragment) IN lower(got_message)) > 0)
        AND position('fixture-only' IN coalesce(got_message, '')) = 0
    );
END;
$reject$;

SELECT pg_temp.w_assert('extension-version', (SELECT extversion = '0.6.4' FROM pg_extension WHERE extname = 'wrappers'));
SELECT pg_temp.w_assert('bootstrap-columns', (
    SELECT array_agg(attname::text ORDER BY attnum) = ARRAY['fdw_name','create_times','rows_in','rows_out','bytes_in','bytes_out','metadata','created_at','updated_at']::text[]
    FROM pg_attribute WHERE attrelid = 'public.wrappers_fdw_stats'::regclass AND attnum > 0 AND NOT attisdropped
));
SELECT pg_temp.w_assert('bootstrap-types', (
    SELECT array_agg(atttypid::regtype::text ORDER BY attnum) = ARRAY['text','bigint','bigint','bigint','bigint','bigint','jsonb','timestamp with time zone','timestamp with time zone']::text[]
    FROM pg_attribute WHERE attrelid = 'public.wrappers_fdw_stats'::regclass AND attnum > 0 AND NOT attisdropped
));
SELECT pg_temp.w_assert('bootstrap-primary-key', EXISTS(
    SELECT 1 FROM pg_constraint WHERE conrelid = 'public.wrappers_fdw_stats'::regclass AND contype = 'p'
));

CREATE FOREIGN DATA WRAPPER wfunc_auth0 HANDLER auth0_fdw_handler VALIDATOR auth0_fdw_validator;
SELECT pg_temp.w_assert('auth0-handler-validator', EXISTS(
    SELECT 1 FROM pg_foreign_data_wrapper
    WHERE fdwname = 'wfunc_auth0'
      AND fdwhandler = 'auth0_fdw_handler()'::regprocedure
      AND fdwvalidator = 'auth0_fdw_validator(text[],oid)'::regprocedure
));

CREATE SERVER wfunc_origin FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (url 'http://127.0.0.1:3796/', api_key 'fixture-only');
CREATE FOREIGN TABLE wfunc_users(
    user_id text, email text, email_verified bool, username text, phone_number text, phone_verified bool,
    created_at text, updated_at text, identities jsonb, app_metadata jsonb, user_metadata jsonb,
    picture text, name text, nickname text, multifactor jsonb, last_ip text, last_login text,
    logins_count int, blocked bool, given_name text, family_name text
) SERVER wfunc_origin OPTIONS (object 'users');

SELECT pg_temp.w_assert('upstream-filter-one', (SELECT count(*) = 1 FROM wfunc_users WHERE email = 'john@doe.com'));
SELECT pg_temp.w_assert('upstream-filter-none', (SELECT count(*) = 0 FROM wfunc_users WHERE email = 'not-a-fixture-user@example.invalid'));

WITH fetched AS MATERIALIZED (
    SELECT user_id, email, email_verified, username, phone_number, phone_verified, created_at, updated_at,
           identities, app_metadata, user_metadata, picture, name, nickname, multifactor, last_ip, last_login,
           logins_count, blocked, given_name, family_name
    FROM wfunc_users
    WHERE email = 'john@doe.com'
)
SELECT pg_temp.w_assert('upstream-full-row-21-columns', (
    SELECT to_jsonb(fetched) = $fixture${"email":"john@doe.com","email_verified":true,"user_id":"auth0|1234567890abcdef","username":"userexample","phone_number":"123-456-7890","phone_verified":true,"created_at":"2023-05-16T07:41:08.028Z","updated_at":"2023-05-16T08:41:08.028Z","identities":[{"connection":"Username-Password-Authentication","user_id":"1234567890abcdef","provider":"auth0","isSocial":false}],"app_metadata":{},"user_metadata":{},"picture":"https://example.com/avatar.jpg","name":"John Doe","nickname":"Johnny","multifactor":[],"last_ip":"192.168.1.1","last_login":"2023-05-16T08:41:08.028Z","logins_count":1,"blocked":false,"given_name":"John","family_name":"Doe"}$fixture$::jsonb
    FROM fetched
));

SELECT pg_temp.w_assert('upstream-projection', (
    SELECT user_id = 'auth0|1234567890abcdef' AND logins_count = 1 AND NOT blocked
    FROM wfunc_users LIMIT 1
));

CREATE SERVER wfunc_page FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (url 'http://127.0.0.1:3796/candidate/paged', api_key 'fixture-only');
CREATE FOREIGN TABLE wfunc_paged_users(user_id text, logins_count int, blocked bool) SERVER wfunc_page OPTIONS (object 'users');

SELECT pg_temp.w_assert('two-pages-51-rows', (
    SELECT count(*) = 51 AND count(DISTINCT user_id) = 51 AND min(logins_count) = 1 AND max(logins_count) = 51
       AND sum(logins_count) = 1326 AND bool_and(NOT blocked)
    FROM wfunc_paged_users
));
SELECT pg_temp.w_assert('second-page-filter', (
    SELECT count(*) = 1 AND min(user_id) = 'candidate|051'
    FROM wfunc_paged_users
    WHERE logins_count = 51
));

SELECT pg_temp.w_reject('validator-neither-key',
    $$CREATE SERVER wfunc_no_key FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (url 'http://127.0.0.1:3796/')$$,
    'HV000', 'exactly one');
SELECT pg_temp.w_reject('validator-both-key-options',
    $$CREATE SERVER wfunc_both FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (url 'http://127.0.0.1:3796/', api_key 'fixture-only', api_key_id 'synthetic-not-used')$$,
    'HV000', 'exactly one');
SELECT pg_temp.w_reject('validator-missing-url',
    $$CREATE SERVER wfunc_no_url FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (api_key 'fixture-only')$$,
    'HV000', 'url');
SELECT pg_temp.w_reject('validator-missing-object',
    $$CREATE FOREIGN TABLE wfunc_no_object(user_id text) SERVER wfunc_origin$$,
    'HV00D', 'required option');

CREATE SERVER wfunc_invalid FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (url 'not-a-url', api_key 'fixture-only');
CREATE FOREIGN TABLE wfunc_bad_url(user_id text) SERVER wfunc_invalid OPTIONS (object 'users');
SELECT pg_temp.w_reject('invalid-url-fdw-error', $$SELECT user_id FROM wfunc_bad_url$$, 'HV000', 'parse url');

CREATE SERVER wfunc_denied FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (url 'http://127.0.0.1:3796/candidate/denied', api_key 'fixture-only');
CREATE FOREIGN TABLE wfunc_denied_users(user_id text) SERVER wfunc_denied OPTIONS (object 'users');
SELECT pg_temp.w_reject('http-401-fdw-error', $$SELECT user_id FROM wfunc_denied_users$$, 'HV000', '401');

CREATE SERVER wfunc_malformed FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (url 'http://127.0.0.1:3796/candidate/malformed', api_key 'fixture-only');
CREATE FOREIGN TABLE wfunc_malformed_users(user_id text) SERVER wfunc_malformed OPTIONS (object 'users');
SELECT pg_temp.w_reject('malformed-json-fdw-error', $$SELECT user_id FROM wfunc_malformed_users$$, 'HV000', 'decod');

-- Negative protocol check only: HTTPS against plain HTTP loopback must reject, not fall back.
CREATE SERVER wfunc_tls FOREIGN DATA WRAPPER wfunc_auth0 OPTIONS (url 'https://127.0.0.1:3796/', api_key 'fixture-only');
CREATE FOREIGN TABLE wfunc_tls_users(user_id text) SERVER wfunc_tls OPTIONS (object 'users');
SELECT pg_temp.w_reject('https-to-http-rejected', $$SELECT user_id FROM wfunc_tls_users$$, 'HV000');

SELECT pg_temp.w_assert('query-after-error', (SELECT count(*) = 1 FROM wfunc_users));
SELECT pg_temp.w_assert('stats-create-times', (SELECT create_times > 0 FROM public.wrappers_fdw_stats WHERE fdw_name = 'Auth0Fdw'));

SELECT 'FUNCTIONAL_OK:' || id FROM pg_temp.wrapper_functional_results ORDER BY id;
ROLLBACK;
