# 用語集（Glossary）— pgextwin

- 言語: [English](glossary-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。CLI リリース版・最終公開 URL/スラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1328`（`docs/clean-website-concepts-architecture-glossary-pack-v1/drafts/website/glossary-ja.md`）

`pgextwin` のドキュメント、`pgextwin.catalog.feed/v1`、および CLI 1.0（`{{CLI_RELEASE_VERSION}}`）で使用される主要用語の定義です。

## 1. 主要用語

- **カタログ（Catalog）**: `pgextwin list` および `pgextwin download` が参照する構造化パッケージ一覧（`pgextwin.catalog.feed/v1`）。
- **カテゴリ（Category / `--category`）**: パッケージの用途別分類（`extensions` / `spatial` / `tools` / `drivers`）。
- **CLI（`pgextwin`）**: `list`、`download`、`verify`、`COMMAND --help`、`--version` を提供するローカル Windows コマンドラインツール。
- **非侵襲境界（Non-Invasive Boundary）**: いずれの `pgextwin` コマンドもインストール・アップグレード・アンインストールや PostgreSQL ファイル・Windows レジストリ・外部設定ファイル・データベースの変更を行わないという設計保証。
- **配布元（Origin / `--origin`）**: パッケージの配布経路分類（`central` / `external` / `standalone` / `all`）。
- **出力フォルダ（Output Folder / `--output DIR`）**: 既存の親ディレクトリ配下に作成する新規フォルダ。半角英数字・ハイフン（`-`）・アンダースコア（`_`）のみ使用可能で、Windows 予約デバイス名（`CON`/`PRN`/`AUX`/`NUL`/`COM1`〜`COM9`/`LPT1`〜`LPT9`）は不可。
- **PostgreSQL メジャーバージョン（`--pg MAJOR`）**: 対応する PostgreSQL メジャー系統（`15`〜`19`）。単体の PostgreSQL 紐づきパッケージ取得時は数値指定が必須。
- **受領記録（Receipt）**: `pgextwin download` で指定した全対象の取得が成功した場合にのみ、署名付きフィード証明とともに `DIR` 内へ保存される完了記録。
- **署名付きフィード証明（Signed Feed Proof）**: ダウンロード成功時に `DIR` 内へ保存され、`pgextwin verify DIR` で再検証されるカタログ署名証明（`pgextwin.catalog.feed/v1`）。
- **枠（Slot）**: パッケージ名・PostgreSQL メジャーバージョン（`15`〜`19`）・アーキテクチャ（`x64` / `x86`）の具体的な組み合わせ単位。
- **Standalone ツール（Standalone Tool）**: 特定の PostgreSQL メジャーバージョンに紐づかない単体ツール。数値の `--pg MAJOR` を指定しない場合のみ対象に含まれる。
- **検証（Verification / `pgextwin verify DIR`）**: 出力フォルダ全体を対象に（アーキテクチャフィルタなし）、受領記録・署名付きフィード証明・元ファイルバイト列を読み取り専用で再確認する処理。

## 2. 関連文書

- 対訳: [Glossary (EN)](glossary-en.md)
- 関連概念ガイド: [基本概念](concepts-ja.md) | [アーキテクチャ概要](architecture-overview-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `getting-started-ja.md` | `cli-quick-reference-ja.md` | `faq-ja.md` | `VERSIONING_ja.md`
