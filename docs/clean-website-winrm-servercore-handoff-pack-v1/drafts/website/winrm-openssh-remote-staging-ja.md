# WinRM・OpenSSH による Windows リモート運用ガイド

最終更新日: {{LAST_UPDATED_DATE}}

リモートデスクトップ（RDP）を使わずに Windows サーバー群を管理する環境では、PowerShell Remoting（WinRM）や OpenSSH for Windows 経由でメンテナンスコマンドを実行するのが一般的です。本ガイドでは、非対話リモートセッションで `pgextwin` を確実に実行するためのポイントを解説します。

## 非対話実行と明示的なパス指定

リモートセッションでは開始時のカレントディレクトリがステージング領域と異なる場合が多いため、`--output DIR` と `pgextwin verify DIR` には常に明示的なパスを指定し、出力解析には `--json` を併用してください。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\staging\pg17-x64-remote01 --json
pgextwin verify C:\staging\pg17-x64-remote01 --json
```

`--output DIR` は常に既存親ディレクトリ内の新規フォルダ名（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）である必要があります。

## WinRM のダブルホップ問題を回避する

既定の WinRM 認証では、リモートセッション内から別ホストの SMB 共有へアクセスしようとすると資格情報委任（ダブルホップ）制約で失敗する場合があります。まず対象ホスト上のローカル NTFS へステージング・検証を完結させてください。

1. `C:\staging\pg17-x64-remote01` のようなローカルパスへ `pgextwin download` を実行する。
2. 同一セッション内で `pgextwin verify C:\staging\pg17-x64-remote01 --json` を実行し、完了レシートと署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）の合格を確認する。
3. WinRM 越しに UNC パスへ直接書き込むのではなく、検証済みフォルダを承認済みファイル転送手段（`Copy-Item -ToSession`、`scp`、または配布基盤）で受け渡す。

## リモート環境でのクリーンな責務境界

`pgextwin` は外部設定ファイルや独自環境変数（`PGEXTWIN_*`）を必要としないため、リモート実行ユーザーのプロファイル事前設定やレジストリ調整が不要です。また、ソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL サービス・DB の変更も一切行いません。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
