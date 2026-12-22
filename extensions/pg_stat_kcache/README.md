# pg_stat_kcache 2.3.2 — unsigned Windows CPU-only rehearsal

This Windows x64 diagnostic covers only PostgreSQL 16.16. No distributable artifact or product acceptance.
It validates user and system CPU time only. Physical I/O and other unsupported
counters must not be interpreted as measured zeros: the original function must
return NULL for the tested I/O counters. PostgreSQL's bundled pg_stat_statements
is required, is not altered, and is not included in this ZIP.

The upstream C, control and SQL files are not modified. This non-publishing
candidate cannot authorize a production release. See LICENSE and UPSTREAM-README.md.
