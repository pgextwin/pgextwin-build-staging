# 可観測性ガイド（Observability）

`pgextwin` CLI 1.0（`{{CLI_RELEASE_VERSION}}`）の取得・検証実行の監査方法と、Windows 版 PostgreSQL 上での拡張機能稼働状況の確認方法を説明します。

> **常駐テレメトリなし:** `pgextwin` は `list`・`download`・`verify` の実行時にのみ動作します。PostgreSQL サーバーからバックグラウンドでテレメトリを収集することはありません。

## 1. `--json` と受領記録による CLI 実行監査

- 自動化パイプラインでは `pgextwin list`・`pgextwin download`・`pgextwin verify DIR` に `--json` を付けて構造化ログを記録します（API リファレンス: `{{API_REFERENCE_URL}}`）。
  ```powershell
  pgextwin verify DIR --json
  ```
- 全対象の取得が成功した場合にのみ `DIR` 内へ保存される **受領記録（receipt）** と **署名付きフィード証明** を配置時の監査証跡として保管します。
- `pgextwin verify DIR --json` が非ゼロ終了した場合は直ちに配置を中止してください（検証ガイド: `{{VERIFY_GUIDE_URL}}`）。

## 2. PostgreSQL 側の稼働状態確認

手動配置およびサービス再起動後、PostgreSQL 標準ビューで導入済み拡張とセッション状態を確認します。

```sql
SELECT extname, extversion FROM pg_extension ORDER BY extname;
SELECT pid, usename, state, wait_event_type, wait_event FROM pg_stat_activity;
```

## 3. Windows・PostgreSQL ログの確認

PostgreSQL サービス再起動直後に PostgreSQL サーバーログおよび Windows イベントログを確認し、事前ロード対象 DLL の初期化エラー・依存欠落・ABI 不一致が発生していないことを検証してください（トラブルシューティング: `{{TROUBLESHOOTING_URL}}`）。
