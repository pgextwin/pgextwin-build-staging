# Windows 権限・最小権限実行ガイド（Windows Permissions and Least-Privilege Execution Guide）

このガイドでは、管理者権限へ昇格させずに標準の Windows アカウントで **pgextwin** を実行し、ステージング領域の権限を PostgreSQL サービスアカウント権限から安全に分離する運用方針を説明します。

## 管理者昇格（UAC）不要での実行

`pgextwin` は完全に非侵襲（`list`・`download`・`verify`・`COMMAND --help`・`--version` のみ）であり、`Program Files` への書き込み、Windows レジストリ変更、Windows サービス操作を一切行いません。

- **管理者権限不要**: 標準の Windows ユーザーまたは非特権の専用自動化アカウントで実行してください。
- **必要最小限のファイルシステム権限**:
  - `pgextwin list`: `pgextwin` 実行ファイルの読み取り・実行権限（オンライン照会時はアウトバウンド HTTPS 通信）。
  - `pgextwin download`: `--output DIR` の既存親ディレクトリに対するフォルダ作成・書き込み権限のみ。
  - `pgextwin verify DIR`: 対象ディレクトリ `DIR` 全体に対する読み取り専用権限（アーキテクチャフィルタなしでディレクトリ全体を検証）。

## ステージング権限と PostgreSQL サービスアカウントの分離

1. **専用のステージング親ディレクトリ**: ステージング担当者や CI ランナーアカウントにはステージング親フォルダのみ書き込み権限を付与し、PostgreSQL のインストール先やデータディレクトリへの権限は分離します。
2. **読み取り専用での引き継ぎ**: `pgextwin verify <DIR> --json` が終了コード `0` で完了した後、`<DIR>` を読み取り専用化または改変防止ストレージへ移したうえで、配置担当者が PostgreSQL 側へ適用します。
3. **DB 認証情報を渡さない**: `pgextwin` は PostgreSQL へ接続しないため、ステージング環境にデータベース管理者パスワード等の認証情報を配置しないでください。

## 関連ガイド

- リソース管理・ストレージ計画ガイド: `{{RESOURCE_MANAGEMENT_GUIDE_URL}}`
- サプライチェーン検証・監査ガイド: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- 運用ランブック: `{{OPERATIONS_RUNBOOK_URL}}`
- コンプライアンス・規制対応マッピング: `{{COMPLIANCE_MAPPING_GUIDE_URL}}`
