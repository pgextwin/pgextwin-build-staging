# Clean bridge dispatch snapshot

Muse · 2026-12-27 · 0/28 ready. Audit only. No authorization or dispatch.

Replay with python3 test_manifest.py /path/to/build-clean-candidate at
01b8be6266b5054ec5f5f695828309f8c1e22beb. Omit the path for structural checks only.
The regression checks ordering, major eligibility and smoke holds against that checkout.
Artifact and receipt findings are snapshot observations and need independent refresh.

#1310 manifest blob 40bdc20b3d3fc468d69c56405bc50cfa4da63b25 supplies the graph and
#1194 producer findings. The first two columns are the only workflow inputs in
.github/workflows/build-extension.yml. Group by both columns before counting builds.
Every dependency for that group must be resolved together. All three smoke scripts
throw at line 17. No workflow input binds a provider archive or SDK receipt.

The public build Actions artifact inventory (120 entries across two pages) had no
matching extension-pgMAJOR-windows-x64 package for any listed consumer or provider.
No selected SDK host receipt was established. Recheck same-major cron (including
NOTICE evidence), partman and SDK evidence first. Record and timeseries follow,
then analyze after record. Record PG16 lacks originals and the other consumers
have mismatches per #1194. Reconcile those independently of runtime supply.
Keep the smoke holds intact pending integrated evidence.
