CREATE EXTENSION orafce;
DO $$
BEGIN
    IF (SELECT extversion FROM pg_extension WHERE extname = 'orafce')
        IS DISTINCT FROM '4.17' THEN
        RAISE EXCEPTION 'Expected orafce SQL version 4.17';
    END IF;
END
$$;

DO $$
DECLARE
    actual_date date;
BEGIN
    actual_date := oracle.add_months(DATE '2024-01-31', 1);
    IF actual_date IS DISTINCT FROM DATE '2024-02-29' THEN
        RAISE EXCEPTION 'Expected oracle.add_months(2024-01-31, 1) = 2024-02-29, got %', actual_date;
    END IF;
END
$$;

DROP EXTENSION orafce;
