# 環境変数ガイド（Environment Variables Guide）

このガイドでは、Windows およびシェルの標準的な環境変数が **pgextwin** の実行にどのように関係するか、また OS 側で制御される項目と明示的な CLI 引数で制御される項目の境界を説明します。

## 暗黙の独自環境変数を前提としない設計

`pgextwin` CLI 1.0 契約では、コマンドの挙動は独自の環境変数ではなく明示的なコマンドラインフラグ（`--query`、`--origin`、`--pg`、`--arch`、`--category`、`--output`、`--all`、`--json`）で指定します。これにより、同じシェルセッションで複数の PostgreSQL バージョンを扱う際に、意図しないバージョンやアーキテクチャを取得してしまう事故を防ぎます。

## 実行に影響する標準的な Windows・シェル環境

選択や検証は明示フラグで制御されますが、一般的な OS・シェル環境は次の点で実行に影響します。

- **`PATH`**: `pgextwin` 実行ファイルを含むディレクトリを `PATH` へ追加する（またはフルパスで呼び出す）ことで、意図したバイナリを確実に実行できます。実行前に `pgextwin --version` で確認してください。
- **ネットワークおよびプロキシ設定**: 署名付きカタログフィードやパッケージ本体の HTTPS 取得には、Windows 標準の HTTP/HTTPS プロキシ設定および TLS 信頼ストアが適用されます。
- **コンソール文字コード**: Windows PowerShell やコマンドプロンプトで `--json` 出力をパイプ処理・保存する場合は、JSON 解析が崩れないようシェル側で UTF-8 入出力を適切に扱ってください。
- **ファイルシステム権限とカレントディレクトリ**: `pgextwin download` を実行するアカウントには `--output DIR` の既存親ディレクトリへの書き込み権限が必要であり、`pgextwin verify DIR` には対象ディレクトリ全体への読み取り権限が必要です。

## PostgreSQL 環境変数との分離

PostgreSQL クライアントの標準環境変数（`PGHOST`、`PGPORT`、`PGDATABASE`、`PGUSER`、`PGDATA` など）は、`pgextwin` によって読み取られることも変更されることもありません。`pgextwin` は PostgreSQL サーバーへ接続せず、ローカルのデータディレクトリにも一切触れないため、これらの変数が設定されたシェル上でも安全に `list`・`download`・`verify` を実行できます。

## 関連ガイド

- 設定方針と自動化パターン: `{{CONFIGURATION_GUIDE_URL}}`
- CLI オプションと制約の一覧: `{{SETTINGS_REFERENCE_GUIDE_URL}}`
- ネットワークやパス起因のトラブルシューティング: `{{TROUBLESHOOTING_GUIDE_URL}}`
