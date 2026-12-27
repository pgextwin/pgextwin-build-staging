# リカバリガイド（Recovery）

障害復旧やサーバー再構築時に、`pgextwin`（`{{CLI_RELEASE_VERSION}}`）の検証済み拡張バイナリを用いて Windows 版 PostgreSQL を安全に復元する手順です。

## 1. 保全済みバイナリの検証（またはクリーン再取得）

拡張機能に依存するデータベースバックアップを復元する前に、以下を実施します。

1. 対象 PostgreSQL メジャーバージョン（`15`〜`19`）およびアーキテクチャ（`x64`/`x86`）に一致する保全フォルダがある場合は、先に検証します。
   ```powershell
   pgextwin verify archived_pg17_x64
   ```
2. 保全フォルダがない、または検証に失敗した場合は **そのフォルダから配置せず**、ASCII 命名規則（半角英数字・`-`・`_`、Windows 予約デバイス名不可）に従う新規 `--output DIR` へ再取得・検証します。
   ```powershell
   pgextwin download NAME --pg 17 --arch x64 --output dr_pg17_x64
   pgextwin verify dr_pg17_x64
   ```

## 2. データベース復元前の手動配置

1. 検証済み DLL・`.control`・`.sql` ファイルを再構築した PostgreSQL インストールディレクトリ（`lib` および `share\extension`）へ手動配置します（デプロイガイド: `{{DEPLOYMENT_GUIDE_URL}}`）。
2. PostgreSQL サービス起動前に `postgresql.conf` の `shared_preload_libraries` を復元します。
3. 物理バックアップ（`pg_basebackup` / PITR）または論理バックアップ（`pg_restore`）を復元します。
4. `SELECT extname, extversion FROM pg_extension ORDER BY extname;` で復元後の拡張状態を確認します。

`pgextwin` は PostgreSQL ファイルやデータベースを自動変更しないため、配置と復元は管理者が明示的に実施します。
