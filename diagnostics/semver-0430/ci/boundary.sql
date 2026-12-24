DO $boundary$
DECLARE bad text; ok text; rejected boolean;
BEGIN
 FOREACH bad IN ARRAY ARRAY['2147483648.0.0','0.2147483648.0','0.0.2147483648','999999999999999999999999.0.0'] LOOP
   IF is_semver(bad) THEN RAISE EXCEPTION 'accepted %',bad; END IF;
   rejected := false;
   BEGIN PERFORM bad::semver; EXCEPTION WHEN OTHERS THEN
     IF SQLERRM NOT LIKE '%version number exceeds 31-bit range%' THEN RAISE; END IF;
     rejected := true;
   END;
   IF NOT rejected THEN RAISE EXCEPTION 'cast accepted %',bad; END IF;
   FOREACH ok IN ARRAY ARRAY['0.0.0','2147483647.0.0','0.2147483647.0','0.0.2147483647'] LOOP
     IF NOT is_semver(ok) OR (ok::semver)::text <> ok THEN RAISE EXCEPTION 'valid boundary rejected: %',ok; END IF;
   END LOOP;
 END LOOP;
END $boundary$;
