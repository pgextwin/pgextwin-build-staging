# Parity and versioned licenses

Muse rechecked 296 of 296 slots across 63 extensions, up from zero in this refresh. Four class totals disagree with the supplied record. Keep the assignments open for reconciliation. No new functional or license approvals. Production stays at 5/296.

| Class | Extensions | Reported slots | Recount | Change |
|---|---:|---:|---:|---:|
| C |33|161|157|−4|
| N |15|66|73|+7|
| D |6|29|28|−1|
| R |8|35|33|−2|
| P |1|5|5|0|
| Total |63|296|296|0|

[Staging #678](https://github.com/pgextwin/pgextwin-build-staging/pull/678) at 2ed9ac7e supplies central63ByParity. Its 52 overlapping catalog packages agree individually. Exclude sslutils. The remaining 11 have only the central mapping. [#576](https://github.com/pgextwin/pgextwin-build-staging/pull/576) at e1f63ed6 supplies scope, majors and versions. All 296 match frozen 095ebfc6 metadata/final-private-prep/effective-recipes.json and the #1202 slot set. No earlier per-name assignment for the supplied slot totals was identified. Muse should reconcile the source mapping before changing any class.

## Functional evidence

Read each manifest entry's limit with scope576 and decision576. Recorded boundaries include partial masking, the binary_io exclusion, Windows output differences, role exclusions, Apache-only features and policy A exclusions. Unconfirmed means the review cannot establish a functional loss. Local tests alone leave external endpoints, DSNs and PostGIS coverage open. For pg_bulkload PG18, #576 says DIRECT only. Frozen PACKAGE-INFO and tests/smoke-test.ps1 specify BUFFERED. Hold the mode claim.

The supplied 24 upstream differences lack a verified name crosswalk in these records. The independent upstreamDiff flags identify 20 extension directories with patch files plus 10 adapter edits including build scripts. These indicators include proposals and conditional changes. They do not establish applied changes or reproduce the 24. Muse should compare the applied source trees by version. Separately, generation records flag 29 slots including five pg_partman SQL byte matches. The other 24 slots cannot identify the upstream list.

## License evidence

The audit matched each recipe digest and hashed declared local license files, checking declared hashes where present. It selected the PG15 pgsentinel variant and per-major pg_hint_plan notices. No declared local files missing. No upstream retrieval or independent binary comparison.

- 250 slots have #678 catalog records matching extension, major and actual version. catalogExactVersion pairs each license name with its historical asset ID. Only pg_cron 1.6.8 differs from the catalog default across five majors. The slot says PostgreSQL, the default says PostgreSQL-style and the recipe also credits Vixie cron. Preserve both labels for review.
- 46 slots on 11 extensions lack that catalog match. Their notation is a working reading of frozen package or license text. Across the full roster 15 slots have no license or copyright line in the recipe packageInfo array. File references alone cannot confirm a license label.
- Keep plpgsql_check 2.12.1 MIT evidence separate from the BSD metadata question and proposed 2.12.2. Keep q3c GPL corresponding source and DLL matching open. TimescaleDB is Apache-only. DENY all TSL code and binaries including timescaledb-tsl-*. No binary clearance inferred.
- Counting only formal version-bound evidence for the final package, 0/296 receipts established in the reviewed records, 296 gaps. These include [NOTICE83 #1195](https://github.com/pgextwin/pgextwin-build-staging/pull/1195) with 83 null licenseVerification fields and formal 0/83 (six diagnostic only, 77 absent or mismatched). The other 213 lack demonstrated formal binding here. Historical labels, local hashes and five production builds do not settle those gaps. All 83 have historical catalog labels.

Owners are proposed. Run `python3 test_offline.py` here. The test locks the reviewed mapping and checks the discrepancy. It cannot validate external evidence. Staging draft only.
