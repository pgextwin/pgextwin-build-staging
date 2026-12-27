# CI/CD パイプライン統合ガイド（CI/CD Pipeline Integration Guide）

このガイドでは、Windows ランナー（ホスト型・セルフホスト型）を用いた CI/CD パイプラインに **pgextwin** を組み込み、PostgreSQL 拡張バンドルの取得・検証・保管を再現可能に自動化する方法を説明します。

## 推奨パイプライン構成

アーティファクトの取得・検証ジョブは、本番配置ジョブから分離して設計してください。

1. **CLI バージョンの記録**: ジョブログの先頭で `pgextwin --version` を実行し、どのバイナリで取得・検証したかを残します。
2. **カタログ状態の事前記録**: `pgextwin list --pg <MAJOR> --arch <ARCH> --json` を実行し、取得時点のスナップショットをログまたは監査アーティファクトとして保存します。
3. **実行ごとに一意なステージングフォルダへ取得**: 既存ワークスペース配下に実行 ID を含む新規 ASCII フォルダ名（例: `.\stage_pg17_x64_<RUN_ID>`）を作成し、並列実行や再試行時の衝突を防ぎます。
4. **`pgextwin verify` を後続ジョブのゲートにする**: ダウンロード直後に `pgextwin verify <STAGE_DIR> --json` を実行し、終了コード `0` の場合にのみ後続工程へバンドルを引き渡します。

## Windows ランナーでの実行ステップ例

```powershell
$ErrorActionPreference = "Stop"

pgextwin --version
pgextwin list --pg 17 --arch x64 --origin central --json > catalog_snapshot.json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$stageDir = ".\stage_pg17_x64_run1"
pgextwin download --all --origin central --pg 17 --arch x64 --output $stageDir --json > download_result.json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

pgextwin verify $stageDir --json > verify_result.json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## アーティファクト保管と再検証

- ダウンロードされたパッケージ本体だけでなく、レシートおよび署名付きフィード証跡を含むステージングディレクトリ一式を改変せず保管してください。
- 後続のリリース環境や配置先ホストで PostgreSQL への適用手順を実行する前に、再度 `pgextwin verify <STAGE_DIR> --json` を実行してください。
- `pgextwin verify` はアーキテクチャによる絞り込みを行わずディレクトリ全体を検証し、PostgreSQL 本体は一切変更しません。

## 関連ガイド

- PowerShell・シェル連携パターン: `{{POWERSHELL_SHELL_GUIDE_URL}}`
- サプライチェーン検証と監査証跡: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- オフライン・エアギャップ引き渡し手順: `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`
- 終了ステータスと JSON 出力の契約: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
