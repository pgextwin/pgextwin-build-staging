# CLI 1.0 完全リファレンス

`pgextwin` CLI 1.0（`{{CLI_RELEASE_VERSION}}`）のコマンドライン完全仕様です。初回利用者向けの簡易チェックリストは「はじめに」（`{{GETTING_STARTED_URL}}`）を参照してください。

> **非侵襲保証:** いずれの `pgextwin` コマンドもソフトウェアのインストール・アップグレード・アンインストールを行わず、PostgreSQL サーバーやデータベースを変更しません。

## 1. `pgextwin list`

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
```

- 指定条件に一致するパッケージをカタログから一覧表示します。
- `ORIGIN`: `central` / `external` / `standalone` / `all`
- `CATEGORY`: `extensions` / `spatial` / `tools` / `drivers`
- `--pg MAJOR|all`: 数値のメジャーバージョン（`15`〜`19`）または `all`。`standalone` ツールは数値メジャーを指定しない場合のみ対象に含まれます。

## 2. `pgextwin download`（単体取得）

```powershell
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
```

- 指定した単体パッケージを取得し、元バイト列を再検証します。
- 単体の PostgreSQL 紐づきパッケージでは数値の `--pg MAJOR`（`15`〜`19`）指定が必須です。
- `--output DIR` は既存の親ディレクトリ配下に作成する新規 ASCII フォルダ名（英数字・`-`・`_`、Windows 予約デバイス名不可）である必要があります。
- 受領記録（receipt）および署名付きフィード証明は、全対象の取得が成功した場合にのみ `DIR` 内へ保存されます。

## 3. `pgextwin download --all`（一括取得）

```powershell
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
```

- 条件に一致する全パッケージを一括取得します。
- `--origin` および `--arch`（`x64` / `x86` / `all`）の明示指定が必須です。

## 4. `pgextwin verify`

```powershell
pgextwin verify DIR [--json]
```

- **アーキテクチャフィルタなし** で出力フォルダ `DIR` 全体を、保存済み受領記録・署名付きフィード証明・元ファイルバイト列に対して検証します。

## 5. ヘルプ・バージョン確認

```powershell
pgextwin COMMAND --help
pgextwin --version
```

関連: ダウンロードガイド（`{{DOWNLOAD_GUIDE_URL}}`）、検証ガイド（`{{VERIFY_GUIDE_URL}}`）、API リファレンス（`{{WEBSITE_API_JA_URL}}`）。
