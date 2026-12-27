# Wave 1–3 不足解消 (2/6 -> 3/6): `bridge` 実行時依存の現状照合・不足解消ドラフト入力

Prepared by **Muse**.

## 1. 実ファイル照合で確認した `bridge` 実行時依存の現状（3拡張・12枠・20プロバイダ辺）
`extensions/{pgfr_record,pgfr_analyze,timeseries}/{extension.json,tests/test-contract.json,tests/smoke-test.ps1}` および `pgextwin/catalog/packages/{pgfr_record,pgfr_analyze,timeseries}.json` を実ファイル照合した結果、以下の3点の不足・不整合を確認しました。

1. **`BRIDGE-GAP-01`（`smoke-test.ps1` の旧リリースURL直結）**:
   - `pgfr_record`（`pg_cron v1.6.8` 4枠）・`pgfr_analyze`（`pg_cron v1.6.8` 4枠 + 上流チェックアウト `pgfr_record` 4枠）・`timeseries`（`pg_cron v1.6.8` 4枠 + `pg_partman v5.5.1` 4枠）の計12枠・20プロバイダ辺のうち、16辺が `github.com/pgextwin/build/releases/download/...` と固定SHA-256テーブルへ直結しており、新 Wave 1–3 で再ビルドされるプロバイダ成果物をローカル／bridge 経由で注入する経路が未整備。
2. **`BRIDGE-GAP-02`（機械可読な実行時依存宣言の欠落）**:
   - `pg_cron` / `pg_partman` / `pgfr_record` への実行時依存は `extension.json` の `packaging.packageInfo` 自由文のみに記載され、`catalog/packages/*.json` では `runtime.sharedPreloadLibraries: []`, `preload: "none"` のみとなっている。
3. **`BRIDGE-GAP-03`（`test-contract.json` の依存由来 preload/BGW 表現ギャップ）**:
   - 3拡張すべてで `testSetup.settings` に `shared_preload_libraries`（`pg_cron` 等）と `cron.use_background_workers=on` を設定しているが、依存由来の preload/BGW 要件と consumer 単体の `preload: "none"` / `backgroundWorker: false` の区別が構造化されていない。

## 2. 成果物（最小ドラフト入力）
- `bridge-runtime-dependencies-manifest.json`: 3拡張・12枠・20プロバイダ辺の機械可読な実行時依存マニフェスト（`CREATE EXTENSION` 順序・`shared_preload_libraries`・プロバイダ版数・必要成果物一覧）。
- `bridge-runtime-deps-gap-audit.json`: 3件の不足・不整合（`BRIDGE-GAP-01`〜`03`）、重複確認、ゼロ実行統制の記録。
- `test_bridge_runtime_deps_gap_resolution.py`: リポジトリ内実ファイル（consumer 3拡張 + provider 2拡張の `extension.json` / `test-contract.json` / `smoke-test.ps1`）とマニフェストを突合検証するオフライン `unittest`（`4/4`）。

## 3. 分子と統制
- **第4手 Wave 1–3 不足解消**: `2/6 -> 3/6`（`+1`: `bridge` 実行時依存の不足解消）
- **重複確認**: `pgextwin/pgextwin-build-staging` open PR 400件（`#1292` まで）を確認し、Wave 1–3 向け `bridge` 実行時依存不足解消の重複PRが存在しないことを確認（`#1082`/`#1086` は凍結 `095ebfc6` 参照）。
- **統制（ゼロ実行）**: 正式収録・公開・署名・マージ・dispatch・上流実送信・`#930` 再開はいずれも未実施。
