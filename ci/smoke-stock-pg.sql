\set ON_ERROR_STOP on
\echo PLR_STOCK_POSTGRES_BOOT
SELECT version() AS postgres_version, current_setting('server_version_num') AS server_version_num;
CREATE EXTENSION plr;
SELECT extversion FROM pg_extension WHERE extname = 'plr';
SELECT lanpltrusted FROM pg_language WHERE lanname = 'plr';
SELECT name, value FROM r_version() WHERE name IN ('major','minor','arch','crt','platform') ORDER BY name;

CREATE SCHEMA plr_audit;
REVOKE ALL ON SCHEMA plr_audit FROM PUBLIC;
CREATE FUNCTION plr_audit.double_integer(integer) RETURNS integer
LANGUAGE plr STRICT AS 'as.integer(arg1 * 2L)';
REVOKE EXECUTE ON FUNCTION plr_audit.double_integer(integer) FROM PUBLIC;
SELECT plr_audit.double_integer(21) AS plr_basic_result;

DO $check$
DECLARE v jsonb;
BEGIN
  IF (SELECT extversion FROM pg_extension WHERE extname = 'plr') IS DISTINCT FROM '8.4.8.12'
     OR (SELECT lanpltrusted FROM pg_language WHERE lanname = 'plr') IS DISTINCT FROM false
  THEN RAISE EXCEPTION 'PL/R SQL version or trust differs'; END IF;
  SELECT jsonb_object_agg(name,value) INTO v FROM r_version();
  IF v->>'major' IS DISTINCT FROM '4' OR v->>'minor' IS DISTINCT FROM '6.2'
     OR v->>'arch' IS DISTINCT FROM 'x86_64' OR lower(v->>'crt') IS DISTINCT FROM 'ucrt'
  THEN RAISE EXCEPTION 'Wrong R runtime'; END IF;
  IF plr_audit.double_integer(21) IS DISTINCT FROM 42
     OR plr_audit.double_integer(0) IS DISTINCT FROM 0
     OR plr_audit.double_integer(NULL::integer) IS NOT NULL
  THEN RAISE EXCEPTION 'PL/R calculation/STRICT result differs'; END IF;
END
$check$;
SELECT 'PLR_STOCK_POSTGRES_R_RUNTIME_SMOKE_PASS' AS status;
