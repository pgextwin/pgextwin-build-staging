# PowerShell・シェル連携ガイド（PowerShell and Shell Integration Guide）

このガイドでは、Windows PowerShell、PowerShell 7、およびコマンドプロンプトのスクリプトから **pgextwin** を安全に呼び出し、`--json` 出力の解析やディレクトリ命名制約を確実に守るための実践パターンを説明します。

## PowerShell での `--json` 出力と終了コード判定

`--json` 出力を解析する前に必ず `$LASTEXITCODE` を確認し、ファイル出力やパイプ処理では UTF-8 エンコーディングを明示してください。

```powershell
$OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$raw = pgextwin list --pg 17 --arch x64 --json
if ($LASTEXITCODE -ne 0) {
    throw "pgextwin list failed with exit code $LASTEXITCODE"
}
$catalog = $raw | ConvertFrom-Json
```

## 安全な `--output DIR` フォルダ名の生成パターン

CLI 1.0 契約では、`--output DIR` は既存の親ディレクトリ配下に作成される**新規フォルダ名**（ASCII 英数字・ハイフン `-`・アンダースコア `_` のみ、Windows 予約デバイス名不可）である必要があります。

```powershell
$parent = "C:\pgextwin_staging"
New-Item -ItemType Directory -Force -Path $parent | Out-Null

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$stageDir = Join-Path $parent "pg17_x64_$stamp"

pgextwin download --all --origin central --pg 17 --arch x64 --output $stageDir --json
if ($LASTEXITCODE -ne 0) {
    throw "pgextwin download failed"
}

pgextwin verify $stageDir --json
if ($LASTEXITCODE -ne 0) {
    throw "pgextwin verify failed"
}
```

## コマンドプロンプト（`cmd.exe`）での実行例

バッチファイルから実行する場合は、各コマンド直後に `if errorlevel 1` で異常終了を検知してください。

```bat
pgextwin download <NAME> --pg 17 --arch x64 --output .\stage_pg17_x64 --json
if errorlevel 1 exit /b 1

pgextwin verify .\stage_pg17_x64 --json
if errorlevel 1 exit /b 1
```

## 非侵襲スクリプト設計の境界

`pgextwin` はインストール・アップグレード・アンインストールを行わず、PostgreSQL や Windows サービスを一切変更しません。ファイル配置、サービス再起動、SQL 実行は、`pgextwin verify` が終了コード `0` で完了した後に別の監査済みスクリプトで実施してください。

## 関連ガイド

- CI/CD パイプライン統合パターン: `{{CICD_PIPELINE_GUIDE_URL}}`
- Windows 上での複数 PostgreSQL バージョン管理: `{{MULTI_VERSION_PG_GUIDE_URL}}`
- 終了ステータスと JSON 出力の契約: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
- CLI・API 詳細リファレンス: `{{CLI_REFERENCE_GUIDE_URL}}`
