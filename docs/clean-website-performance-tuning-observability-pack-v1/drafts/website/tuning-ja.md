# チューニングガイド（Tuning）

検証済みの `pgextwin` パッケージ（`{{CLI_RELEASE_VERSION}}`）を配置した Windows 版 PostgreSQL サーバーにおける、安全な手動設定・チューニング指針です。

> **注意:** `pgextwin` は `postgresql.conf` や `postgresql.auto.conf` を一切編集しません。以下の設定変更はすべて管理者が手動で適用・検証します。

## 1. `shared_preload_libraries` の管理

- 事前ロードが必須の拡張機能のみを `shared_preload_libraries` に追加してください。
- 編集前に `postgresql.conf` をバックアップし、対象 DLL が PostgreSQL メジャーバージョン（`15`〜`19`）およびアーキテクチャ（`x64`/`x86`）と一致することを確認したうえで、計画的に PostgreSQL サービスを再起動します。
- 不要なライブラリを登録しないことで、起動時間とバックエンドごとのメモリ消費増大を抑えられます。

## 2. メモリ・ワーカー上限の見直し

- 共有メモリを使用する拡張やバックグラウンドワーカーを起動する拡張を導入する際は、Windows サーバーの搭載 RAM・CPU に合わせて `shared_buffers`・`work_mem`・`max_worker_processes` を見直します。
- 一律の固定値に頼らず、ステージング環境で 1 項目ずつ調整し、代表負荷で挙動を確認してください。

## 3. 再現性を保つ作業フォルダ管理

PostgreSQL メジャーバージョンおよびアーキテクチャごとに独立した新規 `--output DIR` フォルダ（半角英数字・`-`・`_`、Windows 予約デバイス名不可）を維持することで、設定切り戻しや `pgextwin verify DIR` による再検証を迅速かつ明確に保てます。

関連: 可観測性ガイド（`{{WEBSITE_OBSERVABILITY_JA_URL}}`）、トラブルシューティング（`{{TROUBLESHOOTING_URL}}`）。
