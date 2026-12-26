# Bridge実閉包 PG16 7辺 consumer runtime witness 直接入力パック（`0/28 → +7件分ready入力`、PR `#856` PG15/17/18 21辺と非重複・合算28/28）

dot 担当の PR `#856`（`rehearsal/bridge-serial-dispatch-input-packet-v1`, HEAD `6308bab262b078c973672f74f39b8564f7270927`）は PG15 / PG17 / PG18 の **21辺（9 runtime操作）** のみを対象とし、PG16 群を別扱い（未収録）としています。本ドラフトPRは `#856` と完全に非重複な **PG16 7辺（3 runtime操作・3 producer操作）** について、`pgextwin/private-prep`（`candidate/final-296-v1`）の実コード・実Run/artifact を独立検証した直接入力パックを提供します。

- **分子変化**: bridge consumer runtime witness 直接入力 **`0/28 → +7件分ready入力`**（`#856` の21辺と合算で **28/28辺**）
- **ガバナンス維持**: bridge実閉包 **`0/28`**・正式結合 **`0/296`**（`formalBindingCount=0`）・ドラフトPRのみ（既存PR `#856`・`#853`・`#847`・`#842`・`#839`・`#814`・`#811` は未編集）
- **捏造ゼロ**: `expected_commit`・`sdk_preflight`・`private_input_envelope`・独立承認チケットはすべて実行時バインディングとして明示し、`allow_pinned_get: true` および各スコープは `pgextwin/private-prep` 実コードから一次確認した値のみを記載

## 対象7辺（PG16: 3 runtime操作・全7辺 READY）

| # | 辺 ID | Stage | Shared Runtime Operation | Dispatch Owner | Scope (`private-prep` 実コード照合済み) | 判定 |
|---:|---|---|---|---|---|---|
| 1 | `pgfr_record|16<-provider:pg_cron|16` | `record` | `pgfr_record|16/runtime_witness` | **YES (owner)** | `witness-final-pgfr-record-pg16-16-bounded-v1` | **READY** |
| 2 | `pgfr_record|16<-sdk:16` | `record` | `pgfr_record|16/runtime_witness` | no (shared #1) | `witness-final-pgfr-record-pg16-16-bounded-v1` | **READY** |
| 3 | `pgfr_analyze|16<-provider:pg_cron|16` | `analyze` | `pgfr_analyze|16/runtime_witness` | **YES (owner)** | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | **READY** |
| 4 | `pgfr_analyze|16<-provider:pgfr_record|16` | `analyze` | `pgfr_analyze|16/runtime_witness` | no (shared #3) | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | **READY** |
| 5 | `pgfr_analyze|16<-sdk:16` | `analyze` | `pgfr_analyze|16/runtime_witness` | no (shared #3) | `witness-final-pgfr-analyze-pg16-16-dependency-bridge-v1` | **READY** |
| 6 | `timeseries|16<-provider:pg_cron|16` | `timeseries` | `timeseries|16/runtime_witness` | **YES (owner)** | `witness-final-timeseries-pg16-16-dependency-bridge-v1` | **READY** |
| 7 | `timeseries|16<-provider:pg_partman|16` | `timeseries` | `timeseries|16/runtime_witness` | no (shared #6) | `witness-final-timeseries-pg16-16-dependency-bridge-v1` | **READY** |

## PG16 既存実artifact 独立検証結果（6件全件 `formalBindingCount=0`）

| 種別 | 枠 | Run ID | Artifact ID | Outer Bytes | Outer SHA-256 (先頭12桁) | `guardObservedEpoch` / `sdkPreflight` |
|---|---|---:|---:|---:|---|---|
| Producer (old) | `pg_cron|16` | `51828331539` | `17865103136` | `107514` | `6cdc359c090e` | `false` / `false`（`#850`+`#853` rollover要） |
| Producer (old) | `pgfr_record|16` | `51833359719` | `17866293131` | `118001` | `1ec8a116dcf3` | `false` / `false`（`#850`+`#853` rollover要） |
| Producer (old) | `pg_partman|16` | `51831527929` | `17865614605` | `1342138` | `efced872b371` | `false` / `false`（`#850`+`#853` rollover要） |
| Consumer (old) | `pgfr_record|16` | `51837430921` | `17868482109` | `4783` | `f4e8e9e99f97` | `true` / `true` |
| Consumer (old) | `pgfr_analyze|16` | `51860748366` | `17877169994` | `5636` | `5a63f565d719` | `true` / `true` |
| Consumer (old) | `timeseries|16` | `51865575221` | `17880066335` | `17793` | `af75ebc322fb` | `true` / `true` |
