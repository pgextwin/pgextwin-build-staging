# デプロイガイド（Deployment）

検証済みの `pgextwin` パッケージ（`{{CLI_RELEASE_VERSION}}`）をステージングおよび本番の Windows PostgreSQL サーバーへ安全に配置するための運用手順です。

> **注意:** `pgextwin` の責務は検証済みローカルフォルダの作成までです。ファイル配置・サービス再起動・SQL による有効化は管理者の変更管理下で実施します。

## 1. 取得・検証と本番配置の分離

1. 取得用端末で、ASCII 命名規則（半角英数字・`-`・`_`、Windows 予約デバイス名不可）に従う新規 `--output DIR` へダウンロード・検証します。
   ```powershell
   pgextwin download --all --origin central --pg 17 --arch x64 --output deploy_pg17_x64
   pgextwin verify deploy_pg17_x64 --json
   ```
2. 受領記録と署名付きフィード証明は **全対象の取得が成功した場合にのみ** `DIR` へ保存されます。転送前に `pgextwin verify DIR` の成功を必須ゲートとしてください。

## 2. 対象 Windows サーバーへの制御された配置

1. 対象データベースのバックアップを取得し、切り戻し用に直前の検証済みフォルダを保管します。
2. 転送先サーバー上でも `pgextwin verify deploy_pg17_x64` を再実行します。
3. ロード済み DLL を差し替える場合はメンテナンス時間帯に PostgreSQL サービスを停止し、検証済み DLL・`.control`・`.sql` を PostgreSQL インストールディレクトリ（`lib` および `share\extension`）へ配置します。必要な場合のみ `shared_preload_libraries` を更新してサービスを再起動します。
4. データベース側で `CREATE EXTENSION` または `ALTER EXTENSION ... UPDATE;` を明示的に実行します。

関連: インストールガイド（`{{INSTALL_GUIDE_URL}}`）、検証ガイド（`{{VERIFY_GUIDE_URL}}`）。
