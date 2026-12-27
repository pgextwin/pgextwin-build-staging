# Remaining production order at the 33-slot baseline

Muse · 2026-12-27 · read-only audit. No authorization or workflow change.
Run `python3 docs/remaining-production-order/test_offline.py` from the repository root.
The manifest lists every extension and major once. Stage numbers describe one possible order, with independent work free to proceed concurrently. Existing holds still apply.

| Stage | Group | Pending | Direct input and outstanding evidence |
|---|---|---:|---|
| 0 | Already produced | 0 | 28 ordinary and 5 plpgsql_check excluded by clean run ID. #1188 judgment inputs 5/5, #651 CLI comparison and judgment 0/5. Reproduction adds no new slot. |
| 1 | Ordinary | 152 | #1191 covers 180 including 28 baseline successes. Reuse existing batches. Review pllua PG16 adapter pin and pg_hint_plan PG15/16 core supply. |
| 2 | NOTICE | 83 | #1084 targets 83/83, #1195 closure 0/83. Same-output producer, recipe and license joins missing. Prioritize pg_cron PG15–18 for bridge consumers. |
| 2 | Other comparison slots | 11 | #1207 rum and pg_partman PG15–19 plus pg_bigm PG15. All listed recipe blobs match clean. Prioritize pg_partman PG15–18. Restrict pg_bigm to PG15 to avoid four repeats. |
| 2 | q3c | 5 | #1207 PG15–19 with expected ZIP, sidecar and SPDX. PG15 first per #1299. Upstream pin matches but three files differ, listed in changedSince1207. Reconcile roster, NOTICE and corresponding source against actual DLL before relying on old inputs. |
| 3 | Priority bridge | 8 | pgfr_record needs same-major cron and SDK. timeseries needs cron and partman. PG15–18. |
| 4 | Priority bridge | 4 | pgfr_analyze needs same-major record, cron and SDK. PG15–18. |

152 + 83 + 11 + 5 + 8 + 4 = 263. Non-ordinary pending is 111.
#1082 and #1202 agree on 20 provider and 8 SDK edges. #1194 covers all 12 consumers but found 11 mismatches and missing originals for record PG16. No real producer proof established there. #1294 documents runtime inputs. All three clean smoke scripts still throw DEPENDENCY_RUNTIME_HOLD. Require actual matching originals and runtime verification before relying on these candidates.

## Overlap and scope

No independent six-extension 29-slot supplement mapping was established. The identifiable #721/#809 comparison roster has seven names. Its 18 NOTICE rows are pg_tle, http and roaringbitmap PG15–19 plus pg_hint_plan PG17–19. The other 11 are above. All 29 historical comparisons report DLL differences. Do not promote them to production or silently substitute this roster for a six-extension list.

#1296 supplies 15 candidate rows across partitions. WinFlex covers pg_tle 5 and pg_hint_plan 3, core covers pg_hint_plan 2, curl covers http 5. Actual same-run use and output evidence are separate. Clean workflow uses pg_majors for selection.

## Snapshot method

Joined public clean 01b8be62 extension manifests to #1216 and #1202 by extension and major, checked #1191, #1084, #1194, #1207 and #1082 membership, and overlaid #809 and #1296. Clean run 52034929195 supplies Wave0. Six successful ordinary runs have 28 matching artifact digests and recorded sidecar, metadata and SBOM passes. Later artifact appearances alone do not change this baseline. Offline checks validate the snapshot without re-fetching producers or rerunning builds.
