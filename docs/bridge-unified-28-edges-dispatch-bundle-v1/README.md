# Bridge Unified 28-Edge Direct Dispatch Input Bundle (v1)

- **Integrated Sources**:
  - Draft PR `#856` (`rehearsal/bridge-serial-dispatch-input-packet-v1`, HEAD `6308bab262b078c973672f74f39b8564f7270927`): **21 edges** (PG15/17/18, 9 runtime ops + 9 producer ops)
  - Draft PR `#877` (`rehearsal/bridge-serial-dispatch-pg16-7-edges-v1`, HEAD `fe59e95a5e9ba867ad00a14a27448b1219caffa8`): **7 edges** (PG16, 3 runtime ops + 3 producer ops)
- **Total**: **28/28 ready edges** (0 missing, 0 overlap) = **12 unique runtime dispatch owners** + **16 shared non-owners** + **12 producer rollover operations**.
- **Numerator**: `dispatch可能なbridge辺 0/28 → 28/28 (+28)`（正式 bridge 閉包 `0/28`・正式結合 `0/296` 維持）。
- **Scope**: Direct real input integration only; existing PRs `#856` and `#877` untouched; no validator hardening, no meta-aggregation, no formal inclusion/publication/signing/merge.

## Unified 28-Edge Serial Dispatch Matrix

| # | Edge | Stage | PG | Source PR | Dispatch This Row | Shared Operation | Scope |
| ---: | --- | --- | ---: | ---: | --- | --- | --- |
| 1 | `pgfr_record|15<-provider:pg_cron|15` | `record` | 15 | `#856` | `true` | `pgfr_record|15/runtime_witness` | `witness-final-pgfr-record-pg15-20-bounded-v1` |
| 2 | `pgfr_record|15<-sdk:15` | `record` | 15 | `#856` | `false` | `pgfr_record|15/runtime_witness` | `witness-final-pgfr-record-pg15-20-bounded-v1` |
| 3 | `pgfr_record|16<-provider:pg_cron|16` | `record` | 16 | `#877` | `true` | `pgfr_record|16/runtime_witness` | `witness-final-pgfr-record-pg16-16-bounded-v1` |
| 4 | `pgfr_record|16<-sdk:16` | `record` | 16 | `#877` | `false` | `pgfr_record|16/runtime_witness` | `witness-final-pgfr-record-pg16-16-bounded-v1` |
| 5 | `pgfr_record|17<-provider:pg_cron|17` | `record` | 17 | `#856` | `true` | `pgfr_record|17/runtime_witness` | `witness-final-pgfr-record-pg17-12-bounded-v1` |
| 6 | `pgfr_record|17<-sdk:17` | `record` | 17 | `#856` | `false` | `pgfr_record|17/runtime_witness` | `witness-final-pgfr-record-pg17-12-bounded-v1` |
| 7 | `pgfr_record|18<-provider:pg_cron|18` | `record` | 18 | `#856` | `true` | `pgfr_record|18/runtime_witness` | `witness-final-pgfr-record-pg18-7-bounded-v1` |
| 8 | `pgfr_record|18<-sdk:18` | `record` | 18 | `#856` | `false` | `pgfr_record|18/runtime_witness` | `witness-final-pgfr-record-pg18-7-bounded-v1` |
| 9 | `pgfr_analyze|15<-provider:pg_cron|15` | `analyze` | 15 | `#856` | `true` | `pgfr_analyze|15/runtime_witness` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` |
| 10 | `pgfr_analyze|15<-provider:pgfr_record|15` | `analyze` | 15 | `#856` | `false` | `pgfr_analyze|15/runtime_witness` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` |
| 11 | `pgfr_analyze|15<-sdk:15` | `analyze` | 15 | `#856` | `false` | `pgfr_analyze|15/runtime_witness` | `witness-final-pgfr-analyze-pg15-20-dependency-bridge-v1` |
| 12 | `pgfr_analyze|16<-provider:pg_cron|16` | `analyze` | 16 | `#877` | `true` | `pgfr_analyze|16/runtime_witness` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` |
| 13 | `pgfr_analyze|16<-provider:pgfr_record|16` | `analyze` | 16 | `#877` | `false` | `pgfr_analyze|16/runtime_witness` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` |
| 14 | `pgfr_analyze|16<-sdk:16` | `analyze` | 16 | `#877` | `false` | `pgfr_analyze|16/runtime_witness` | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` |
| 15 | `pgfr_analyze|17<-provider:pg_cron|17` | `analyze` | 17 | `#856` | `true` | `pgfr_analyze|17/runtime_witness` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` |
| 16 | `pgfr_analyze|17<-provider:pgfr_record|17` | `analyze` | 17 | `#856` | `false` | `pgfr_analyze|17/runtime_witness` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` |
| 17 | `pgfr_analyze|17<-sdk:17` | `analyze` | 17 | `#856` | `false` | `pgfr_analyze|17/runtime_witness` | `witness-final-pgfr-analyze-pg17-12-dependency-bridge-v1` |
| 18 | `pgfr_analyze|18<-provider:pg_cron|18` | `analyze` | 18 | `#856` | `true` | `pgfr_analyze|18/runtime_witness` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` |
| 19 | `pgfr_analyze|18<-provider:pgfr_record|18` | `analyze` | 18 | `#856` | `false` | `pgfr_analyze|18/runtime_witness` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` |
| 20 | `pgfr_analyze|18<-sdk:18` | `analyze` | 18 | `#856` | `false` | `pgfr_analyze|18/runtime_witness` | `witness-final-pgfr-analyze-pg18-7-dependency-bridge-v1` |
| 21 | `timeseries|15<-provider:pg_cron|15` | `timeseries` | 15 | `#856` | `true` | `timeseries|15/runtime_witness` | `witness-final-timeseries-pg15-20-dependency-bridge-v1` |
| 22 | `timeseries|15<-provider:pg_partman|15` | `timeseries` | 15 | `#856` | `false` | `timeseries|15/runtime_witness` | `witness-final-timeseries-pg15-20-dependency-bridge-v1` |
| 23 | `timeseries|16<-provider:pg_cron|16` | `timeseries` | 16 | `#877` | `true` | `timeseries|16/runtime_witness` | `witness-final-timeseries-pg16-16-dependency-bridge-v1` |
| 24 | `timeseries|16<-provider:pg_partman|16` | `timeseries` | 16 | `#877` | `false` | `timeseries|16/runtime_witness` | `witness-final-timeseries-pg16-16-dependency-bridge-v1` |
| 25 | `timeseries|17<-provider:pg_cron|17` | `timeseries` | 17 | `#856` | `true` | `timeseries|17/runtime_witness` | `witness-final-timeseries-pg17-12-dependency-bridge-v1` |
| 26 | `timeseries|17<-provider:pg_partman|17` | `timeseries` | 17 | `#856` | `false` | `timeseries|17/runtime_witness` | `witness-final-timeseries-pg17-12-dependency-bridge-v1` |
| 27 | `timeseries|18<-provider:pg_cron|18` | `timeseries` | 18 | `#856` | `true` | `timeseries|18/runtime_witness` | `witness-final-timeseries-pg18-7-dependency-bridge-v1` |
| 28 | `timeseries|18<-provider:pg_partman|18` | `timeseries` | 18 | `#856` | `false` | `timeseries|18/runtime_witness` | `witness-final-timeseries-pg18-7-dependency-bridge-v1` |

## Offline Verification

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/bridge-unified-28-edges-dispatch-bundle-v1/test_unified_28_edges_bundle.py
```
