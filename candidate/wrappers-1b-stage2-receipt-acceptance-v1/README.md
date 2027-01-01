# wrappers 1B stage2 receipt 集約・検収 直接入力パック

`#2133` 新HEAD（`b2a3eab2d91f006e50be65272b6fded13bf47391`、不足3件修正済み）での `stage2`（14 FDW × PG15–18）実測 Run 完了後、取得した receipt JSON から **合否・仮値有無・不足件数** を機械的に集計するスクリプト・設定・テスト一式です。

- 候補本体PR: `#2133` 期待HEAD `b2a3eab2d91f006e50be65272b6fded13bf47391`
- dispatch入力PR: `#2135` HEAD `497f642645cd6b5cddf1eb3e9357f7de5a4dacd5`
- 旧HEAD参考（検収対象外として自動検出）: `75f352a4e4581d35367777623591fb152ac5c56c`（PG18 Run `53068098336`, `53068108496`, `53068118118`, `53068127421`）
- 境界: `candidateOnly=true`, `formalInclusion=false`, `publication=false`, `signature=false`, 新規ゲート・分母・未完了項目追加なし

## 入力形式

### 方式A: manifest JSON（推奨：`runId`・`headSha` を同時検証）

```json
{
  "slots": {
    "15": {
      "runId": 53070000015,
      "headSha": "b2a3eab2d91f006e50be65272b6fded13bf47391",
      "receiptPath": "wrappers-stage2-pg15-receipt/candidate-probe-receipt.json"
    },
    "16": {
      "runId": 53070000016,
      "headSha": "b2a3eab2d91f006e50be65272b6fded13bf47391",
      "receiptPath": "wrappers-stage2-pg16-receipt/candidate-probe-receipt.json"
    },
    "17": {
      "runId": 53070000017,
      "headSha": "b2a3eab2d91f006e50be65272b6fded13bf47391",
      "receiptPath": "wrappers-stage2-pg17-receipt/candidate-probe-receipt.json"
    },
    "18": {
      "runId": 53070000018,
      "headSha": "b2a3eab2d91f006e50be65272b6fded13bf47391",
      "receiptPath": "wrappers-stage2-pg18-receipt/candidate-probe-receipt.json"
    }
  }
}
```

- `receiptPath` は manifest ファイルからの相対パスまたは絶対パス（未取得枠は枠ごと省略または `receiptPath: null` とすると `MISSING` として集計）。
- `headSha` に旧HEAD `75f352a4...` や `runId` に旧HEAD Run ID が混入した場合は自動で `FAIL` 判定。

### 方式B: receipt ディレクトリ直接指定

ダウンロード済みの `wrappers-stage2-pg{15,16,17,18}-receipt/candidate-probe-receipt.json` を配下に置いたディレクトリを指定します。

## 実行方法

```bash
# 方式A（manifest JSON -> JSON + Markdown 出力、--strict で未完了・失敗・仮値検出時に終了コード2）
python3 candidate/wrappers-1b-stage2-receipt-acceptance-v1/aggregate_stage2_receipts.py \
  --manifest /path/to/runs.json \
  --out-json /path/to/stage2-acceptance.json \
  --out-md /path/to/stage2-acceptance.md \
  --strict

# 方式B（receipt ディレクトリ直接走査）
python3 candidate/wrappers-1b-stage2-receipt-acceptance-v1/aggregate_stage2_receipts.py \
  --receipt-dir /path/to/downloaded-artifacts \
  --head-sha b2a3eab2d91f006e50be65272b6fded13bf47391 \
  --out-md /path/to/stage2-acceptance.md \
  --strict
```

## 機械集計項目
1. **合否 (`summary.overallPass` / `summary.verdict` / `slots[pg].status` / `fdwMatrix`)**:
   - 各PG枠の `success=true`, `stage=complete`, `failure` なし、`fdws` 14件完全一致、`fdwCount=14`, `fdwObjectsCreated=14`, `representativeSqlPassed=true`, `sourceCommit`, `lock.packages=1010`, `localLicenseBinding.rootGitBlob`, `notices` SHA256, receipt-only 境界（`candidateOnly=true`, `formalInclusion=false`, `signature=false`, `zip.uploaded=false`）を検証。
2. **仮値有無 (`summary.placeholderDetected` / `summary.placeholderCount` / `placeholders`)**:
   - receipt 内の全文字列を再帰走査し、`TBD`/`TODO`/`FIXME`/`PLACEHOLDER`/`PENDING`/`UNCONFIRMED`/角括弧・山括弧プレースホルダ/空文字/オール0・オールfダミーハッシュを検出。
3. **不足件数 (`summary.missingPgSlotsCount` / `summary.failedPgSlotsCount` / `summary.missingOrFailedFdwSlotPairs`)**:
   - PG15–18（4枠）および 14 FDW × PG15–18（56セル）の未受領・失敗件数を機械集計。

## テスト

```bash
python3 -m unittest -v candidate/wrappers-1b-stage2-receipt-acceptance-v1/test_aggregate_stage2_receipts.py
```
