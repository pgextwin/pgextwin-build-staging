# pg_statsinfo monitoring-set Windows probe

Owner decision 2026-12-28: monitoring set (agent + reporter), not storage-only.
Probe: build agent DLL + pg_statsinfod daemon + reporter EXE on windows-latest (PG18),
start PostgreSQL with shared_preload_libraries, verify daemon spawn and snapshot.
Candidate only; no formal inclusion, publication, or upstream contact.
