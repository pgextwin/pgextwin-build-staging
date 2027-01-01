# wrappers 1B stage3 receipt 集約・検収 直接入力パック

`#2133` 新HEAD（`383141fb7bb581199831110e4234273f74faf299`）での `stage3`（Tier3 Arrow/C++/Wasm 4件追加：`s3_fdw`, `iceberg_fdw`, `duckdb_fdw`, `wasm_fdw`、計18 FDW × PG15–18）実測 Run 完了後、取得した receipt JSON から **合否・仮値有無・不足件数** を機械的に集計するスクリプト・設定・テスト一式です。

- 候補本体PR: `#2133` 期待HEAD `383141fb7bb581199831110e4234273f74faf299`
- 共通契約再利用元: stage2 用 `#2136` HEAD `25392178e19752fde546289043be4f532661a48a`（同一の入力形式・仮値検出・receipt-only 境界検証・CLI契約を再利用）
- stage3 追加対象4件（`#2133` `input.json` `stages.stage3.fdws` から特定）: `s3_fdw`, `iceberg_fdw`, `duckdb_fdw`, `wasm_fdw`（全18 FDW × PG15–18 = 72セル）
- 境界: `candidateOnly=true`, `formalInclusion=false`, `publication=false`, `signature=false`, 新規ゲート・分母・未完了項目追加なし

## 入力形式（`#2136` と共通）

### 方式A: manifest JSON（推奨：`runId`・`headSha` を同時検証）

```json
{
  "slots": {
    "15": {
      "runId": 53080000015,
      "headSha": "383141fb7bb581199831110e4234273f74faf299",
      "receiptPath": "wrappers-stage3-pg15-receipt/candidate-probe-receipt.json"
    },
    "16": {
      "runId": 53080000016,
      "headSha": "383141fb7bb581199831110e4234273f74faf299",
      "receiptPath": "wrappers-stage3-pg16-receipt/candidate-probe-receipt.json"
    },
    "17": {
      "runId": 53080000017,
      "headSha": "383141fb7bb581199831110e4234273f74faf299",
      "receiptPath": "wrappers-stage3-pg17-receipt/candidate-probe-receipt.json"
    },
    "18": {
      "runId": 53080000018,
      "headSha": "383141fb7bb581199831110e4234273f74faf299",
      "receiptPath": "wrappers-stage3-pg18-receipt/candidate-probe-receipt.json"
    }
  }
}
```

### 方式B: receipt ディレクトリ直接指定

ダウンロード済みの `wrappers-stage3-pg{15,16,17,18}-receipt/candidate-probe-receipt.json` を配下に置いたディレクトリを指定します。

## 実行方法

```bash
# 方式A（manifest JSON -> JSON + Markdown 出力、--strict で未完了・失敗・仮値検出時に終了コード2）
python3 candidate/wrappers-1b-stage3-receipt-acceptance-v1/aggregate_stage3_receipts.py \
  --manifest /path/to/runs.json \
  --out-json /path/to/stage3-acceptance.json \
  --out-md /path/to/stage3-acceptance.md \
  --strict

# 方式B（receipt ディレクトリ直接走査）
python3 candidate/wrappers-1b-stage3-receipt-acceptance-v1/aggregate_stage3_receipts.py \
  --receipt-dir /path/to/downloaded-artifacts \
  --head-sha 383141fb7bb581199831110e4234273f74faf299 \
  --out-md /path/to/stage3-acceptance.md \
  --strict
```

## stage3 固有の検証項目（`#2133` HEAD `383141fb` 準拠）
- `#2136` と共通の合否・仮値有無・不足件数集計に加え、`stage3`（`duckdb_fdw` 含有）で `probe.ps1` が出力する `duckdbNativeLicenses`（`duckdb/duckdb` `069cc9f9...` / `1.5.6` / `libduckdb-sys 1.10506.0` / `bundledArchiveSha256` / 原本28件の `path`・`bytes`・`sha256`）および ZIP メンバー下限（基本5件＋原本28件）を機械検証します。

## テスト

```bash
python3 -m unittest -v candidate/wrappers-1b-stage3-receipt-acceptance-v1/test_aggregate_stage3_receipts.py
```
