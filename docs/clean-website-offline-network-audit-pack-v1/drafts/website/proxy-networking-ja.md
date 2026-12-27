# プロキシ・企業ネットワークガイド（Proxy and Corporate Networking Guide）

このガイドでは、通信制限のある企業内 Windows ネットワーク環境で **pgextwin** を利用する際のネットワーク・プロキシ・ファイアウォール上の考慮事項をまとめます。

## アウトバウンド通信の範囲

`pgextwin` が外部への HTTPS 通信を必要とするのは、オンライン検索およびダウンロード（`pgextwin list` および `pgextwin download`）を実行する場合のみです。

- **署名付きカタログフィードの取得**: 公式配布エンドポイント（`{{PUBLIC_FEED_ENDPOINT_URL}}` — 公開時に要確認）から署名付きフィードエンベロープを取得します。
- **アーティファクト本体の取得**: 署名付きカタログに記載された取得元（`central`、`external`、`standalone`）からパッケージ本体をダウンロードします。
- **ローカル検証**: `pgextwin verify DIR` はローカルのステージングディレクトリを検証し、PostgreSQL の変更やソフトウェアのインストールは行いません。

## Windows プロキシおよび TLS 信頼ストアの注意点

- **OS 標準のプロキシ設定**: CLI 1.0 契約では独自のプロキシ専用フラグを前提としていません。ネットワーク管理者が承認した Windows 標準の HTTP/HTTPS プロキシ設定を利用してください。
- **TLS インスペクションとルート証明書**: 企業ネットワークでアウトバウンド HTTPS インスペクションを行っている場合は、TLS ハンドシェイクが正常に完了するよう、社内ルート証明書が Windows 証明書ストアへ適切に登録されていることを確認してください。
- **バイト整合性の厳格チェック**: キャッシュプロキシを経由する場合でも、`pgextwin download` は常に元バイト列の転送と再検証を行います。途中切断や内容改変が起きた場合は、不正ファイルを黙って受け入れず検証エラーとして停止します。

## ファイアウォール許可リストの設計

`pgextwin` 向けにファイアウォールやプロキシの許可リストを設計する際は、次を確認してください。

1. `{{DISTRIBUTION_CHANNELS_GUIDE_URL}}` に掲載される公式フィードおよび配布エンドポイントを確認します（正式公開時に要確認）。
2. `--origin central` に限定して取得する運用（例: `pgextwin download --all --origin central --pg 17 --arch x64 --output .\stage_central --json`）を選ぶことで、外部オリジン（`external`）への通信を抑えられます。
3. データベースホストからの直接インターネット通信が禁止されている場合は、`{{OFFLINE_AIRGAPPED_GUIDE_URL}}` の 2 段階持ち込み方式を採用してください。

## 関連ガイド

- オフライン・エアギャップでの持ち込み手順: `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`
- 環境変数と OS コンテキスト: `{{ENVIRONMENT_VARIABLES_GUIDE_URL}}`
- 接続エラー時のトラブルシューティング: `{{TROUBLESHOOTING_GUIDE_URL}}`
- フィード障害・検証失敗時のインシデント対応: `{{INCIDENT_RESPONSE_GUIDE_URL}}`
