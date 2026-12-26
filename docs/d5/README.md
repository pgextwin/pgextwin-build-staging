# Can analyze and timeseries share providers?

Both tools require the same pg_cron 1.6.8 build on each PostgreSQL major. Both remain blocked. The historical builds they specify use different commits and recipes from the frozen plan. No version disagreement between the tools was found.

**Owner decision pending.** Keep both chains on hold under the frozen requirements, or authorize a separate review of changing the fixed run and artifact pairs for rows 38–45 to accept producers built from the frozen recipes. Any replacement, test or build needs separate authority.

| PostgreSQL | record row | analyze row | timeseries row | shared cron run / artifact |
|---|---:|---:|---:|---|
| 15.20 | 21 | 39 | 43 | 51829857526 / 17865446994 |
| 16.16 | 20 | 38 | 42 | 51828331539 / 17865103136 |
| 17.12 | 22 | 40 | 44 | 51830025571 / 17865559094 |
| 18.7 | 23 | 41 | 45 | 51830167802 / 17865402497 |

D5 report 1/1. Checked 4/4 majors and 20/20 requirements. All 16 fixed requirements across eight rows fail the frozen commit and recipe checks. They cover 12 distinct builds because cron is shared. Analyze also needs pgfr_record 2.32.1 and timeseries needs pg_partman 5.5.1.

The four record rows allow an unpinned cron pair. Three have mismatched producers. For row 20, run 51957702269 and artifact 17916195161 match the frozen recipe but lack the original frame, approval and independent approval hash. That pair cannot satisfy rows 38 or 42. Priority evidence stays 0/12, production 5/296 and owner approval 1/1.

Muse compared #1194 with #1107 dependency links, frozen effective recipes, extension manifests and the analyze-runtime, record16-runtime and timeseries-inputs pair tables at 095ebfc6. Observations come from #1194. No live builds or original bytes were verified. Run `python3 test_offline.py` here to check the snapshot.
