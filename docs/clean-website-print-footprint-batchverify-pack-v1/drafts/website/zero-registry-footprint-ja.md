# レジストリ・常駐プロセス不要の Windows フットプリントガイド

最終更新日: {{LAST_UPDATED_DATE}}

Windows サーバー管理者や端末運用担当者は、導入する CLI ツールが OS のどの領域を変更するかを正確に把握する必要があります。本ガイドでは、`pgextwin` の最小限かつ自己完結したシステムフットプリントを明示します。

## `pgextwin` が作成・変更しないもの

`pgextwin` CLI 1.0 契約のもとで、以下は一切行いません。

- **Windows レジストリの変更なし**: インストール情報や独自レジストリキーを必要としません。
- **Windows サービス・常駐デーモンなし**: コマンド実行時のみ動作し、処理完了と同時に終了します。
- **外部設定ファイル・独自環境変数なし**: グローバルな `%APPDATA%` 設定ファイルや独自環境変数（`PGEXTWIN_*`）に依存しません。
- **PostgreSQL・DB の変更なし**: いずれのコマンドもソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL 側の変更を行いません。

## ディスク上へ書き込まれる範囲

`pgextwin download` を実行した場合、書き込み先は `--output DIR` で指定した新規 ASCII フォルダ内**のみ**に限定されます（ダウンロードファイル、および選択全体の成功時に書き出される完了レシート・署名付きカタログフィード証跡 `pgextwin.catalog.feed/v1`）。読み取り系コマンド（`pgextwin list`, `pgextwin verify DIR`, `pgextwin --version`, `pgextwin COMMAND --help`）はステージングディレクトリを変更しません。

```powershell
pgextwin --version
pgextwin verify C:\pgextwin-stage\pg17-x64-01 --json
```

## ホストからの完全撤去

Windows 端末やサーバーから `pgextwin` を撤去する際、アンインストーラは不要です。`pgextwin.exe` を削除し、追加していた場合は `PATH` から当該フォルダを外し、不要なステージングディレクトリを削除するだけで完了します。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
