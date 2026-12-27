# 設定リファレンス（Settings Reference）

このリファレンスでは、**pgextwin** CLI 1.0 契約でサポートされるすべてのオプション、許可値、および検証制約を一覧でまとめます。

## コマンド・オプション一覧

| オプション / 引数 | 対象コマンド | 許可値・ルール |
| --- | --- | --- |
| `--query TEXT` | `list` | カタログ項目を絞り込む任意のテキスト検索条件 |
| `--origin ORIGIN` | `list`、`download` | `central`、`external`、`standalone`、`all`（`download --all` では明示指定必須） |
| `--pg MAJOR` | `list`、`download` | 数値 `15`〜`19`（単一 PostgreSQL 向け `download NAME` で必須）。`list` および `download --all` では `all` も指定可 |
| `--arch ARCH` | `list`、`download` | `x64`、`x86`、`all`（`download --all` では明示指定必須。単一 `download NAME` は `x64` または `x86`） |
| `--category CATEGORY` | `list`、`download --all` | `extensions`、`spatial`、`tools`、`drivers` |
| `--all` | `download` | 一括ダウンロードモード（`--origin` と `--arch` の明示指定必須） |
| `--output DIR` | `download` | 既存親ディレクトリ配下の新規フォルダ名（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可） |
| `DIR` | `verify` | 検証対象のステージングディレクトリ（アーキテクチャ絞り込みなしでディレクトリ全体を検証） |
| `--json` | `list`、`download`、`verify` | 自動化および監査ログ向けの機械可読 JSON 出力を有効化 |
| `--help` / `--version` | `COMMAND --help`、`--version` | コマンドのヘルプまたは CLI バージョンを表示 |

## 主な検証ルール

- **PostgreSQL 向け拡張とスタンドアロンツールの区分**: 単一の PostgreSQL 向け拡張を取得する `pgextwin download NAME` では数値の `--pg MAJOR`（`15`〜`19`）が必須です。`standalone` ツールは数値メジャーを指定しない場合にのみ含まれます。
- **出力ディレクトリの安全性**: `--output DIR` には既存フォルダを指定できず、Windows 予約デバイス名も使用できません。
- **証跡の完全性保証**: すべてのダウンロードで元バイト列の転送と再検証が行われ、選択した全対象が成功した場合にのみレシートと署名付きフィード証跡が `DIR` へ保存されます。
- **ディレクトリ全体の検証**: `pgextwin verify DIR` はアーキテクチャによるフィルタを行わず、`DIR` 内の全対象を検証します。

## 対象外の設定項目

以下の項目は意図的に `pgextwin` の責務外としており、Windows または PostgreSQL の管理者が管理します。

- PostgreSQL サーバー設定（`postgresql.conf`、`pg_hba.conf`、`shared_preload_libraries`）
- Windows サービスの起動設定やサービスアカウント権限
- 拡張機能の自動インストール・アップグレード・アンインストール（非侵襲な CLI 1.0 契約の範囲外）

## 関連ガイド

- 設定方針の概要: `{{CONFIGURATION_GUIDE_URL}}`
- 環境変数と OS コンテキスト: `{{ENVIRONMENT_VARIABLES_GUIDE_URL}}`
- CLI・API 詳細リファレンス: `{{CLI_REFERENCE_GUIDE_URL}}`
- ダウンロードと検証の手順: `{{DOWNLOAD_VERIFY_GUIDE_URL}}`
