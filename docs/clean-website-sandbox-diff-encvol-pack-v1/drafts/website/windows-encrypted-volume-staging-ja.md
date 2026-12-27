# Windows BitLocker・EFS 暗号化ボリューム向けステージングガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と適用範囲

規制要件のある Windows 環境では、ステージングサーバー、可搬メディア、管理者用端末において保存データの暗号化が義務付けられていることが一般的です。本ガイドでは、BitLocker 暗号化ボリュームと NTFS 暗号化ファイルシステム（EFS）のそれぞれで `pgextwin` がどのように動作するか、また複数アカウント・複数ホスト間での引き渡し失敗を防ぐポイントを説明します。

## 2. BitLocker（ボリューム暗号化）と NTFS EFS の違い

`pgextwin` は指定した `--output DIR` に通常ファイルを出力するのみで、外部設定ファイル、Windows レジストリ、独自の `PGEXTWIN_*` 環境変数に依存しません。一方で、Windows の 2 つの暗号化方式ではチーム引き渡し時の挙動が大きく異なります。

- **BitLocker（ボリューム単位の暗号化）**: ボリュームがロック解除されていれば `pgextwin` に対して透過的に動作します。NTFS 読み取り権限を持つ他の管理者やサービスアカウントも、そのまま `pgextwin verify DIR --json` を実行し、パッケージ・完了レシート・署名済み `pgextwin.catalog.feed/v1` 証跡を検証できます。
- **NTFS EFS（ユーザー証明書単位のファイル・フォルダ暗号化）**: EFS が有効な親ディレクトリ配下に書き出されたファイルは、実行ユーザー個人の EFS 証明書で暗号化されます。別アカウントや DBA が同一ホスト上で `pgextwin verify DIR` やコピーを試みると、明示的に証明書を追加していない限りアクセスに失敗します。

複数人でのステージングや自動引き渡しを行う共有ルートには、ユーザー単位の **EFS** ではなくボリューム単位の **BitLocker** を推奨します。

## 3. ロック解除済み BitLocker ボリュームへのステージング

対象ボリュームがロック解除・マウント済みであることを確認したうえで、既存親ディレクトリ配下の新規 `--output DIR`（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）を指定して実行します。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output E:\bitlocker_stage\pg17_x64_batch01 --json
pgextwin verify E:\bitlocker_stage\pg17_x64_batch01 --json
```

`pgextwin download --all` で一括取得する場合は `--origin` と `--arch` を明示してください。なお、`standalone` ツールは数値の `--pg MAJOR`（`15`–`19`）を指定しない場合にのみ含まれます。

## 4. 引き渡し前の意図しない EFS 継承の確認

端末ポリシーやユーザープロファイルにより親フォルダへ EFS が有効化されている場合、ステージング済みファイルが気づかないうちに EFS 暗号化を継承することがあります。引き渡し前に次を確認してください。

1. 対象ディレクトリに対して Windows の `cipher /c` などを実行し、EFS 暗号化が有効になっていないか確認する。
2. 意図せず EFS が付与されていた場合は、確定済みディレクトリをその場で書き換えず、EFS 無効・BitLocker 保護済みのボリューム上の新規 `--output DIR` へ再ステージングする。

## 5. BitLocker To Go 可搬メディアによるオフライン転送

オフライン拠点へ BitLocker To Go 暗号化 USB ドライブで成果物を搬送する場合（`{{OFFLINE_TRANSFER_POLICY}}`）は、次の順序を守ります。

1. 転送元ホストで `pgextwin verify DIR --json` を実行し、整合性を確認する。
2. ロック解除した BitLocker To Go ドライブへ、`DIR` 一式（パッケージ・完了レシート・署名済み `pgextwin.catalog.feed/v1` 証跡）をそのままコピーする。
3. 転送先ホストでドライブをロック解除した後、PostgreSQL への配備前に再度 `pgextwin verify DIR --json`（アーキテクチャフィルタなしで全件検証）を実行する。

## 6. 運用チェックリスト

- 共有の `pgextwin` ステージングルートには、個人単位の EFS ではなく BitLocker ボリューム暗号化を採用する。
- `pgextwin download` 実行前に、暗号化ボリュームのロック解除状態と空き容量を確認する。
- ボリューム間・可搬メディア間の転送後は、毎回 `pgextwin verify DIR --json` で再検証する。
- オフライン環境でコマンドオプションを確認したい場合は `pgextwin COMMAND --help` を参照する。
