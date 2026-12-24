\set ON_ERROR_STOP on
SET statement_timeout = 30000;
CREATE EXTENSION h3;
DO $$
DECLARE
    cell h3index;
    parent_cell h3index;
    disk_count integer;
    dist bigint;
BEGIN
    IF (SELECT extversion FROM pg_extension WHERE extname = 'h3') IS DISTINCT FROM 'unreleased' THEN
        RAISE EXCEPTION 'Wrong h3 extension version';
    END IF;
    IF h3_get_extension_version() IS DISTINCT FROM 'unreleased' THEN
        RAISE EXCEPTION 'h3_get_extension_version() mismatch: %', h3_get_extension_version();
    END IF;

    cell := h3_latlng_to_cell(POINT(-144.52399108028, 49.7165031828995), 3);
    IF cell <> '831c02fffffffff'::h3index THEN
        RAISE EXCEPTION 'Unexpected h3_latlng_to_cell result: %', cell;
    END IF;
    IF NOT h3_is_valid_cell(cell) THEN
        RAISE EXCEPTION 'h3_is_valid_cell returned false for %', cell;
    END IF;
    IF h3_get_resolution(cell) <> 3 THEN
        RAISE EXCEPTION 'Unexpected resolution: %', h3_get_resolution(cell);
    END IF;

    parent_cell := h3_cell_to_parent(cell, 2);
    IF h3_get_resolution(parent_cell) <> 2 THEN
        RAISE EXCEPTION 'Unexpected parent resolution: %', h3_get_resolution(parent_cell);
    END IF;

    SELECT count(*) INTO disk_count FROM h3_grid_disk(cell, 1);
    IF disk_count <> 7 THEN
        RAISE EXCEPTION 'Expected 7 cells in k=1 hexagon disk, got %', disk_count;
    END IF;

    dist := h3_grid_distance(cell, '831c00fffffffff'::h3index);
    IF dist <> 1 THEN
        RAISE EXCEPTION 'Expected grid distance 1, got %', dist;
    END IF;
END $$;
SELECT
    h3_get_extension_version() AS ext_version,
    h3_latlng_to_cell(POINT(-144.52399108028, 49.7165031828995), 3) AS cell,
    h3_get_resolution('831c02fffffffff'::h3index) AS resolution;
DROP EXTENSION h3;
