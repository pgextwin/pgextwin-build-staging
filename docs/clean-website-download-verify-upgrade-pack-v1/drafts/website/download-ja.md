# ダウンロードガイド

このガイドでは、`pgextwin` CLI を使って Windows 向け PostgreSQL 拡張パッケージおよび関連ツールを検索・ダウンロードする手順を説明します。

> **重要:** `pgextwin` はファイルのダウンロードと検証のみを行います。いずれのコマンドもソフトウェアのインストール、アップグレード、アンインストール、または PostgreSQL 本体・データベースの変更は行いません。

## 前提条件

- `pgextwin` CLI バイナリ（リリース版: `{{CLI_RELEASE_VERSION}}`、配布リンク: `{{CLI_RELEASE_DOWNLOAD_URL}}`）
- 現在の CLI バージョン確認:

```powershell
pgextwin --version
```

## 1. 配布パッケージの一覧確認

ダウンロード前に `pgextwin list` でパッケージ名・対応 PostgreSQL メジャーバージョン・アーキテクチャ・配布元（origin）・カテゴリを確認します。

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
```

- `--origin ORIGIN`: `central` / `external` / `standalone` / `all`
- `--category CATEGORY`: `extensions` / `spatial` / `tools` / `drivers`
- `--pg MAJOR|all`: 対応する PostgreSQL メジャーバージョン（`15`〜`19`）または `all`
- `--arch x64|x86|all`: 対象アーキテクチャ
- `--json`: スクリプトや CI 向けの JSON 形式出力

`standalone` ツールは、数値の `--pg MAJOR` を指定しない場合のみ一覧・対象に含まれます。

## 2. 単体パッケージのダウンロード

特定のパッケージを取得する場合は `pgextwin download NAME` を実行します。

```powershell
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
```

- PostgreSQL バージョンに紐づく単体パッケージでは、数値の `--pg MAJOR`（例: `--pg 17`）の指定が必須です。
- 自動化スクリプトで利用する場合は `--json` を併用できます。

## 3. 一括ダウンロード（`--all`）

条件に一致するパッケージをまとめて取得する場合は `--all` を使用します。

```powershell
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
```

- `--all` による一括ダウンロードでは、`--origin` と `--arch`（`x64` / `x86` / `all`）の明示指定が必須です。

## 4. 出力先フォルダ（`--output DIR`）の命名規則

`--output DIR` を指定する際は、以下の条件を満たす必要があります。
- 既存の親ディレクトリ配下に作成する **新規フォルダ名** であること。
- 使用できる文字は半角英数字、ハイフン（`-`）、アンダースコア（`_`）のみ。
- Windows の予約デバイス名（`CON`、`PRN`、`AUX`、`NUL`、`COM1`、`LPT1` 等）は使用不可。

## 5. ダウンロード時の整合性確認

各ダウンロードでは元のバイト列を転送・再検証します。受領記録（receipt）および署名付きフィード証明は、**指定した全対象の取得が成功した場合にのみ** `DIR` 内に保存されます。

ダウンロード完了後は、検証ガイド（`{{WEBSITE_VERIFY_JA_URL}}`）に従って出力フォルダを検証してから手動配置へ進んでください（インストール手順: `{{INSTALL_GUIDE_URL}}`）。
