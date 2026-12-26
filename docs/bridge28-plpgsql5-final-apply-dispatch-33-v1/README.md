# Bridge 28 Edges + plpgsql_check 5 Slots Final Apply & Dispatch Input (33/33 READY, Reference-Closed)

- **Totals**: **bridge `28/28` READY** + **`plpgsql_check` `5/5` READY** = **計 `33/33` READY（+33件分）**（重複 0・不足 0）
- **Reference-Closed Design**: Overlapping full payloads in `#876`, `#880`, `#881`, and `#883` are **not recreated**; every item closes by verified PR number, 40-char HEAD SHA, path, and file SHA-256.
- **Governance**: formal bridge `0/28`・formal `plpgsql_check` `0/5`・formal binding `0/296` maintained; no formal inclusion, publication, signing, merge, or dispatch execution.

## Referenced Source PRs

| PR | HEAD | Role |
| ---: | --- | --- |
| `#881` | `7e1504b23dcc0bfe88fb2a0ae3589b850ac3d724` | Bridge 28 edges (`edges-28.jsonl`) + 24 operations (`operations-24.json`) |
| `#876` | `686864865c37cd9456198760016f644fa27f061b` | Historical 24-dispatch / 28-edge bridge evidence ledger |
| `#880` | `ea34571c3f4ecb3c82eb1cb692f78d28a1a61da7` | `plpgsql_check` final 5-slot direct dispatch inputs v3 (`3525b403`) |
| `#883` | `a5b7c6b2aa753e0600f21b7bf1d44b75b058ebcf` | NOTICE-83 + `plpgsql_check`-5 unified 88-slot cross-reference |

## 33-Item Direct Apply & Dispatch Index

| # | Cohort | Item ID | Slot | Mode | Dispatch Row | Scope | Primary Ref |
| ---: | --- | --- | --- | --- | --- | --- | ---: |
| 1 | `BRIDGE_28` | `pgfr_record|15<-provider:pg_cron|15` | `pgfr_record|15` | `runtime_witness` | `true` | `witness-final-pgfr-record-pg15-20-bounded-v1` | `#881` |
| 2 | `BRIDGE_28` | `pgfr_record|15<-sdk:15` | `pgfr_record|15` | `runtime_witness` | `false` | `witness-final-pgfr-record-pg15-20-bounded-v1` | `#881` |
| 3 | `BRIDGE_28` | `pgfr_record|16<-provider:pg_cron|16` | `pgfr_record|16` | `runtime_witness` | `true` | `witness-final-pgfr-record-pg16-16-bounded-v1` | `#881` |
| 4 | `BRIDGE_28` | `pgfr_record|16<-sdk:16` | `pgfr_record|16` | `runtime_witness` | `false` | `witness-final-pgfr-record-pg16-16-bounded-v1` | `#881` |
| 5 | `BRIDGE_28` | `pgfr_record|17<-provider:pg_cron|17` | `pgfr_record|17` | `runtime_witness` | `true` | `witness-final-pgfr-record-pg17-12-bounded-v1` | `#881` |
| 6 | `BRIDGE_28` | `pgfr_record|17<-sdk:17` | `pgfr_record|17` | `runtime_witness` | `false` | `witness-final-pgfr-record-pg17-12-bounded-v1` | `#881` |
| 7 | `BRIDGE_28` | `pgfr_record|18<-provider:pg_cron|18` | `pgfr_record|18` | `runtime_witness` | `true` | `witness-final-pgfr-record-pg18-7-bounded-v1` | `#881` |
| 8 | `BRIDGE_28` | `pgfr_record|18<-sdk:18` | `pgfr_record|18` | `runtime_witness` | `false` | `witness-final-pgfr-record-pg18-7-bounded-v1` | `#881` |
| 9 | `BRIDGE_28` | `pgfr_analyze|15<-provider:pg_cron|15` | `pgfr_analyze|15` | `runtime_witness` | `true` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` | `#881` |
| 10 | `BRIDGE_28` | `pgfr_analyze|15<-provider:pgfr_record|15` | `pgfr_analyze|15` | `runtime_witness` | `false` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` | `#881` |
| 11 | `BRIDGE_28` | `pgfr_analyze|15<-sdk:15` | `pgfr_analyze|15` | `runtime_witness` | `false` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` | `#881` |
| 12 | `BRIDGE_28` | `pgfr_analyze|16<-provider:pg_cron|16` | `pgfr_analyze|16` | `runtime_witness` | `true` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | `#881` |
| 13 | `BRIDGE_28` | `pgfr_analyze|16<-provider:pgfr_record|16` | `pgfr_analyze|16` | `runtime_witness` | `false` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | `#881` |
| 14 | `BRIDGE_28` | `pgfr_analyze|16<-sdk:16` | `pgfr_analyze|16` | `runtime_witness` | `false` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | `#881` |
| 15 | `BRIDGE_28` | `pgfr_analyze|17<-provider:pg_cron|17` | `pgfr_analyze|17` | `runtime_witness` | `true` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` | `#881` |
| 16 | `BRIDGE_28` | `pgfr_analyze|17<-provider:pgfr_record|17` | `pgfr_analyze|17` | `runtime_witness` | `false` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` | `#881` |
| 17 | `BRIDGE_28` | `pgfr_analyze|17<-sdk:17` | `pgfr_analyze|17` | `runtime_witness` | `false` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` | `#881` |
| 18 | `BRIDGE_28` | `pgfr_analyze|18<-provider:pg_cron|18` | `pgfr_analyze|18` | `runtime_witness` | `true` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` | `#881` |
| 19 | `BRIDGE_28` | `pgfr_analyze|18<-provider:pgfr_record|18` | `pgfr_analyze|18` | `runtime_witness` | `false` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` | `#881` |
| 20 | `BRIDGE_28` | `pgfr_analyze|18<-sdk:18` | `pgfr_analyze|18` | `runtime_witness` | `false` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` | `#881` |
| 21 | `BRIDGE_28` | `timeseries|15<-provider:pg_cron|15` | `timeseries|15` | `runtime_witness` | `true` | `witness-final-timeseries-pg15-20-dependency-bridge-v1` | `#881` |
| 22 | `BRIDGE_28` | `timeseries|15<-provider:pg_partman|15` | `timeseries|15` | `runtime_witness` | `false` | `witness-final-timeseries-pg15-20-dependency-bridge-v1` | `#881` |
| 23 | `BRIDGE_28` | `timeseries|16<-provider:pg_cron|16` | `timeseries|16` | `runtime_witness` | `true` | `witness-final-timeseries-pg16-16-dependency-bridge-v1` | `#881` |
| 24 | `BRIDGE_28` | `timeseries|16<-provider:pg_partman|16` | `timeseries|16` | `runtime_witness` | `false` | `witness-final-timeseries-pg16-16-dependency-bridge-v1` | `#881` |
| 25 | `BRIDGE_28` | `timeseries|17<-provider:pg_cron|17` | `timeseries|17` | `runtime_witness` | `true` | `witness-final-timeseries-pg17-12-dependency-bridge-v1` | `#881` |
| 26 | `BRIDGE_28` | `timeseries|17<-provider:pg_partman|17` | `timeseries|17` | `runtime_witness` | `false` | `witness-final-timeseries-pg17-12-dependency-bridge-v1` | `#881` |
| 27 | `BRIDGE_28` | `timeseries|18<-provider:pg_cron|18` | `timeseries|18` | `runtime_witness` | `true` | `witness-final-timeseries-pg18-7-dependency-bridge-v1` | `#881` |
| 28 | `BRIDGE_28` | `timeseries|18<-provider:pg_partman|18` | `timeseries|18` | `runtime_witness` | `false` | `witness-final-timeseries-pg18-7-dependency-bridge-v1` | `#881` |
| 29 | `PLPGSQL_CHECK_5` | `plpgsql_check|15` | `plpgsql_check|15` | `build_compare` | `true` | `build-final-plpgsql-check-pg15-20-private-compare-v1` | `#880` |
| 30 | `PLPGSQL_CHECK_5` | `plpgsql_check|16` | `plpgsql_check|16` | `build_compare` | `true` | `build-final-plpgsql-check-pg16-16-private-compare-v1` | `#880` |
| 31 | `PLPGSQL_CHECK_5` | `plpgsql_check|17` | `plpgsql_check|17` | `build_compare` | `true` | `build-final-plpgsql-check-pg17-12-private-compare-v1` | `#880` |
| 32 | `PLPGSQL_CHECK_5` | `plpgsql_check|18` | `plpgsql_check|18` | `build_compare` | `true` | `build-final-plpgsql-check-pg18-7-private-compare-v1` | `#880` |
| 33 | `PLPGSQL_CHECK_5` | `plpgsql_check|19` | `plpgsql_check|19` | `build_compare` | `true` | `build-final-plpgsql-check-pg19-0-private-compare-v1` | `#880` |

## Offline Check

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/bridge28-plpgsql5-final-apply-dispatch-33-v1/test_apply_33_bundle.py
```
