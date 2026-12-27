# Supplement-6 readiness · Muse · 2026-12-27

19/29 have current-version Windows smoke and licence evidence at pgextwin/build-clean-candidate 01b8be6266b5054ec5f5f695828309f8c1e22beb. Current means the upstream version and commit declared at that HEAD. No formal adoption implied.

| Extension | Version | PG | Works | Same-build licence | Both | Clean run |
|---|---|---|---:|---:|---:|---|
| pg_partman | 5.5.1 | 15–19 | 0/5 | 0/5 | 0/5 | missing |
| pg_statviz | 1.3 | 15–19 | 5/5 | 5/5 | 5/5 | 52046097571 |
| pg_variables | 1.2.1 | 15–18 | 4/4 | 4/4 | 4/4 | 52046502700 |
| pgTAP | 1.3.4 | 15–19 | 5/5 | 5/5 | 5/5 | 52046558573 |
| pg_background | 2.0.5 | 15–19 | 5/5 | 5/5 | 5/5 | 52045179358 |
| vector | 1.0.0 | 15–19 | 0/5 | 0/5 | 0/5 | missing |
| Total | | | 19/29 | 19/29 | 19/29 | |

Null evidence means no matching artifact in the 178-entry clean inventory. Neither missing extension has a demonstrated failure here. Both local licence files matched the pinned upstream files byte for byte (pg_partman LICENSE.txt and vector LICENSE). All 29 have licence inputs. Ten lack a verified build output.

The normal workflow requires upstream verification and successful smoke before finalization (scripts/invoke-central-build.ps1 lines 96–97, 160, 293–297, 331). The offline replay checks existing output and run metadata. It does not execute Windows tests.

Run python3 test_manifest.py CLEAN ARTIFACTS RUNS ZIPS with the pinned checkout, GitHub Actions artifacts API pages as a JSON array, a workflow_runs response containing the four runs, and outer archives named ARTIFACT_ID.zip. Use the snapshot inventory for historical reproduction. Later matching artifacts require review and may change the result.
