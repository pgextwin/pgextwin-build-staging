# アーキテクチャ概要（Architecture Overview）

`pgextwin` は、バイナリ生成・カタログ配布・ローカル検証を 3 つの層に明確に分離し、管理者が PostgreSQL サーバーへ手を加える前に全パッケージを監査・検証できる構成を採用しています。

## 1. 3 層分離の構成

1. **ビルド層**（`{{BUILD_REPO_URL}}`、最終公開 URL は G1 完了後に確定）:
   - 対応する PostgreSQL メジャーバージョン（`15`〜`19`）および対象アーキテクチャ（`x64` / `x86`）ごとに Windows 向けバイナリを生成します。
2. **カタログ・署名付きフィード層**（`{{CATALOG_REPO_URL}}` / `{{WEBSITE_BASE_URL}}`、最終公開 URL は G1 完了後に確定）:
   - 配布元（`central` / `external` / `standalone`）およびカテゴリ（`extensions` / `spatial` / `tools` / `drivers`）ごとのメタデータを、署名付きフィード（`{{SIGNED_FEED_SPEC_URL}}`）とともに提供します。
3. **ローカル CLI 層（`pgextwin`）**（`{{CLI_RELEASE_VERSION}}`）:
   - Windows 上でローカル実行される最小限の CLI 1.0 コマンド群を提供します。
     - `pgextwin list` — カタログメタデータの検索（`--query`、`--origin`、`--pg`、`--arch`、`--category`、`--json`）
     - `pgextwin download` — 単体（`NAME`）または一括（`--all`）で取得し、元バイト列を再検証
     - `pgextwin verify DIR` — アーキテクチャフィルタなしで出力フォルダ全体を、保存済みの受領記録と署名付きフィード証明に対して検証
     - `pgextwin COMMAND --help` / `pgextwin --version`

## 2. 検証までのデータフロー

1. 管理者が `pgextwin list` で対象枠（Slot）を確認する。
2. `pgextwin download` が新規フォルダ（`--output DIR`）へ元バイト列を転送・再検証する。
3. 指定した全対象の取得が成功した場合にのみ、`DIR` 内へ受領記録（receipt）と署名付きフィード証明が書き込まれる。
4. 配置前や CI 上でいつでも `pgextwin verify DIR [--json]` を実行し、フォルダ全体の整合性を再確認できる。

## 3. 運用境界（pgextwin が変更しない範囲）

`pgextwin` の責務は検証済みローカルフォルダの作成までです。`postgresql.conf`、`shared_preload_libraries`、PostgreSQL サービス状態、インストールディレクトリ、データベーススキーマには一切触れません。手動配置（`{{INSTALL_GUIDE_URL}}`）および SQL によるライフサイクル操作（`ALTER EXTENSION` / `DROP EXTENSION`、参照: `{{UPGRADE_UNINSTALL_GUIDE_URL}}`）は管理者が明示的に実行します。
