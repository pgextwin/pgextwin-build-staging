# 用語集（Glossary）

`pgextwin` のドキュメントおよび CLI 1.0（`{{CLI_RELEASE_VERSION}}`）で使用される主要用語の定義です。

- **カタログ（Catalog）**: `pgextwin list` および `pgextwin download` が参照する構造化パッケージ一覧。
- **カテゴリ（Category / `--category`）**: パッケージの用途別分類（`extensions` / `spatial` / `tools` / `drivers`）。
- **CLI（`pgextwin`）**: `list`、`download`、`verify`、`COMMAND --help`、`--version` を提供するローカル Windows コマンドラインツール。
- **非侵襲境界（Non-Invasive Boundary）**: いずれの `pgextwin` コマンドもソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL・データベースの変更を行わないという設計保証。
- **配布元（Origin / `--origin`）**: パッケージの配布経路分類（`central` / `external` / `standalone` / `all`）。
- **出力フォルダ（Output Folder / `--output DIR`）**: 既存の親ディレクトリ配下に作成する新規フォルダ。半角英数字・ハイフン（`-`）・アンダースコア（`_`）のみ使用可能で、Windows 予約デバイス名は不可。
- **PostgreSQL メジャーバージョン（`--pg MAJOR`）**: 対応する PostgreSQL メジャー系統（`15`〜`19`）。単体の PostgreSQL 紐づきパッケージ取得時は数値指定が必須。
- **受領記録（Receipt）**: `pgextwin download` で指定した全対象の取得が成功した場合にのみ、署名付きフィード証明とともに `DIR` 内へ保存される完了記録。
- **署名付きフィード証明（Signed Feed Proof）**: ダウンロード成功時に `DIR` 内へ保存され、`pgextwin verify DIR` で再検証されるカタログ署名証明（`{{SIGNED_FEED_SPEC_URL}}`）。
- **枠（Slot）**: パッケージ名・PostgreSQL メジャーバージョン・アーキテクチャ（`x64` / `x86`）の具体的な組み合わせ単位。
- **Standalone ツール（Standalone Tool）**: 特定の PostgreSQL メジャーバージョンに紐づかない単体ツール。数値の `--pg MAJOR` を指定しない場合のみ対象に含まれる。
- **検証（Verification / `pgextwin verify DIR`）**: 出力フォルダ全体を対象に（アーキテクチャフィルタなし）、受領記録・署名付きフィード証明・元ファイルバイト列を読み取り専用で再確認する処理。

関連ページ: 基本概念（`{{WEBSITE_CONCEPTS_JA_URL}}`）、アーキテクチャ概要（`{{WEBSITE_ARCHITECTURE_JA_URL}}`）、はじめに（`{{GETTING_STARTED_URL}}`）。
