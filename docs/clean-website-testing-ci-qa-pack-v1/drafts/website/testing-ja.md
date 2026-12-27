# テストガイド（Testing）

`pgextwin` CLI 1.0（`{{CLI_RELEASE_VERSION}}`）で取得した PostgreSQL 拡張機能を、本番反映前に独立した Windows 検証環境でテストする手順です。

> **動作範囲:** `pgextwin` はパッケージのダウンロードと検証のみを行います。SQL テストの自動実行や PostgreSQL インスタンスの変更は行いません。

## 1. 独立フォルダでの取得・検証

対象 PostgreSQL メジャーバージョン（`15`〜`19`）およびアーキテクチャ（`x64`/`x86`）に一致するパッケージを新規 ASCII フォルダ（`--output DIR`）へ取得し、フォルダ全体を検証します。

```powershell
pgextwin download NAME --pg 17 --arch x64 --output test_pg17_x64
pgextwin verify test_pg17_x64 --json
```

検証用 PostgreSQL へコピーする前に、`pgextwin verify` の正常終了（終了コード 0）を確認してください。

## 2. 機能・ライフサイクルのスモークテスト

1. 検証済み DLL・`.control`・`.sql` ファイルを専用の非本番 Windows PostgreSQL 環境へ手動配置します（インストールガイド: `{{INSTALL_GUIDE_URL}}`）。
2. 検証用データベースで有効化を確認します。
   ```sql
   CREATE EXTENSION <extension_name>;
   SELECT extname, extversion FROM pg_extension WHERE extname = '<extension_name>';
   ```
3. 代表的なアプリケーションクエリとクリーンな削除（`DROP EXTENSION <extension_name>;`）を確認してから本番展開を承認します（CI ガイド: `{{WEBSITE_CI_JA_URL}}`）。
