# 設定ガイド（Configuration Guide）

このガイドでは、Windows 環境における **pgextwin** の設定方針、暗黙の設定ファイルではなく明示的なコマンドラインフラグを採用している理由、および PostgreSQL 側の設定との責務境界を説明します。

## 明示フラグ設計と非侵襲の境界

`pgextwin` は、開発端末・サーバー・CI ランナー間で同じ結果を再現できるよう、ステートレスに設計されています。

- サポートされるコマンドは `pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin COMMAND --help`、`pgextwin --version` のみです。
- 実行にあたり、常駐サービス、Windows レジストリ設定、専用の設定ファイルは必須ではありません。
- `pgextwin` は `postgresql.conf` や `pg_hba.conf`、Windows サービス、データベースカタログを一切変更しません。`shared_preload_libraries` や拡張固有の GUC 設定など PostgreSQL 側の構成は、すべて管理者が管理します。

## 選択範囲と出力先の指定

すべての実行で、検索・取得・検証の対象をフラグで明示します。

- **カタログ取得元（`--origin`）**: `central`、`external`、`standalone`、`all` から選択します。
- **PostgreSQL メジャーバージョン（`--pg`）**: PostgreSQL 向けパッケージでは数値メジャー（`15`〜`19`）を指定します（`list` および一括 `download --all` では `all` も指定可能）。`standalone` ツールは数値メジャーを指定しない場合にのみ含まれます。
- **対象アーキテクチャ（`--arch`）**: `x64`、`x86`、`all` を指定します（`download --all` では明示指定が必須です）。
- **カテゴリ（`--category`）**: `extensions`、`spatial`、`tools`、`drivers` で絞り込みます。
- **出力ディレクトリ（`--output DIR`）**: 既存の親ディレクトリ配下に、ASCII 英数字・ハイフン（`-`）・アンダースコア（`_`）のみで構成された新規フォルダ名（Windows 予約デバイス名不可）を指定します。

## 再現可能な自動化パターン

PowerShell スクリプトや CI パイプラインで `pgextwin` を自動化する場合は、次の構成を推奨します。

1. PostgreSQL メジャーバージョン、アーキテクチャ、origin、ステージング親パスなどのパラメータを、自組織のスクリプト変数やパイプライン変数で管理します。
2. それらの値を `pgextwin list --json`、`pgextwin download ... --output <DIR> --json`、`pgextwin verify <DIR> --json` へ明示的に渡します。
3. 全選択の成功時に `<DIR>` へ保存されるレシートおよび署名付きフィード証跡とともに、JSON 出力を運用記録として保管します。

## 関連ガイド

- 実行環境・OS 環境変数の扱い: `{{ENVIRONMENT_VARIABLES_GUIDE_URL}}`
- フラグおよび許可値のリファレンス一覧: `{{SETTINGS_REFERENCE_GUIDE_URL}}`
- CLI コマンドリファレンス: `{{CLI_REFERENCE_GUIDE_URL}}`
- 日常運用の標準手順: `{{OPERATIONS_RUNBOOK_URL}}`
