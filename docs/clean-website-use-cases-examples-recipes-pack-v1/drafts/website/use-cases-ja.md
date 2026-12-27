# ユースケース（Use Cases）

Windows 環境の PostgreSQL 運用チームが `pgextwin`（`{{CLI_RELEASE_VERSION}}`）を使って拡張機能パッケージを取得・検証する代表的な利用シーンです。

> **運用境界:** いずれの利用シーンでも、`pgextwin` はローカルフォルダへのダウンロードと検証のみを行います。ソフトウェアのインストール・アップグレード・アンインストールや、PostgreSQL サーバー・データベースの変更は行いません。

## 1. オフライン・閉域網サーバーへの事前ステージング

外部ネットワークに接続できない DB サーバー向けに、インターネット接続可能な作業端末で `pgextwin download` と `pgextwin verify DIR` を実行し、検証済みフォルダを閉域網へ持ち込んでからオフラインで再度 `pgextwin verify DIR` を実行し、手動配置（`{{INSTALL_GUIDE_URL}}`）を行います。

## 2. CI/CD パイプラインでの事前検証と監査ログ取得

インフラ自動化パイプラインから `pgextwin list --json`、`pgextwin download ... --json`、`pgextwin verify DIR --json` を実行し、機械可読な検証ログを残したうえで社内イメージや配布アーカイブへ組み込みます。

## 3. 複数 PostgreSQL メジャーバージョン環境（PG 15〜19）の準備

複数の PostgreSQL メジャーバージョン（`15`〜`19`）を並行運用する組織では、メジャーバージョン・アーキテクチャ（`x64` / `x86`）ごとに別の出力フォルダを作成して事前検証することで、稼働中インスタンスへ影響を与えずに移行準備を進められます。

## 4. Standalone ツールの単独取得

特定の PostgreSQL メジャーバージョンに依存しない単体ツール（`--origin standalone`）が必要な場合は、数値の `--pg MAJOR` を指定せずに検索・取得して利用します。

具体的なコマンド例は Examples（`{{WEBSITE_EXAMPLES_JA_URL}}`）、定型手順は Recipes（`{{WEBSITE_RECIPES_JA_URL}}`）を参照してください。
