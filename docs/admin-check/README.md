# Read-only administrator check · 2026-12-27 JST

#1090 migration inputs remain ready 2/2. Keep the #1101 administrator check open and execution on HOLD. Owner 0/1, frozen 095ebfc6 unchanged.

| Repository | Environments | Repository secrets / variables | Environment secrets / variables |
| --- | ---: | ---: | ---: |
| build | 5 | 1 / 2 | 5 / 2 |
| catalog | 2 | 1 / 3 | 0 / 0 |

The Actions inventory counts names by scope. All seven environment inventories were readable. No values recorded.

GitHub API GET results for pgextwin, using the current credential

- All five organization Actions reads returned HTTP 403. These cover permissions, workflow defaults, allowed actions, variable names and secret names.
- Organization installations listed 10 apps, all in selected mode. Each check.json app entry pairs the selection mode with the HTTP status from GET /user/installations/{id}/repositories. All 10 returned 403. All 60 app-to-target assignments remain unknown across build, catalog and four staging repositories.

An administrator must verify organization policies, name visibility and each app assignment against the current repository IDs before cutover. A 403 gives no evidence of absence. Run python3 test_offline.py here to check the snapshot.
