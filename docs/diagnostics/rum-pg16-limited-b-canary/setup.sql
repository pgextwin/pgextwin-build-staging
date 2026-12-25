-- New isolated diagnostic fixture. NOT an upstream regression replacement.
-- Use only in the approved, disposable PG16.16 canary database.
-- Derived from sql/rum_validate.sql at d66640112d88572d21dc93ff873cafe3b11c9521.
-- Copyright and license retained in README.md.
CREATE EXTENSION rum;
CREATE SCHEMA rum_canary;
SET search_path TO pg_catalog, public, rum_canary;
CREATE OPERATOR CLASS rum_canary.rum_tsvector_norm_ops
FOR TYPE tsvector USING rum AS
  OPERATOR 1 @@ (tsvector, tsquery),
  OPERATOR 2 <=> (tsvector, rum_distance_query) FOR ORDER BY pg_catalog.float_ops,
  FUNCTION 1 gin_cmp_tslexeme(text, text),
  FUNCTION 2 rum_extract_tsvector(tsvector,internal,internal,internal,internal),
  FUNCTION 3 rum_extract_tsquery(tsquery,internal,smallint,internal,internal,internal,internal),
  FUNCTION 4 rum_tsquery_consistent(internal,smallint,tsvector,int,internal,internal,internal,internal),
  FUNCTION 5 gin_cmp_prefix(text,text,smallint,internal),
  FUNCTION 6 rum_tsvector_config(internal),
  FUNCTION 7 rum_tsquery_pre_consistent(internal,smallint,tsvector,int,internal,internal,internal,internal),
  FUNCTION 8 rum_tsquery_distance(internal,smallint,tsvector,int,internal,internal,internal,internal,internal),
  FUNCTION 10 rum_ts_join_pos(internal,internal),
  STORAGE text;
CREATE TABLE rum_canary.docs (
  id integer PRIMARY KEY,
  a tsvector,
  b tsvector,
  k integer,
  payload integer NOT NULL
) WITH (fillfactor=70);
INSERT INTO rum_canary.docs
SELECT i,
 CASE WHEN i % 19=0 THEN NULL
      WHEN i % 17=0 THEN ''::tsvector
      WHEN i % 5=0 THEN to_tsvector('pg_catalog.english','not relevant')
      ELSE to_tsvector('pg_catalog.english',
           repeat('bar ',1+i%11) || repeat('foo ',i%7) || ' baz') END,
 CASE WHEN i % 23=0 THEN NULL
      WHEN i % 13=0 THEN ''::tsvector
      ELSE to_tsvector('pg_catalog.english',
           repeat('foo ',1+i%9) || repeat('bar ',i%5) || ' extra') END,
 CASE WHEN i % 31=0 THEN NULL ELSE i%53 END,
 0
FROM generate_series(1,2048) AS g(i);
CREATE INDEX docs_norm_idx ON rum_canary.docs
  USING rum (a rum_canary.rum_tsvector_norm_ops,
             b rum_canary.rum_tsvector_norm_ops,
             k rum_int4_ops);
ANALYZE rum_canary.docs;
-- Commit before the reader's REPEATABLE READ transaction. No mutation by setup thereafter.
