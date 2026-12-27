# マイグレーションガイド（Migration）

Windows 環境で PostgreSQL のメジャーバージョン移行（`15`〜`19`）を行う際や、既存の手動配置から `pgextwin` 検証済みパッケージ（`{{CLI_RELEASE_VERSION}}`）へ移行する際の計画・事前準備手順を説明します。

> **非侵襲境界:** `pgextwin` は `pg_upgrade` の実行、`postgresql.conf` の編集、データベースの変更を一切行いません。移行先バージョン向けファイルの取得・検証のみを担います。

## 1. 既存拡張機能の棚卸し

クラスタ移行前に、すべてのデータベースで導入済み拡張とバージョンを記録します。

```sql
SELECT extname, extversion FROM pg_extension ORDER BY extname;
```

あわせて `shared_preload_libraries` に設定されている拡張も控えます。

## 2. 移行先メジャーバージョンの提供状況確認

移行先の PostgreSQL メジャーバージョン（`15`〜`19`）およびアーキテクチャ（`x64` / `x86`）でカタログを確認します。

```powershell
pgextwin list --pg TARGET_MAJOR --arch x64
```

## 3. 移行前バイナリの事前取得・検証

必要なパッケージを新規の ASCII フォルダ名（`--output DIR`）へ取得し、移行先 PostgreSQL へ配置する前にフォルダ全体を検証します。

```powershell
pgextwin download NAME --pg TARGET_MAJOR --arch x64 --output migrate_pgTARGET
pgextwin verify migrate_pgTARGET
```

## 4. 移行実行と事後 SQL 確認

1. 検証済みの移行先メジャー向け DLL・`.control`・`.sql` ファイルを移行先 PostgreSQL インストールディレクトリへ配置します（デプロイガイド: `{{WEBSITE_DEPLOYMENT_JA_URL}}`）。
2. 所定の PostgreSQL 移行手順（`pg_upgrade` または `pg_dump` / `pg_restore`）を実行します。
3. 必要に応じて移行先データベースで `ALTER EXTENSION <name> UPDATE;` を実行します（アップグレード・アンインストールガイド: `{{UPGRADE_UNINSTALL_GUIDE_URL}}`）。
