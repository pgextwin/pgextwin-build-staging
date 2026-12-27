# クイックスタートガイド

`pgextwin` CLI を使い、4ステップで検証済みのローカルパッケージフォルダを作成する最短手順です。

> **注意:** `pgextwin` は指定フォルダへのダウンロードと検証のみを行います。PostgreSQL 本体やデータベースは変更しません。

## ステップ 1: CLI バイナリの動作確認

`pgextwin` 実行ファイル（`{{CLI_RELEASE_VERSION}}`、入手先: `{{CLI_RELEASE_DOWNLOAD_URL}}`）を `PATH` の通ったフォルダへ配置（または直接実行）し、応答を確認します。

```powershell
pgextwin --version
```

## ステップ 2: 利用中の PostgreSQL メジャー向けパッケージを検索

ご利用の PostgreSQL メジャーバージョン（例: `17`）とアーキテクチャ（`x64`）に一致するパッケージを一覧表示します。

```powershell
pgextwin list --pg 17 --arch x64
```

必要に応じて `--query TEXT`、`--origin central|external|standalone|all`、`--category extensions|spatial|tools|drivers` で絞り込めます。

## ステップ 3: 新規出力フォルダへダウンロード

単体の PostgreSQL 紐づきパッケージを取得する場合は、パッケージ名・数値の `--pg MAJOR`・既存の親ディレクトリ配下の **新規フォルダ名**（`--output DIR`）を指定します。

```powershell
pgextwin download NAME --pg 17 --arch x64 --output my_ext_pg17
```

- `my_ext_pg17` は未作成のフォルダ名である必要があり、半角英数字・ハイフン（`-`）・アンダースコア（`_`）のみ使用できます（Windows 予約デバイス名は不可）。
- ダウンロード時に元バイト列を転送・再検証し、指定した全対象の取得が成功した場合にのみ受領記録（receipt）と署名付きフィード証明が `my_ext_pg17` 内に保存されます。

## ステップ 4: 出力フォルダの検証

ファイルを配置する前に、出力フォルダ全体を検証します。

```powershell
pgextwin verify my_ext_pg17
```

上記いずれのコマンドも `--json` を付けることで、スクリプトや CI パイプライン向けの JSON 出力を取得できます。

## 次のステップ

- 検証済みファイルの手動配置: インストールガイド（`{{INSTALL_GUIDE_URL}}`）
- 一括取得や詳細フィルタ: ダウンロードガイド（`{{DOWNLOAD_GUIDE_URL}}`）
- コマンド早見表: CLI クイックリファレンス（`{{WEBSITE_CLI_QUICK_REF_JA_URL}}`）
