-- Phase 1: create extensions and probe table, then the server is restarted
-- so the phase-2 scan cannot be served from shared_buffers.
\set ON_ERROR_STOP on
CREATE EXTENSION pg_stat_statements;
CREATE EXTENSION pg_stat_kcache;
CREATE TABLE kcache_io_probe AS
  SELECT i, repeat('x', 200) AS payload FROM generate_series(1, 20000) AS i;
CHECKPOINT;
