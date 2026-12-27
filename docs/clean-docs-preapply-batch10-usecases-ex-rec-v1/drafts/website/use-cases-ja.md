# ユースケース（Use Cases）— pgextwin

- 言語: [English](use-cases-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。CLI リリース版・最終公開 URL/スラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1329`（`docs/clean-website-use-cases-examples-recipes-pack-v1/drafts/website/use-cases-ja.md`）

Windows 環境の PostgreSQL 運用チームが `pgextwin`（`{{CLI_RELEASE_VERSION}}`）と `pgextwin.catalog.feed/v1` を使って拡張機能パッケージを取得・検証する代表的な利用シーンです。

> **運用境界:** いずれの利用シーンでも、`pgextwin`（`list` / `download` / `verify` / `--version` / `COMMAND --help`）はローカルフォルダへのダウンロードと検証のみを行います。インストール・アップグレード・アンインストールや、PostgreSQL サーバー・Windows レジストリ・データベースの変更は行いません。

## 1. オフライン・閉域網サーバーへの事前ステージング

外部ネットワークに接続できない DB サーバー向けに、インターネット接続可能な作業端末で `pgextwin download` と `pgextwin verify DIR` を実行し、検証済みフォルダを閉域網へ持ち込んでからオフラインで再度 `pgextwin verify DIR` を実行し、手動配置（`install-ja.md`）を行います。

## 2. CI/CD パイプラインでの事前検証と監査ログ取得

インフラ自動化パイプラインから `pgextwin list --json`、`pgextwin download ... --json`、`pgextwin verify DIR --json` を実行し、機械可読な検証ログを残したうえで社内イメージや配布アーカイブへ組み込みます。

## 3. 複数 PostgreSQL メジャーバージョン環境（PG 15〜19）の準備

複数の PostgreSQL メジャーバージョン（`15`〜`19`）を並行運用する組織では、メジャーバージョン・アーキテクチャ（`x64` / `x86`）ごとに別の出力フォルダを作成して事前検証することで、稼働中インスタンスへ影響を与えずに移行準備（`upgrade-uninstall-ja.md`）を進められます。

## 4. Standalone ツールの単独取得

特定の PostgreSQL メジャーバージョンに依存しない単体ツール（`--origin standalone`）が必要な場合は、数値の `--pg MAJOR` を指定せずに検索・取得して利用します。

## 5. 関連文書

- 対訳: [Use Cases (EN)](use-cases-en.md)
- 関連実践ガイド: [CLI コマンド例](examples-ja.md) | [運用レシピ](recipes-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `getting-started-ja.md` | `download-ja.md` | `verify-ja.md` | `install-ja.md` | `upgrade-uninstall-ja.md` | `architecture-overview-ja.md`
