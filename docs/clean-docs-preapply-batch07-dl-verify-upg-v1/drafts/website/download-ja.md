# ダウンロードガイド — pgextwin

- 言語: [English](download-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。CLI リリース版・配布 URL・最終公開 URL/スラッグは未確定）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1326`（`docs/clean-website-download-verify-upgrade-pack-v1/drafts/website/download-ja.md`）

> **非侵襲保証:** `pgextwin` は `pgextwin.catalog.feed/v1` に基づきファイルのダウンロードと検証のみを行います。いずれのコマンドもインストール・アップグレード・アンインストールや、PostgreSQL 本体・データベース・Windows レジストリ・外部設定ファイルの変更は行いません。

## 1. 前提条件と CLI バージョン確認

- `pgextwin` CLI バイナリ（リリース版: `{{CLI_RELEASE_VERSION}}`、配布 URL: `{{CLI_RELEASE_DOWNLOAD_URL}}` — Phase B 前は未確定）
- CLI のバージョン確認およびヘルプ表示:

```powershell
pgextwin --version
pgextwin download --help
```

## 2. 配布パッケージの一覧確認（`pgextwin list`）

ダウンロード前に、対象パッケージ・対応 PostgreSQL メジャーバージョン（`15`〜`19`）・アーキテクチャ（`x64` / `x86`）・配布元（origin）・カテゴリを確認します。

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
```

- `--origin ORIGIN`: `central` / `external` / `standalone` / `all`
- `--category CATEGORY`: `extensions` / `spatial` / `tools` / `drivers`
- `--pg MAJOR|all`: 対応する PostgreSQL メジャーバージョン（`15`〜`19`）または `all`
- `--arch x64|x86|all`: 対象アーキテクチャ
- `--json`: スクリプトや CI 向けの JSON 形式出力

`standalone` ツールは、数値の `--pg MAJOR` を指定しない場合のみ一覧・対象に含まれます。

## 3. 単体パッケージのダウンロード

特定のパッケージをステージングフォルダへ取得する場合は `pgextwin download NAME` を実行します。

```powershell
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
```

- PostgreSQL バージョンに紐づく単体パッケージでは、数値の `--pg MAJOR`（例: `--pg 17`）の明示指定が必要です。
- 自動化スクリプトで構造化結果を受け取る場合は `--json` を併用できます。

## 4. 一括ダウンロード（`--all`）

条件に一致するパッケージをまとめて取得する場合は `--all` を使用します。

```powershell
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
```

- `--all` による一括ダウンロードでは、`--origin` と `--arch`（`x64` / `x86` / `all`）の明示指定が必須です。

## 5. 出力先フォルダ（`--output DIR`）規則と整合性

`--output DIR` を指定する際は、以下の条件を満たす必要があります。
- 既存の親ディレクトリ配下に作成する **新規フォルダ名** であること。
- 使用できる文字は半角英数字、ハイフン（`-`）、アンダースコア（`_`）のみ。
- Windows の予約デバイス名（`CON`、`PRN`、`AUX`、`NUL`、`COM1`〜`COM9`、`LPT1`〜`LPT9`）は使用不可。

各ダウンロードでは元のバイト列を転送・再検証します。受領記録（receipt）および署名付き `pgextwin.catalog.feed/v1` 証明は、**指定した全対象の取得が成功した場合にのみ** `DIR` 内に保存されます。

## 6. 次の手順および関連文書

- 対訳: [Download Guide (EN)](download-en.md)
- 関連ワークフローガイド: [検証（Verify）ガイド](verify-ja.md) | [アップグレード・アンインストールガイド](upgrade-uninstall-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `install-ja.md` | `faq-ja.md` | `troubleshooting-ja.md` | `VERSIONING_ja.md` | `terms-ja.md`
