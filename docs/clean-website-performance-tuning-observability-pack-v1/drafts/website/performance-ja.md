# パフォーマンスガイド（Performance）

`pgextwin` CLI 1.0（`{{CLI_RELEASE_VERSION}}`）による取得・検証処理を効率化し、Windows 版 PostgreSQL 上で拡張機能の性能を安全に評価するための指針です。

> **動作境界:** `pgextwin` はローカルでのダウンロードと検証のみを行います。常駐エージェントの起動や PostgreSQL の実行設定変更は行いません。

## 1. 取得・検証対象を適切に絞り込む

- **単体取得の活用**: 必要な拡張が決まっている場合は、全量取得ではなく `pgextwin download NAME --pg MAJOR --arch x64 --output DIR` を使用します。
- **一括取得の範囲限定**: `pgextwin download --all` を使う際は `--origin`・`--pg MAJOR`・`--arch`・`--category` を明示的に絞り込み、`pgextwin verify DIR`（アーキテクチャフィルタなしでフォルダ全体を検証）の対象を必要最小限に保ちます。
- **一度取得して横展開**: ステージング端末で一度取得・検証した出力フォルダを社内配布し、各対象サーバーで `pgextwin verify DIR` をローカル実行することで、外部通信の重複を避けられます。

## 2. 検証 I/O と PostgreSQL データ領域の分離

`pgextwin download` および `pgextwin verify DIR` の作業フォルダは、本番 PostgreSQL の `PGDATA` や WAL が配置されたボリュームとは別の領域に置くことで、バイト列再検証に伴うディスク I/O の競合を防ぎます。

## 3. 本番導入前のベンチマーク確認

1. 新しい拡張を有効化する前に、ステージング環境の Windows PostgreSQL でベースラインのレイテンシ・スループットを計測します。
2. 検証済みファイルを手動配置し（デプロイガイド: `{{DEPLOYMENT_GUIDE_URL}}`）、拡張を有効化します（`CREATE EXTENSION` / `shared_preload_libraries`）。
3. 代表ワークロードを再計測し、差分を確認してから本番へ展開します（チューニングガイド: `{{WEBSITE_TUNING_JA_URL}}`）。
