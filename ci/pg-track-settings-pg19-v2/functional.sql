CREATE EXTENSION pg_track_settings SCHEMA public;

SET work_mem = '10MB';
SELECT public.pg_track_settings_snapshot();
SELECT pg_catalog.pg_sleep(1);
SET work_mem = '5MB';
SELECT public.pg_track_settings_snapshot();
