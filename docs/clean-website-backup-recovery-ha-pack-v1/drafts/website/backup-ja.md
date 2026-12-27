# バックアップガイド（Backup）

`pgextwin`（`{{CLI_RELEASE_VERSION}}`）を利用する Windows 環境の PostgreSQL で、データベースバックアップとあわせて拡張機能バイナリおよび構成情報を保全する手順です。

> **動作範囲:** `pgextwin` は `pg_dump` や `pg_basebackup` を実行せず、PostgreSQL データディレクトリにも触れません。データベース本体のバックアップには PostgreSQL 標準ツールを使用してください。

## 1. 検証済み拡張フォルダをバックアップとセットで保全する

`pg_dump` や `pg_basebackup`・WAL アーカイブはデータベース内のデータや定義を保全しますが、PostgreSQL プログラムディレクトリ配下の拡張 DLL 自体は含まれません。データベースバックアップとあわせて以下を保全してください。

1. **各データベースの導入済み拡張一覧**:
   ```sql
   SELECT extname, extversion FROM pg_extension ORDER BY extname;
   ```
2. **設定ファイル**: `postgresql.conf`（`shared_preload_libraries` を含む）および `postgresql.auto.conf`。
3. **検証済み `pgextwin` 出力フォルダ（`--output DIR`）**: 正常完了した `pgextwin download` が生成したフォルダ一式（**受領記録（receipt）**・**署名付きフィード証明**を含む）。

## 2. 保全フォルダの定期的なオフライン再検証

保管している拡張フォルダに対して定期的に `pgextwin verify DIR [--json]` を実行し、破損や改ざんがないことを確認します。

```powershell
pgextwin verify archived_pg17_x64 --json
```

`pgextwin verify DIR` はアーキテクチャフィルタなしでフォルダ全体を読み取り専用で検証します。関連: リカバリガイド（`{{WEBSITE_RECOVERY_JA_URL}}`）、検証ガイド（`{{VERIFY_GUIDE_URL}}`）。
