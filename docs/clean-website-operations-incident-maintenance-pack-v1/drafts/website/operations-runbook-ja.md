# 運用ランブック（Operations Runbook）

このガイドは、Windows 環境で **pgextwin** を利用して PostgreSQL 拡張パッケージおよびスタンドアロンツールを取得・検証する管理者・運用チーム向けの標準運用手順をまとめたものです。

## 適用範囲と非侵襲の境界

`pgextwin` は検索・ダウンロード・検証のみを行う非侵襲 CLI です。運用ランブックへ組み込む際は、次の境界を前提としてください。

- サポートされるコマンドは `pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin COMMAND --help`、`pgextwin --version` のみです。
- `pgextwin` はソフトウェアのインストール、アップグレード、アンインストールを行わず、稼働中の PostgreSQL クラスター・データベース・Windows サービスを一切変更しません。
- PostgreSQL ディレクトリへの配置、サービス再起動、`CREATE EXTENSION` / `ALTER EXTENSION` などの適用操作は、各組織の既存の変更管理手順で実施してください。

## 標準運用ワークフロー

1. **CLI バージョンと実行環境の確認**
   `pgextwin --version` を実行し、変更管理チケットや作業記録に利用した CLI バージョンを残します。

2. **取得対象パッケージの事前照合**
   アーティファクトを取得する前に、署名付きカタログフィードを参照して対象を確認します。

   ```powershell
   pgextwin list --pg 17 --arch x64 --json
   ```

   必要に応じて `--origin`（`central`、`external`、`standalone`、`all`）および `--category`（`extensions`、`spatial`、`tools`、`drivers`）で絞り込みます。単一の PostgreSQL 向け拡張を取得する場合は数値の `--pg MAJOR`（`15`〜`19`）を指定してください。`standalone` ツールは数値メジャーを指定しない場合にのみ含まれます。

3. **新規ステージングディレクトリへの取得**
   既存の親ディレクトリ配下に、ASCII 英数字・ハイフン（`-`）・アンダースコア（`_`）のみからなる新しいフォルダ名（Windows 予約デバイス名は不可）を指定して取得します。

   ```powershell
   pgextwin download <NAME> --pg 17 --arch x64 --output .\stage_pg17_x64 --json
   ```

   `--all` による一括取得では、`--origin` と `--arch` を必ず明示してください。

   ```powershell
   pgextwin download --all --origin central --pg 17 --arch x64 --output .\stage_central_pg17 --json
   ```

   すべてのダウンロードで元バイト列の転送と再検証が行われ、選択した全対象が成功した場合にのみレシートと署名付きフィード証跡が対象ディレクトリへ保存されます。

4. **ステージングディレクトリ全体の検証**
   配置担当や変更管理プロセスへ引き渡す前に、必ずディレクトリ全体を検証します。

   ```powershell
   pgextwin verify .\stage_pg17_x64 --json
   ```

   `pgextwin verify` はアーキテクチャによる絞り込みを行わず、ディレクトリ全体を対象に検証します。非ゼロ終了や検証不一致が発生した場合は、即座に作業を停止してください。

5. **証跡の保管と引き継ぎ**
   `list`・`download`・`verify` の `--json` 出力と対象ディレクトリ内のレシートを運用記録として保管したうえで、各組織の配置手順へ進みます。

## 定期確認項目

- 保管済みのステージングバンドルを別環境で再利用する前に、再度 `pgextwin verify <DIR> --json` を実行します。
- 各 Windows ホストの PostgreSQL メジャーバージョンと `--pg MAJOR` 指定が厳密に一致していることを確認します。
- 定期更新を計画する前に、`{{CHANGELOG_URL}}` と `{{RELEASE_NOTES_URL}}` で変更点を確認します。

## エスカレーションと関連ガイド

- 検証失敗、取得エラー、セキュリティ上の懸念が生じた場合は、直ちに `{{INCIDENT_RESPONSE_GUIDE_URL}}` および `{{SECURITY_POLICY_URL}}` を参照してください。
- PostgreSQL の計画更新やステージング領域の整理手順は `{{MAINTENANCE_GUIDE_URL}}` を参照してください。
- 診断のヒントや問い合わせ窓口は `{{TROUBLESHOOTING_GUIDE_URL}}` および `{{SUPPORT_GUIDE_URL}}` を参照してください。
