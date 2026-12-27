# アーキテクチャ概要（Architecture Overview）— pgextwin

- 言語: [English](architecture-overview-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。最終リポジトリ URL・CLI リリース版・公開 URL/スラッグは未確定）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1328`（`docs/clean-website-concepts-architecture-glossary-pack-v1/drafts/website/architecture-overview-ja.md`）

`pgextwin` は、バイナリ生成・カタログ配布・ローカル検証を 3 つの層に明確に分離し、管理者が PostgreSQL サーバーへ手を加える前に全パッケージを監査・検証できる構成を採用しています。

## 1. 3 層分離の構成

1. **ビルド層**（クリーン候補リポジトリ: `pgextwin/build-clean-candidate`、公開 URL `{{BUILD_REPO_URL}}` は Phase B 前に未確定）:
   - 対応する PostgreSQL メジャーバージョン（`15`〜`19`）および対象アーキテクチャ（`x64` / `x86`）ごとに Windows 向けバイナリを生成します。
2. **カタログ・署名付きフィード層**（クリーン候補リポジトリ: `pgextwin/catalog-clean-candidate`、公開 URL `{{CATALOG_REPO_URL}}` / `{{SITE_BASE_URL}}` は Phase B 前に未確定）:
   - 配布元（`central` / `external` / `standalone`）およびカテゴリ（`extensions` / `spatial` / `tools` / `drivers`）ごとのメタデータを、署名付きフィード契約 `pgextwin.catalog.feed/v1` とともに提供します。
3. **ローカル CLI 層（`pgextwin`）**（`{{CLI_RELEASE_VERSION}}`、Phase B 前に未確定）:
   - Windows 上でローカル実行される最小限の CLI 1.0 コマンド群を提供します。
     - `pgextwin list` — カタログメタデータの検索（`--query`、`--origin`、`--pg`、`--arch`、`--category`、`--json`）
     - `pgextwin download` — 単体（`NAME`）または一括（`--all`）で取得し、元バイト列を再検証
     - `pgextwin verify DIR` — アーキテクチャフィルタなしで出力フォルダ全体を、保存済みの受領記録と署名付きフィード証明に対して検証
     - `pgextwin COMMAND --help` / `pgextwin --version`

## 2. 検証までのデータフロー

1. 管理者が `pgextwin list` で対象枠（Slot）を確認する。
2. `pgextwin download` が新規フォルダ（`--output DIR`）へ元バイト列を転送・再検証する。
3. 指定した全対象の取得が成功した場合にのみ、`DIR` 内へ受領記録（receipt）と署名付き `pgextwin.catalog.feed/v1` 証明が書き込まれる。
4. 配置前や CI 上でいつでも `pgextwin verify DIR [--json]` を実行し、フォルダ全体の整合性を再確認できる。

## 3. 運用境界（pgextwin が変更しない範囲）

`pgextwin` の責務は検証済みローカルフォルダの作成までです。`postgresql.conf`、`shared_preload_libraries`、PostgreSQL サービス状態、インストールディレクトリ、Windows レジストリ、外部設定ファイル、データベーススキーマには一切触れません。手動配置（`install-ja.md`）および SQL によるライフサイクル操作（`ALTER EXTENSION` / `DROP EXTENSION`、`upgrade-uninstall-ja.md` 参照）は管理者が明示的に実行します。

## 4. 関連文書

- 対訳: [Architecture Overview (EN)](architecture-overview-en.md)
- 関連概念ガイド: [基本概念](concepts-ja.md) | [用語集](glossary-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `README_ja.md` | `getting-started-ja.md` | `download-ja.md` | `verify-ja.md` | `install-ja.md` | `upgrade-uninstall-ja.md` | `SECURITY_ja.md`
