# pgextwin はじめに（Getting Started）

- 言語: [English](getting-started-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。CLI リリース版・配布 URL・最終公開 URL/スラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1327`（`docs/clean-website-getting-started-quickstart-pack-v1/drafts/website/getting-started-ja.md`）

`pgextwin` は、Windows 版 PostgreSQL 向けの拡張機能バイナリおよび関連ツールを、署名付きカタログフィード（`pgextwin.catalog.feed/v1`）から検索・ダウンロード・検証するためのツールです。

> **動作範囲と安全境界:** 検証済み CLI 1.0 契約（`list` / `download` / `verify` / `--version` / `COMMAND --help`）に基づき、`pgextwin` はダウンロードと検証のみを行います。いずれのコマンドもインストール・アップグレード・アンインストールを行わず、PostgreSQL 本体・設定ファイル・Windows レジストリ・データベースを一切変更しません。

## 1. 開始前の前提条件

- **OS**: Windows（ご利用の PostgreSQL に合わせた `x64` または `x86`）
- **PostgreSQL メジャーバージョン**: 対応メジャー `15`〜`19`（PostgreSQL 紐づきパッケージの場合）
- **`pgextwin` CLI バイナリ**: リリース版 `{{CLI_RELEASE_VERSION}}`（配布 URL: `{{CLI_RELEASE_DOWNLOAD_URL}}` — Phase B 前は未確定）

## 2. カタログの分類軸

`pgextwin list` で `pgextwin.catalog.feed/v1` を検索する際は、次の軸で絞り込みできます。

- **配布元（`--origin`）**: `central` / `external` / `standalone` / `all`
- **カテゴリ（`--category`）**: `extensions` / `spatial` / `tools` / `drivers`
- **PostgreSQL メジャー（`--pg`）**: 数値のメジャーバージョン（`15`〜`19`）または `all`（`standalone` ツールは数値の `--pg MAJOR` を指定しない場合のみ対象）
- **アーキテクチャ（`--arch`）**: `x64` / `x86` / `all`

## 3. 基本的な利用フロー

1. **[クイックスタートガイド](quickstart-ja.md)** で、最初の `list` → `download` → `verify` の一連手順を試す。
2. **[CLI クイックリファレンス](cli-quick-reference-ja.md)** でコマンド構文、`--output DIR` 規則、初回チェックリストを確認する。
3. **`download-ja.md` および `verify-ja.md`** で単体・一括（`--all`）取得オプション、受領記録検証、失敗時の対処を確認する。
4. **手動配置**は `install-ja.md` を参照し、将来の更新・削除時は `upgrade-uninstall-ja.md` を参照する。

## 4. 関連文書

- 対訳: [Getting Started (EN)](getting-started-en.md)
- 関連オンボーディング文書: [クイックスタートガイド](quickstart-ja.md) | [CLI クイックリファレンス](cli-quick-reference-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `README_ja.md` | `download-ja.md` | `verify-ja.md` | `install-ja.md` | `upgrade-uninstall-ja.md` | `faq-ja.md` | `troubleshooting-ja.md`
