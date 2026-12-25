# Single-Slot Final Manual Dispatch Order (45 Priority Slots)

> Verbatim from PR #592 `single-slot-order.csv` (`89260da2c2`) and cross-verified 45/45 against PR #603 `priority-actions-45.json` (`a18617601e`).
> All 45 slots remain `HOLD_UNSUPPLIED` until host originals (0/9), dot candidate/workflow HEADs, and Muse live approvals are supplied.

| seq | slot | PG | kind | planned_scope | provider_prereqs | NOTICE-83 | local_supply_special |
|---:|---|---|---|---|---|---|---|
| 1 | `pg_tle|17` | 17.12 | `BUILD_COMPARE` | `build-final-pg-tle-pg17-12-private-compare-v1` | - | YES | WINFLEX_LOCAL_INTAKE_PG_TLE, FINAL_TEN_ADAPTER_PORT |
| 2 | `rum|16` | 16.16 | `BUILD_COMPARE` | `build-final-rum-pg16-16-private-compare-v1` | - | - | RUM_EXACT_PATCH_STACK, FINAL_TEN_ADAPTER_PORT |
| 3 | `pg_tle|19` | 19.0 | `BUILD_COMPARE` | `build-final-pg-tle-pg19-0-private-compare-v1` | - | YES | WINFLEX_LOCAL_INTAKE_PG_TLE, FINAL_TEN_ADAPTER_PORT |
| 4 | `rum|19` | 19.0 | `BUILD_COMPARE` | `build-final-rum-pg19-0-private-compare-v1` | - | - | RUM_EXACT_PATCH_STACK, FINAL_TEN_ADAPTER_PORT |
| 5 | `pg_tle|15` | 15.20 | `BUILD_COMPARE` | `build-final-pg-tle-pg15-20-private-compare-v1` | - | YES | WINFLEX_LOCAL_INTAKE_PG_TLE, FINAL_TEN_ADAPTER_PORT |
| 6 | `pg_tle|16` | 16.16 | `BUILD_COMPARE` | `build-final-pg-tle-pg16-16-private-compare-v1` | - | YES | WINFLEX_LOCAL_INTAKE_PG_TLE, FINAL_TEN_ADAPTER_PORT |
| 7 | `pg_tle|18` | 18.7 | `BUILD_COMPARE` | `build-final-pg-tle-pg18-7-private-compare-v1` | - | YES | WINFLEX_LOCAL_INTAKE_PG_TLE, FINAL_TEN_ADAPTER_PORT |
| 8 | `rum|15` | 15.20 | `BUILD_COMPARE` | `build-final-rum-pg15-20-private-compare-v1` | - | - | RUM_EXACT_PATCH_STACK, FINAL_TEN_ADAPTER_PORT |
| 9 | `rum|17` | 17.12 | `BUILD_COMPARE` | `build-final-rum-pg17-12-private-compare-v1` | - | - | RUM_EXACT_PATCH_STACK, FINAL_TEN_ADAPTER_PORT |
| 10 | `rum|18` | 18.7 | `BUILD_COMPARE` | `build-final-rum-pg18-7-private-compare-v1` | - | - | RUM_EXACT_PATCH_STACK, FINAL_TEN_ADAPTER_PORT |
| 11 | `pg_cron|16` | 16.16 | `BUILD_COMPARE` | `build-final-pg-cron-pg16-16-private-compare-v1` | - | YES | CENTRAL_PROVIDER_BINDING |
| 12 | `pg_cron|15` | 15.20 | `BUILD_COMPARE` | `build-final-pg-cron-pg15-20-private-compare-v1` | - | YES | CENTRAL_PROVIDER_BINDING |
| 13 | `pg_cron|17` | 17.12 | `BUILD_COMPARE` | `build-final-pg-cron-pg17-12-private-compare-v1` | - | YES | CENTRAL_PROVIDER_BINDING |
| 14 | `pg_cron|18` | 18.7 | `BUILD_COMPARE` | `build-final-pg-cron-pg18-7-private-compare-v1` | - | YES | CENTRAL_PROVIDER_BINDING |
| 15 | `pg_partman|16` | 16.16 | `BUILD_COMPARE` | `build-final-pg-partman-pg16-16-private-compare-v1` | - | - | PARTMAN_SELECTED_ADAPTER_AND_BGWDLL, CENTRAL_PROVIDER_BINDING |
| 16 | `pg_partman|15` | 15.20 | `BUILD_COMPARE` | `build-final-pg-partman-pg15-20-private-compare-v1` | - | - | PARTMAN_SELECTED_ADAPTER_AND_BGWDLL, CENTRAL_PROVIDER_BINDING |
| 17 | `pg_partman|17` | 17.12 | `BUILD_COMPARE` | `build-final-pg-partman-pg17-12-private-compare-v1` | - | - | PARTMAN_SELECTED_ADAPTER_AND_BGWDLL, CENTRAL_PROVIDER_BINDING |
| 18 | `pg_partman|18` | 18.7 | `BUILD_COMPARE` | `build-final-pg-partman-pg18-7-private-compare-v1` | - | - | PARTMAN_SELECTED_ADAPTER_AND_BGWDLL, CENTRAL_PROVIDER_BINDING |
| 19 | `pg_partman|19` | 19.0 | `BUILD_COMPARE` | `build-final-pg-partman-pg19-0-private-compare-v1` | - | - | PARTMAN_SELECTED_ADAPTER_AND_BGWDLL, CENTRAL_PROVIDER_BINDING |
| 20 | `pgfr_record|16` | 16.16 | `BUILD_COMPARE` | `build-final-pgfr-record-pg16-16-private-compare-v1` | pg_cron|16 | - | CENTRAL_PROVIDER_BINDING, CONSUMER_OWN_RUNTIME_BRIDGE, SDK_SELECTED_MEMBER_EDGE |
| 21 | `pgfr_record|15` | 15.20 | `BUILD_COMPARE` | `build-final-pgfr-record-pg15-20-private-compare-v1` | pg_cron|15 | - | CENTRAL_PROVIDER_BINDING, CONSUMER_OWN_RUNTIME_BRIDGE, SDK_SELECTED_MEMBER_EDGE |
| 22 | `pgfr_record|17` | 17.12 | `BUILD_COMPARE` | `build-final-pgfr-record-pg17-12-private-compare-v1` | pg_cron|17 | - | CENTRAL_PROVIDER_BINDING, CONSUMER_OWN_RUNTIME_BRIDGE, SDK_SELECTED_MEMBER_EDGE |
| 23 | `pgfr_record|18` | 18.7 | `BUILD_COMPARE` | `build-final-pgfr-record-pg18-7-private-compare-v1` | pg_cron|18 | - | CENTRAL_PROVIDER_BINDING, CONSUMER_OWN_RUNTIME_BRIDGE, SDK_SELECTED_MEMBER_EDGE |
| 24 | `roaringbitmap|16` | 16.16 | `BUILD_COMPARE` | `build-final-roaringbitmap-pg16-16-private-compare-v1` | - | YES | ROARING_ACTUAL_LOADED_DLL_WITNESS, NO_RAW_CAPTURE |
| 25 | `roaringbitmap|15` | 15.20 | `BUILD_COMPARE` | `build-final-roaringbitmap-pg15-20-private-compare-v1` | - | YES | ROARING_ACTUAL_LOADED_DLL_WITNESS, NO_RAW_CAPTURE |
| 26 | `roaringbitmap|17` | 17.12 | `BUILD_COMPARE` | `build-final-roaringbitmap-pg17-12-private-compare-v1` | - | YES | ROARING_ACTUAL_LOADED_DLL_WITNESS, NO_RAW_CAPTURE |
| 27 | `roaringbitmap|18` | 18.7 | `BUILD_COMPARE` | `build-final-roaringbitmap-pg18-7-private-compare-v1` | - | YES | ROARING_ACTUAL_LOADED_DLL_WITNESS, NO_RAW_CAPTURE |
| 28 | `roaringbitmap|19` | 19.0 | `BUILD_COMPARE` | `build-final-roaringbitmap-pg19-0-private-compare-v1` | - | YES | ROARING_ACTUAL_LOADED_DLL_WITNESS, NO_RAW_CAPTURE |
| 29 | `http|16` | 16.16 | `BUILD_COMPARE` | `build-final-http-pg16-16-private-compare-v1` | - | YES | HTTP_CURL_LOCAL_SOURCE_INTAKE, HTTP_NO_TLS_EXTERNAL |
| 30 | `http|15` | 15.20 | `BUILD_COMPARE` | `build-final-http-pg15-20-private-compare-v1` | - | YES | HTTP_CURL_LOCAL_SOURCE_INTAKE, HTTP_NO_TLS_EXTERNAL |
| 31 | `http|17` | 17.12 | `BUILD_COMPARE` | `build-final-http-pg17-12-private-compare-v1` | - | YES | HTTP_CURL_LOCAL_SOURCE_INTAKE, HTTP_NO_TLS_EXTERNAL |
| 32 | `http|18` | 18.7 | `BUILD_COMPARE` | `build-final-http-pg18-7-private-compare-v1` | - | YES | HTTP_CURL_LOCAL_SOURCE_INTAKE, HTTP_NO_TLS_EXTERNAL |
| 33 | `http|19` | 19.0 | `BUILD_COMPARE` | `build-final-http-pg19-0-private-compare-v1` | - | YES | HTTP_CURL_LOCAL_SOURCE_INTAKE, HTTP_NO_TLS_EXTERNAL |
| 34 | `pg_hint_plan|17` | 17.12 | `BUILD_COMPARE` | `build-final-pg-hint-plan-pg17-12-private-compare-v1` | - | YES | HINT_WIN_FLEX_LOCAL_INTAKE_NOT_PG_TLE_ROUTE |
| 35 | `pg_hint_plan|18` | 18.7 | `BUILD_COMPARE` | `build-final-pg-hint-plan-pg18-7-private-compare-v1` | - | YES | HINT_WIN_FLEX_LOCAL_INTAKE_NOT_PG_TLE_ROUTE |
| 36 | `pg_hint_plan|19` | 19.0 | `BUILD_COMPARE` | `build-final-pg-hint-plan-pg19-0-private-compare-v1` | - | YES | HINT_WIN_FLEX_LOCAL_INTAKE_NOT_PG_TLE_ROUTE |
| 37 | `pg_bigm|15` | 15.20 | `BUILD_COMPARE` | `build-final-pg-bigm-pg15-20-private-compare-v1` | - | - | BIGM_PG_INIT_DEF |
| 38 | `pgfr_analyze|16` | 16.16 | `BRIDGE_WITNESS` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | pg_cron|16, pgfr_record|16 | - | CONSUMER_OWN_RUNTIME_BRIDGE, SDK_SELECTED_MEMBER_EDGE |
| 39 | `pgfr_analyze|15` | 15.20 | `BRIDGE_WITNESS` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` | pg_cron|15, pgfr_record|15 | - | CONSUMER_OWN_RUNTIME_BRIDGE, SDK_SELECTED_MEMBER_EDGE |
| 40 | `pgfr_analyze|17` | 17.12 | `BRIDGE_WITNESS` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` | pg_cron|17, pgfr_record|17 | - | CONSUMER_OWN_RUNTIME_BRIDGE, SDK_SELECTED_MEMBER_EDGE |
| 41 | `pgfr_analyze|18` | 18.7 | `BRIDGE_WITNESS` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` | pg_cron|18, pgfr_record|18 | - | CONSUMER_OWN_RUNTIME_BRIDGE, SDK_SELECTED_MEMBER_EDGE |
| 42 | `timeseries|16` | 16.16 | `BRIDGE_WITNESS` | `witness-final-timeseries-pg16-16-dependency-bridge-v1` | pg_cron|16, pg_partman|16 | - | CONSUMER_OWN_RUNTIME_BRIDGE, TIMESERIES_POLICY_A |
| 43 | `timeseries|15` | 15.20 | `BRIDGE_WITNESS` | `witness-final-timeseries-pg15-20-dependency-bridge-v1` | pg_cron|15, pg_partman|15 | - | CONSUMER_OWN_RUNTIME_BRIDGE, TIMESERIES_POLICY_A |
| 44 | `timeseries|17` | 17.12 | `BRIDGE_WITNESS` | `witness-final-timeseries-pg17-12-dependency-bridge-v1` | pg_cron|17, pg_partman|17 | - | CONSUMER_OWN_RUNTIME_BRIDGE, TIMESERIES_POLICY_A |
| 45 | `timeseries|18` | 18.7 | `BRIDGE_WITNESS` | `witness-final-timeseries-pg18-7-dependency-bridge-v1` | pg_cron|18, pg_partman|18 | - | CONSUMER_OWN_RUNTIME_BRIDGE, TIMESERIES_POLICY_A |
