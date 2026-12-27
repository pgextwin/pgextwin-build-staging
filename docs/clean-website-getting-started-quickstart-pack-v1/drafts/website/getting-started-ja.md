# pgextwin はじめに（Getting Started）

`pgextwin` は、Windows 版 PostgreSQL 向けの拡張機能バイナリおよび関連ツールを、署名付きカタログフィードから検索・ダウンロード・検証するためのツールです。

> **動作範囲と安全境界:** `pgextwin` はダウンロードと検証のみを行います。いずれのコマンドもソフトウェアのインストール、アップグレード、アンインストールを行わず、PostgreSQL 本体・設定ファイル・データベースを一切変更しません。

## 開始前の前提条件

- **OS**: Windows（ご利用の PostgreSQL に合わせた `x64` または `x86`）
- **PostgreSQL メジャーバージョン**: 対応メジャー `15`〜`19`（PostgreSQL 紐づきパッケージの場合）
- **`pgextwin` CLI バイナリ**: リリース版 `{{CLI_RELEASE_VERSION}}`（入手先: `{{CLI_RELEASE_DOWNLOAD_URL}}`）

## カタログの分類軸

`pgextwin list` でパッケージを探す際は、次の軸で絞り込みできます。

- **配布元（`--origin`）**: `central` / `external` / `standalone` / `all`
- **カテゴリ（`--category`）**: `extensions` / `spatial` / `tools` / `drivers`
- **PostgreSQL メジャー（`--pg`）**: 数値のメジャーバージョン（`15`〜`19`）または `all`（`standalone` ツールは数値の `--pg MAJOR` を指定しない場合のみ対象）
- **アーキテクチャ（`--arch`）**: `x64` / `x86` / `all`

## 基本的な利用フロー

1. **クイックスタート**（`{{WEBSITE_QUICKSTART_JA_URL}}`）で、最初の `list` → `download` → `verify` の一連手順を試す。
2. **ダウンロードガイド**（`{{DOWNLOAD_GUIDE_URL}}`）で、単体取得・一括取得（`--all`）・`--output` フォルダ命名規則・JSON 出力を確認する。
3. **検証ガイド**（`{{VERIFY_GUIDE_URL}}`）に従い、`pgextwin verify DIR` で受領記録（receipt）・署名付きフィード証明・元ファイルバイト列を再検証する。
4. **手動配置**はインストールガイド（`{{INSTALL_GUIDE_URL}}`）を参照し、将来の更新・削除時はアップグレード・アンインストールガイド（`{{UPGRADE_UNINSTALL_GUIDE_URL}}`）を参照する。

よくある質問やエラー時の確認は、FAQ（`{{FAQ_URL}}`）およびトラブルシューティング（`{{TROUBLESHOOTING_URL}}`）を参照してください。
