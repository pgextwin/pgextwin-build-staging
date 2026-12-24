SET TIME ZONE 'UTC';
CREATE EXTENSION pldbgapi;

DO $$
DECLARE
    actual_version text;
    proxy_ok boolean;
BEGIN
    SELECT extversion INTO actual_version
    FROM pg_extension
    WHERE extname = 'pldbgapi';

    IF actual_version IS DISTINCT FROM '1.2' THEN
        RAISE EXCEPTION 'Expected pldbgapi SQL version 1.2, got %', actual_version;
    END IF;

    SELECT serverversionnum = current_setting('server_version_num')::integer
           AND serverprocessid = pg_backend_pid()
           AND proxyapiver > 0
    INTO proxy_ok
    FROM pldbg_get_proxy_info();

    IF proxy_ok IS DISTINCT FROM true THEN
        RAISE EXCEPTION 'pldbg_get_proxy_info() did not return expected server metadata';
    END IF;
END
$$;

DROP EXTENSION pldbgapi;
