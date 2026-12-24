\set ON_ERROR_STOP on
DO $$ BEGIN
  IF current_setting('wal_level') <> 'logical' THEN
    RAISE EXCEPTION 'wal_level was not logical';
  END IF;
  IF position('wal2json' IN current_setting('output_plugin_libraries')) = 0 THEN
    RAISE EXCEPTION 'wal2json is not allowlisted as a trusted output plugin';
  END IF;
END $$;
CREATE TABLE public.pgextwin_wal2json_probe (id integer PRIMARY KEY, payload text NOT NULL);
ALTER TABLE public.pgextwin_wal2json_probe REPLICA IDENTITY FULL;
SELECT slot_name FROM pg_create_logical_replication_slot('pgextwin_wal2json_pilot','wal2json');
INSERT INTO public.pgextwin_wal2json_probe (id,payload) VALUES (1,'begin');
UPDATE public.pgextwin_wal2json_probe SET payload='changed' WHERE id=1;
DELETE FROM public.pgextwin_wal2json_probe WHERE id=1;
CREATE TEMP TABLE pgextwin_wal2json_decoded AS
SELECT data::jsonb AS payload
FROM pg_logical_slot_get_changes('pgextwin_wal2json_pilot',NULL,NULL,'format-version','1');
DO $$
DECLARE change_kind text;
BEGIN
  FOREACH change_kind IN ARRAY ARRAY['insert','update','delete'] LOOP
    IF NOT EXISTS (
      SELECT 1
      FROM pgextwin_wal2json_decoded d
      CROSS JOIN LATERAL jsonb_array_elements(d.payload->'change') AS item
      WHERE item->>'kind'=change_kind
        AND item->>'schema'='public'
        AND item->>'table'='pgextwin_wal2json_probe'
    ) THEN
      RAISE EXCEPTION 'No decoded wal2json JSON change for kind %',change_kind;
    END IF;
  END LOOP;
  IF (SELECT count(*) FROM public.pgextwin_wal2json_probe) <> 0 THEN
    RAISE EXCEPTION 'DML fixture was not deleted';
  END IF;
END $$;
SELECT pg_drop_replication_slot('pgextwin_wal2json_pilot');
DROP TABLE public.pgextwin_wal2json_probe;
