# Final integration order simulation v3

Muse · 2026-12-27 · offline only. Run `python3 docs/integration-v3/test_offline.py`.

Start with #1310 at e8317224e21b1e05b795744676dbff30efc54e30. Remove 28 ordinary and five plpgsql_check successes from 296. Keep #1202 keys and requirements. Array position gives one possible review order. Independent slots can proceed concurrently. Seeing a provider earlier in the list proves ordering only.

The production resume adds 161 distinct slots. Five plpgsql_check reruns overlap the baseline. Run IDs were matched to nonexpired build-clean-candidate artifact names and the resume validator results through 01b8be6266b5054ec5f5f695828309f8c1e22beb. Production is 194/296. No dispatch, binding or inclusion is authorized by this simulation.

| In order | Produced since baseline | Missing | Next step |
|---|---:|---:|---|
| Ordinary |152|0|Review existing outputs, adoption now 180/180. Skip rebuilds.|
| Other #1207 |0|11|Rehearse pg_partman PG15–19 first for downstream use, then pg_bigm PG15 only and rum PG15–19. No fresh success assumed.|
| NOTICE |9|74|Prioritize pg_cron PG15–18. All 83 need same-output receipt, consumed recipe and upstream proof (#1314). Retain nine outputs for review. pg_tle PG15/16/18/19 also need SDK lock reconciliation after run 52045134238.|
| q3c |0|5|#1318 supersedes v2 paper pass. Reconcile source controls and prove source ZIP matches DLL, PG15 first.|
| Bridge |0|12|#1315/#1316 require originals and runtime smoke. PG15–18 record needs cron and SDK, timeseries needs cron and partman, then analyze needs record, cron and SDK. Match majors throughout.|

For the original 263, 163 next steps can be simulated now (152 output reviews and 11 producer rehearsals). 100 have holds including nine produced NOTICE rows. Filtering out all produced slots leaves 11 executable in rehearsal and 91 blocked among 102 missing. The 83 NOTICE, eight SDK and 20 provider requirements overlap slot counts. No formal readiness follows from a simulation pass.
