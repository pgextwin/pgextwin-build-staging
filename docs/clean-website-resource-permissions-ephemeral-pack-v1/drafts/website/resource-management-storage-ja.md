# リソース管理・ストレージ計画ガイド（Resource Management and Storage Planning Guide）

このガイドでは、Windows ホスト上で **pgextwin** のアーティファクトをステージング・検証する際のディスク容量、ネットワーク帯域、および並列実行の安全な計画方法を説明します。

## 不要な消費を抑えるための対象絞り込み

`pgextwin` では、Windows PostgreSQL ホストに必要なバイナリだけを取得できるよう柔軟に絞り込みができます。

- **単一パッケージのピンポイント取得**: 特定の拡張のみ必要な場合は `pgextwin download <NAME> --pg <MAJOR> --arch <ARCH> --output <DIR> --json` を使用します。
- **範囲を絞った一括取得**: `pgextwin download --all` を使う際は、`--origin`（`central`、`external`、`standalone`、`all`）、`--pg`（`15`〜`19` または `all`）、`--arch`（`x64`、`x86`、`all`）、`--category`（`extensions`、`spatial`、`tools`、`drivers`）で対象を明示的に限定します。
- **`list` による事前確認**: 一括ダウンロード前に `pgextwin list ... --json` を実行し、取得対象件数と内容を確認してください。

## ステージング領域の割り当てと並列実行

- **実行ごとの新規フォルダ作成**: `--output DIR` には既存の親ディレクトリ配下で新しい ASCII フォルダ名（英数字・`-`・`_` のみ、Windows 予約デバイス名不可）を指定します。並列ジョブを実行する場合は、衝突を避けるためジョブごとに一意なフォルダ名にしてください。
- **短い親パスの利用**: Windows のパス長制限を避けるため、親ディレクトリは短く保ってください（例: `C:\pgextwin_stage`）。
- **未完了ディレクトリの整理**: すべてのダウンロードで元バイト列の転送と再検証が行われ、全対象が成功した場合にのみレシートと署名付きフィード証跡が保存されます。途中失敗したフォルダは調査後に削除し、ディスク圧迫を防いでください。

## ステージングアーカイブの保持管理

`pgextwin` は PostgreSQL のデータディレクトリや常駐サービスに一切触れないため、ステージング領域はデータベース用ディスクから完全に分離して管理できます。古い検証済みディレクトリの保持・削除は組織の保持ポリシーに従ってください（`{{DATA_RETENTION_PRIVACY_GUIDE_URL}}` を参照）。

## 関連ガイド

- パフォーマンス・チューニング・可観測性の概要: `{{PERFORMANCE_OBSERVABILITY_GUIDE_URL}}`
- Windows 権限と最小権限実行: `{{WINDOWS_PERMISSIONS_GUIDE_URL}}`
- コンテナ・VM・一時環境での利用: `{{CONTAINER_VM_EPHEMERAL_GUIDE_URL}}`
- データ保持・プライバシー運用ガイド: `{{DATA_RETENTION_PRIVACY_GUIDE_URL}}`
