# SMB ファイル共有・社内アーティファクト保管庫への公開ガイド

最終更新日: {{LAST_UPDATED_DATE}}

多数の Windows Server を運用する組織では、検証済みの `pgextwin` バンドルを社内の SMB ファイル共有や読み取り専用アーティファクト保管庫に配置して配布する構成が有効です。本ガイドでは、ローカル優先で安全にステージング・公開する手順を説明します。

## 公開前にローカル NTFS 上でステージング・検証する

`pgextwin download --output DIR` の出力先にリモート共有を直接指定するのではなく、まずローカル NTFS 上の新規ディレクトリへ取得し、ローカルで検証を完了させてください。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\staging\pg17-x64-bundle01
pgextwin verify C:\staging\pg17-x64-bundle01 --json
```

ローカルで完結させることで、バイト再照合中の SMB 一時断を防ぎ、完了レシートと署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）が完全に揃う前に他ホストから参照される事態を避けられます。

## SMB 共有へ安全に公開する

ローカルでの `pgextwin verify` が合格したら、以下の手順で公開します。

1. 検証済みディレクトリ全体（完了レシートと署名付きフィード証跡を含む）を、SMB 共有上の新しい識別名フォルダ（例: `\\fileserver\pgextwin\pg17-x64-bundle01`）へコピーする。
2. 公開フォルダの NTFS 権限および共有権限を、配布先ホストに対して**読み取り専用**に設定し、クライアント側からの意図しない変更やレシート削除を防ぐ。
3. 稼働中の公開フォルダを直接上書きせず、新規取得分は常に別名のフォルダとして公開する。

## 利用側ホストからの再検証

対象 PostgreSQL ホストへバイナリを展開する前に、SMB 共有からローカルへ複製（または共有パスを直接指定）して `pgextwin verify DIR` を実行します。

```powershell
pgextwin verify \\fileserver\pgextwin\pg17-x64-bundle01
```

`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検査し、外部インターネット通信なしで SMB 上のコピーが元の署名付きフィード証跡および完了レシートと一致することを確認します。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
