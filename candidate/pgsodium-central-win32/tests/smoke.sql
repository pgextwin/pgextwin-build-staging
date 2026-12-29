CREATE EXTENSION pgsodium;
DO $body$ BEGIN
 IF (SELECT extversion FROM pg_extension WHERE extname='pgsodium') IS DISTINCT FROM '3.1.11' THEN RAISE EXCEPTION 'extension version mismatch'; END IF;
 IF octet_length(pgsodium.randombytes_buf(32)) IS DISTINCT FROM 32 THEN RAISE EXCEPTION 'random length mismatch'; END IF;
 IF encode(pgsodium.crypto_generichash('abc'::bytea,NULL::bytea),'hex') IS DISTINCT FROM 'bddd813c634239723171ef3fee98579b94964e3bb1cb3e427262c8c068d52319' THEN RAISE EXCEPTION 'BLAKE2b-256 mismatch'; END IF;
END $body$;
