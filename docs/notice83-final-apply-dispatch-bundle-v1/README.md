# NOTICE 83-Slot Final Apply & Dispatch Input Bundle (#885 + #886 Unified)

- **Integrated Sources**:
  - PR `#885` (`rehearsal/notice-retained-components-83`, HEAD `8a696bd6f7c0a60f85e5b853e516b21581326828`): NOTICE component 受入 **5/83 → 83/83（+78）**（`unchanged`: 5, `crlf_only`: 38, `readme_only`: 10, `both`: 30）
  - PR `#886` (`rehearsal/notice83-dispatch-static-fields-supplement-v1`, HEAD `b9a4a0dbf395bb06f12e1809bc500e4fe7a2ec1b`): NOTICE-83 静的 dispatch 項目 **83/83**（`planned_scope`, `source_intake_mode`, `sdkUrl`, `needsWinflex`=8, `needsCurl`=5, `adapterExternalFetchKind`=15）
  - Baseline PR `#883` (`a5b7c6b2aa753e0600f21b7bf1d44b75b058ebcf`): live `3525b403` `effective_recipe_sha256` & 83/83 native pair SHA-256（`#885` `nativeSha256` と **83/83 一致**）
- **Target Live Candidate**: `pgextwin/private-prep@candidate/final-296-v1` HEAD `3525b403ee04f0a4150b42670fbd0a0f23b75715`
- **Totals**: **83/83 READY**（component 受入 `83/83`・静的 dispatch 入力 `83/83`・不足 `0`・重複 `0`；正式 NOTICE `0/83`・正式結合 `0/296` 維持）

## 83-Slot Final Apply & Dispatch Table

| # | Slot | PG | Component Cat (`#885`) | Component ZIP SHA-256 (`#885`) | Route Tier (`#886`) | Extra Flags | `planned_scope` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `h3|15` | `15.20` | `both` | `4e05e69f4238...` | `notice_61` | `h3-core-cmake-fetchcontent` | `build-final-h3-pg15-20-private-compare-v1` |
| 2 | `h3|16` | `16.16` | `both` | `86f8ff0e50fc...` | `notice_61` | `h3-core-cmake-fetchcontent` | `build-final-h3-pg16-16-private-compare-v1` |
| 3 | `h3|17` | `17.12` | `both` | `2aee0fed0da7...` | `notice_61` | `h3-core-cmake-fetchcontent` | `build-final-h3-pg17-12-private-compare-v1` |
| 4 | `h3|18` | `18.7` | `both` | `a2f417c49c78...` | `notice_61` | `h3-core-cmake-fetchcontent` | `build-final-h3-pg18-7-private-compare-v1` |
| 5 | `h3|19` | `19.0` | `both` | `0d49ab8d58c7...` | `notice_61` | `h3-core-cmake-fetchcontent` | `build-final-h3-pg19-0-private-compare-v1` |
| 6 | `http|15` | `15.20` | `both` | `3b4e52a46135...` | `priority_45` | `curl` | `build-final-http-pg15-20-private-compare-v1` |
| 7 | `http|16` | `16.16` | `both` | `54e9dce3beb9...` | `priority_45` | `curl` | `build-final-http-pg16-16-private-compare-v1` |
| 8 | `http|17` | `17.12` | `both` | `73492c73f107...` | `priority_45` | `curl` | `build-final-http-pg17-12-private-compare-v1` |
| 9 | `http|18` | `18.7` | `both` | `d2249dbeb040...` | `priority_45` | `curl` | `build-final-http-pg18-7-private-compare-v1` |
| 10 | `http|19` | `19.0` | `both` | `5a04576b4fa5...` | `priority_45` | `curl` | `build-final-http-pg19-0-private-compare-v1` |
| 11 | `hypopg|15` | `15.20` | `both` | `2fc68eb73e21...` | `notice_61` | `-` | `build-final-hypopg-pg15-20-private-compare-v1` |
| 12 | `hypopg|16` | `16.16` | `both` | `bb45f8a72956...` | `notice_61` | `-` | `build-final-hypopg-pg16-16-private-compare-v1` |
| 13 | `hypopg|17` | `17.12` | `both` | `8e5a39c2fcbd...` | `notice_61` | `-` | `build-final-hypopg-pg17-12-private-compare-v1` |
| 14 | `hypopg|18` | `18.7` | `both` | `9eae171a79da...` | `notice_61` | `-` | `build-final-hypopg-pg18-7-private-compare-v1` |
| 15 | `hypopg|19` | `19.0` | `both` | `4978a2d2778e...` | `notice_61` | `-` | `build-final-hypopg-pg19-0-private-compare-v1` |
| 16 | `odbc_fdw|15` | `15.20` | `crlf_only` | `48ebe70f0366...` | `notice_61` | `-` | `build-final-odbc-fdw-pg15-20-private-compare-v1` |
| 17 | `odbc_fdw|16` | `16.16` | `crlf_only` | `2a919b85193a...` | `notice_61` | `-` | `build-final-odbc-fdw-pg16-16-private-compare-v1` |
| 18 | `odbc_fdw|17` | `17.12` | `crlf_only` | `b9e23665f143...` | `notice_61` | `-` | `build-final-odbc-fdw-pg17-12-private-compare-v1` |
| 19 | `odbc_fdw|18` | `18.7` | `crlf_only` | `fcb1a5abc97f...` | `notice_61` | `-` | `build-final-odbc-fdw-pg18-7-private-compare-v1` |
| 20 | `odbc_fdw|19` | `19.0` | `crlf_only` | `73b965d22a5e...` | `notice_61` | `-` | `build-final-odbc-fdw-pg19-0-private-compare-v1` |
| 21 | `orafce|15` | `15.20` | `crlf_only` | `772385c97ffd...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-orafce-pg15-20-private-compare-v1` |
| 22 | `orafce|16` | `16.16` | `crlf_only` | `1b0e557f170c...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-orafce-pg16-16-private-compare-v1` |
| 23 | `orafce|17` | `17.12` | `crlf_only` | `cd405d12c7fe...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-orafce-pg17-12-private-compare-v1` |
| 24 | `orafce|18` | `18.7` | `crlf_only` | `709ba4c0c103...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-orafce-pg18-7-private-compare-v1` |
| 25 | `orafce|19` | `19.0` | `crlf_only` | `6ccd4922806d...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-orafce-pg19-0-private-compare-v1` |
| 26 | `pg_cron|15` | `15.20` | `crlf_only` | `4ad901deea5d...` | `priority_45` | `-` | `build-final-pg-cron-pg15-20-private-compare-v1` |
| 27 | `pg_cron|16` | `16.16` | `crlf_only` | `e6fece585696...` | `priority_45` | `-` | `build-final-pg-cron-pg16-16-private-compare-v1` |
| 28 | `pg_cron|17` | `17.12` | `crlf_only` | `8399b1cefecc...` | `priority_45` | `-` | `build-final-pg-cron-pg17-12-private-compare-v1` |
| 29 | `pg_cron|18` | `18.7` | `crlf_only` | `e5c3db955794...` | `priority_45` | `-` | `build-final-pg-cron-pg18-7-private-compare-v1` |
| 30 | `pg_cron|19` | `19.0` | `crlf_only` | `bebc5fbe1f11...` | `notice_61` | `-` | `build-final-pg-cron-pg19-0-private-compare-v1` |
| 31 | `pg_hint_plan|17` | `17.12` | `crlf_only` | `90524688e8b0...` | `priority_45` | `winflex` | `build-final-pg-hint-plan-pg17-12-private-compare-v1` |
| 32 | `pg_hint_plan|18` | `18.7` | `crlf_only` | `e60e7916b58b...` | `priority_45` | `winflex` | `build-final-pg-hint-plan-pg18-7-private-compare-v1` |
| 33 | `pg_hint_plan|19` | `19.0` | `crlf_only` | `b14d92ffc92b...` | `priority_45` | `winflex` | `build-final-pg-hint-plan-pg19-0-private-compare-v1` |
| 34 | `pg_show_plans|15` | `15.20` | `crlf_only` | `9236a96a4e00...` | `notice_61` | `-` | `build-final-pg-show-plans-pg15-20-private-compare-v1` |
| 35 | `pg_show_plans|16` | `16.16` | `crlf_only` | `e4eea6972afc...` | `notice_61` | `-` | `build-final-pg-show-plans-pg16-16-private-compare-v1` |
| 36 | `pg_show_plans|17` | `17.12` | `crlf_only` | `a9ee16490d9c...` | `notice_61` | `-` | `build-final-pg-show-plans-pg17-12-private-compare-v1` |
| 37 | `pg_show_plans|18` | `18.7` | `crlf_only` | `ea73fc331f03...` | `notice_61` | `-` | `build-final-pg-show-plans-pg18-7-private-compare-v1` |
| 38 | `pg_show_plans|19` | `19.0` | `crlf_only` | `55a56fafa29f...` | `notice_61` | `-` | `build-final-pg-show-plans-pg19-0-private-compare-v1` |
| 39 | `pg_squeeze|15` | `15.20` | `crlf_only` | `573c32bdd03b...` | `notice_61` | `-` | `build-final-pg-squeeze-pg15-20-private-compare-v1` |
| 40 | `pg_squeeze|16` | `16.16` | `crlf_only` | `64dd29438754...` | `notice_61` | `-` | `build-final-pg-squeeze-pg16-16-private-compare-v1` |
| 41 | `pg_squeeze|17` | `17.12` | `crlf_only` | `22f9898d6bba...` | `notice_61` | `-` | `build-final-pg-squeeze-pg17-12-private-compare-v1` |
| 42 | `pg_squeeze|18` | `18.7` | `crlf_only` | `2e5f81ea67d0...` | `notice_61` | `-` | `build-final-pg-squeeze-pg18-7-private-compare-v1` |
| 43 | `pg_squeeze|19` | `19.0` | `crlf_only` | `1d326a7a9e4f...` | `notice_61` | `-` | `build-final-pg-squeeze-pg19-0-private-compare-v1` |
| 44 | `pg_stat_monitor|15` | `15.20` | `crlf_only` | `ded195ff0adf...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-pg-stat-monitor-pg15-20-private-compare-v1` |
| 45 | `pg_stat_monitor|16` | `16.16` | `crlf_only` | `c791df6cdcd1...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-pg-stat-monitor-pg16-16-private-compare-v1` |
| 46 | `pg_stat_monitor|17` | `17.12` | `crlf_only` | `929ae84487eb...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-pg-stat-monitor-pg17-12-private-compare-v1` |
| 47 | `pg_stat_monitor|18` | `18.7` | `crlf_only` | `d3f4712cd5b3...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-pg-stat-monitor-pg18-7-private-compare-v1` |
| 48 | `pg_stat_monitor|19` | `19.0` | `crlf_only` | `b99a82f213fa...` | `notice_61` | `meson-ninja-pypi-wheels` | `build-final-pg-stat-monitor-pg19-0-private-compare-v1` |
| 49 | `pg_tle|15` | `15.20` | `both` | `089a3c1e64ed...` | `priority_45` | `winflex` | `build-final-pg-tle-pg15-20-private-compare-v1` |
| 50 | `pg_tle|16` | `16.16` | `both` | `2b9f609603ae...` | `priority_45` | `winflex` | `build-final-pg-tle-pg16-16-private-compare-v1` |
| 51 | `pg_tle|17` | `17.12` | `both` | `1cc35d8b202f...` | `priority_45` | `winflex` | `build-final-pg-tle-pg17-12-private-compare-v1` |
| 52 | `pg_tle|18` | `18.7` | `both` | `5bf2fb0e0df1...` | `priority_45` | `winflex` | `build-final-pg-tle-pg18-7-private-compare-v1` |
| 53 | `pg_tle|19` | `19.0` | `both` | `b454409c7635...` | `priority_45` | `winflex` | `build-final-pg-tle-pg19-0-private-compare-v1` |
| 54 | `pglogical|15` | `15.20` | `readme_only` | `1b315e9a1794...` | `notice_61` | `-` | `build-final-pglogical-pg15-20-private-compare-v1` |
| 55 | `pglogical|16` | `16.16` | `readme_only` | `94b2f78a48f3...` | `notice_61` | `-` | `build-final-pglogical-pg16-16-private-compare-v1` |
| 56 | `pglogical|17` | `17.12` | `readme_only` | `b9f949611f65...` | `notice_61` | `-` | `build-final-pglogical-pg17-12-private-compare-v1` |
| 57 | `pglogical|18` | `18.7` | `readme_only` | `62d30a4f80a6...` | `notice_61` | `-` | `build-final-pglogical-pg18-7-private-compare-v1` |
| 58 | `pglogical|19` | `19.0` | `readme_only` | `58cee8037eae...` | `notice_61` | `-` | `build-final-pglogical-pg19-0-private-compare-v1` |
| 59 | `pgmq|15` | `15.20` | `readme_only` | `85920ef51a57...` | `notice_61` | `-` | `build-final-pgmq-pg15-20-private-compare-v1` |
| 60 | `pgmq|16` | `16.16` | `readme_only` | `74d1200719bb...` | `notice_61` | `-` | `build-final-pgmq-pg16-16-private-compare-v1` |
| 61 | `pgmq|17` | `17.12` | `readme_only` | `cf8b780b31bf...` | `notice_61` | `-` | `build-final-pgmq-pg17-12-private-compare-v1` |
| 62 | `pgmq|18` | `18.7` | `readme_only` | `620b74fe15c6...` | `notice_61` | `-` | `build-final-pgmq-pg18-7-private-compare-v1` |
| 63 | `pgmq|19` | `19.0` | `readme_only` | `2882037d3ca4...` | `notice_61` | `-` | `build-final-pgmq-pg19-0-private-compare-v1` |
| 64 | `pgq|15` | `15.20` | `both` | `4089b36e855d...` | `notice_61` | `-` | `build-final-pgq-pg15-20-private-compare-v1` |
| 65 | `pgq|16` | `16.16` | `both` | `06c413c30808...` | `notice_61` | `-` | `build-final-pgq-pg16-16-private-compare-v1` |
| 66 | `pgq|17` | `17.12` | `both` | `7e84f07b538a...` | `notice_61` | `-` | `build-final-pgq-pg17-12-private-compare-v1` |
| 67 | `pgq|18` | `18.7` | `both` | `6b0dd804a64a...` | `notice_61` | `-` | `build-final-pgq-pg18-7-private-compare-v1` |
| 68 | `pgq|19` | `19.0` | `both` | `25a5f2afcf4a...` | `notice_61` | `-` | `build-final-pgq-pg19-0-private-compare-v1` |
| 69 | `pldebugger|15` | `15.20` | `unchanged` | `c8293ebb5ed3...` | `notice_61` | `-` | `build-final-pldebugger-pg15-20-private-compare-v1` |
| 70 | `pldebugger|16` | `16.16` | `unchanged` | `dcaaf55fc2b9...` | `notice_61` | `-` | `build-final-pldebugger-pg16-16-private-compare-v1` |
| 71 | `pldebugger|17` | `17.12` | `unchanged` | `9077652f118c...` | `notice_61` | `-` | `build-final-pldebugger-pg17-12-private-compare-v1` |
| 72 | `pldebugger|18` | `18.7` | `unchanged` | `0c49f6fe7d17...` | `notice_61` | `-` | `build-final-pldebugger-pg18-7-private-compare-v1` |
| 73 | `pldebugger|19` | `19.0` | `unchanged` | `f3c911a57054...` | `notice_61` | `-` | `build-final-pldebugger-pg19-0-private-compare-v1` |
| 74 | `roaringbitmap|15` | `15.20` | `both` | `1491cfd650a5...` | `priority_45` | `-` | `build-final-roaringbitmap-pg15-20-private-compare-v1` |
| 75 | `roaringbitmap|16` | `16.16` | `both` | `857fc358fa1b...` | `priority_45` | `-` | `build-final-roaringbitmap-pg16-16-private-compare-v1` |
| 76 | `roaringbitmap|17` | `17.12` | `both` | `f649908621b1...` | `priority_45` | `-` | `build-final-roaringbitmap-pg17-12-private-compare-v1` |
| 77 | `roaringbitmap|18` | `18.7` | `both` | `4cb340c69c07...` | `priority_45` | `-` | `build-final-roaringbitmap-pg18-7-private-compare-v1` |
| 78 | `roaringbitmap|19` | `19.0` | `both` | `066c1b4c9af3...` | `priority_45` | `-` | `build-final-roaringbitmap-pg19-0-private-compare-v1` |
| 79 | `set_user|15` | `15.20` | `crlf_only` | `c584410e7851...` | `notice_61` | `-` | `build-final-set-user-pg15-20-private-compare-v1` |
| 80 | `set_user|16` | `16.16` | `crlf_only` | `6b54ae8abac8...` | `notice_61` | `-` | `build-final-set-user-pg16-16-private-compare-v1` |
| 81 | `set_user|17` | `17.12` | `crlf_only` | `87456c341308...` | `notice_61` | `-` | `build-final-set-user-pg17-12-private-compare-v1` |
| 82 | `set_user|18` | `18.7` | `crlf_only` | `85ba3b72b961...` | `notice_61` | `-` | `build-final-set-user-pg18-7-private-compare-v1` |
| 83 | `set_user|19` | `19.0` | `crlf_only` | `5a04328ce158...` | `notice_61` | `-` | `build-final-set-user-pg19-0-private-compare-v1` |

## Offline Check

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/notice83-final-apply-dispatch-bundle-v1/test_notice83_final_apply_dispatch.py
```
